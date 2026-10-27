"""Verification-only B3C approval contract; never enables training.

The local registry is a prototype and does not enable training.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .authorization import AuthorizationGate, GateStatus, global_authorization_status
from .experiment import first_experiment_config
from .image_batches import inspect_candidate_manifest, verify_candidate_content
from .preparation import _verified_inventory, prepare_preliminary_plan
from .reservation import State


def _digest(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _object(payload: bytes) -> dict:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result
    try:
        result = json.loads(payload, object_pairs_hook=unique)
    except (ValueError, UnicodeDecodeError) as exc:
        raise ValueError("Invalid JSON document") from exc
    if not isinstance(result, dict):
        raise TypeError("Expected JSON object")
    return result


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


@dataclass(frozen=True)
class VerifiedApproval:
    approval_sha256: str
    manifest_sha256: str
    selection_version: str
    seed: int
    reviewer: str


def verify_b3c_approval(
    approval_bytes: bytes, manifest_bytes: bytes, evidence: Mapping[int, bytes],
    *, registry_path: Path, roots: Mapping[str, Path],
    manifest_paths, assignments, approvals, candidates, decision_export,
    decision_evidence, candidate_completeness_evidence: str, today: date,
) -> VerifiedApproval:
    """Consult the registry and validate the selection; never authorize execution."""
    from .b3c_registry import lookup_approval

    if not isinstance(approval_bytes, bytes) or not approval_bytes:
        raise ValueError("Approval absent")
    lookup_approval(registry_path, approval_bytes)
    return _validate_b3c_approval(
        approval_bytes, manifest_bytes, evidence, roots=roots, manifest_paths=manifest_paths,
        assignments=assignments, approvals=approvals, candidates=candidates,
        decision_export=decision_export, decision_evidence=decision_evidence,
        candidate_completeness_evidence=candidate_completeness_evidence, today=today,
    )


def _validate_b3c_approval(
    approval_bytes: bytes, manifest_bytes: bytes, evidence: Mapping[int, bytes],
    *, roots: Mapping[str, Path], manifest_paths, assignments, approvals, candidates,
    decision_export, decision_evidence, candidate_completeness_evidence: str, today: date,
) -> VerifiedApproval:
    """Validate contents before registry enrollment; never grants authorization."""
    approval_hash = _digest(approval_bytes)
    doc = _object(approval_bytes)
    fields = {"schema_version", "manifest_sha256", "selection_version", "seed", "sources_labels",
              "reviewer", "approved_on", "expires_on", "scope", "limitations", "status", "gates"}
    if set(doc) != fields or doc["schema_version"] != 1 or type(doc["schema_version"]) is not int:
        raise ValueError("Invalid approval contract")
    if doc["status"] != "AUTORIZADO":
        raise ValueError("NO_AUTORIZADO approval")
    if not all(_text(doc[key]) for key in ("reviewer", "scope", "limitations", "selection_version")):
        raise ValueError("Incomplete approval")
    if type(doc["seed"]) is not int or not isinstance(today, date):
        raise ValueError("Invalid seed or verification date")
    try:
        approved = date.fromisoformat(doc["approved_on"])
        expires = date.fromisoformat(doc["expires_on"]) if doc["expires_on"] is not None else None
    except (TypeError, ValueError) as exc:
        raise ValueError("Invalid approval date") from exc
    if approved > today or (expires is not None and (expires < approved or today > expires)):
        raise ValueError("Approval is not currently valid")
    digest = _digest(manifest_bytes)
    if doc["manifest_sha256"] != digest:
        raise ValueError("Manifest fingerprint mismatch")
    config = first_experiment_config()
    expected_labels = sorted([c.source_id, c.original_label] for c in config.classes)
    if doc["sources_labels"] != expected_labels:
        raise ValueError("Original source labels mismatch")
    if doc["seed"] != config.seed:
        raise ValueError("Selection seed mismatch")
    gates = doc["gates"]
    if not isinstance(gates, list) or len(gates) != 6 or set(evidence) != set(range(1, 7)):
        raise ValueError("Six gate evidence documents are required")
    gate_rows = []
    seen = set()
    for item in gates:
        if not isinstance(item, dict) or set(item) != {"id", "sha256"}:
            raise ValueError("Invalid gate evidence reference")
        number = item["id"]
        if type(number) is not int or number not in range(1, 7) or number in seen:
            raise ValueError("Invalid gate identifier")
        seen.add(number)
        payload = evidence[number]
        if item["sha256"] != _digest(payload):
            raise ValueError("Gate evidence fingerprint mismatch")
        row = _object(payload)
        if (set(row) != {"gate_id", "manifest_sha256", "selection_version", "status", "reference"}
                or type(row["gate_id"]) is not int or row["gate_id"] != number
                or row["manifest_sha256"] != digest or row["selection_version"] != doc["selection_version"]
                or row["status"] != "CUMPLIDA" or not _text(row["reference"])):
            raise ValueError("Gate evidence incomplete or belongs to another selection")
        gate_rows.append(AuthorizationGate(number, "", "", "", GateStatus.CUMPLIDA, "", "", True))
    if global_authorization_status(gate_rows) != "AUTORIZADO":
        raise ValueError("B3C is not authorized")
    plan = prepare_preliminary_plan(manifest_paths, assignments, approvals, candidates,
                                   decision_export, decision_evidence,
                                   candidate_completeness_evidence=candidate_completeness_evidence)
    manifest = inspect_candidate_manifest(manifest_bytes, roots)
    inventory = _verified_inventory(
        {source: path.read_bytes() for source, path in manifest_paths.items()},
        dict(config.manifest_sha256), config,
    )
    verify_candidate_content(manifest, inventory)
    if manifest.selection_version != doc["selection_version"] or plan.selection.seed != doc["seed"]:
        raise ValueError("Selection identity mismatch")
    expected = {(a.record.key.source_id, a.record.key.image_path): a for a in plan.selection.assignments}
    actual = {(r.source_id, r.relative_path): r for r in manifest.records}
    if set(actual) != set(expected):
        raise ValueError("Manifest does not match the protected selection")
    for key, record in actual.items():
        item = expected[key]
        if (item.state != State.DESARROLLO_CANDIDATO or record.partition != "desarrollo"
                or record.component_id != item.record.group_id
                or record.original_label != item.record.original_label
                or record.authorization_status != "AUTORIZADO"):
            raise ValueError("Invalid group, partition, label or authorization status")
    if {(r.source_id, r.original_label) for r in manifest.records} != {
        (c.source_id, c.original_label) for c in config.classes
    }:
        raise ValueError("Selection must contain all 18 labels")
    return VerifiedApproval(approval_hash, digest, doc["selection_version"], doc["seed"], doc["reviewer"])
