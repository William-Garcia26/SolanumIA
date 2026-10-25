"""Verified, non-executable preparation of the preliminary experiment."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

from .experiment import ExperimentConfig, first_experiment_config
from .manifests import ManifestRecord
from .reservation import Assignment
from .selection import GroupApproval, ProtectedSelection, select_protected_preliminary
from .visual_audit import AuditCandidate


@dataclass(frozen=True)
class PreliminaryPlan:
    config: ExperimentConfig
    selection: ProtectedSelection
    manifest_sha256: tuple[tuple[str, str], ...]
    candidate_completeness_evidence: str
    tensorflow_version: str = "2.21.0"
    keras_version: str = "3.15.1"
    executable_for_training: bool = False
    blocking_reason: str = (
        "B3C, independent test isolation and explicit training authorization remain unresolved; "
        "candidate completeness is a human attestation, not independently established."
    )


def _verified_inventory(
    manifests: Mapping[str, bytes], expected: Mapping[str, str], config: ExperimentConfig
) -> tuple[ManifestRecord, ...]:
    if set(manifests) != set(expected):
        raise ValueError("Complete reference manifests for every source are required")
    rows: list[ManifestRecord] = []
    for source, content in manifests.items():
        if hashlib.sha256(content).hexdigest() != expected[source]:
            raise ValueError("Reference manifest fingerprint mismatch; inventory may be partial")
        try:
            payload = json.loads(content)
            if not isinstance(payload, dict) or payload.get("schema_version") != 1 or not isinstance(payload.get("records"), list):
                raise ValueError("Invalid inspection manifest")
            source_info = payload["source"]
            if source_info.get("source_id") != source:
                raise ValueError("Manifest source identity mismatch")
            for item in payload["records"]:
                row = ManifestRecord(**item)
                path = row.image_path
                if (row.source_id != source or row.source_dataset != source_info.get("name")
                        or not isinstance(path, str) or not path or "\\" in path
                        or PurePosixPath(path).is_absolute() or PureWindowsPath(path).is_absolute()
                        or any(part in (".", "..", "") for part in path.split("/"))
                        or not isinstance(row.sha256, str) or len(row.sha256) != 64
                        or any(c not in "0123456789abcdef" for c in row.sha256)):
                    raise ValueError("Invalid manifest identity or provenance")
                rows.append(row)
        except (KeyError, TypeError, json.JSONDecodeError, UnicodeDecodeError) as error:
            raise ValueError("Invalid inspection manifest") from error
    keys = [(row.source_id, row.image_path) for row in rows]
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate manifest identifiers")
    if {(row.source_id, row.original_label) for row in rows} != {
        (item.source_id, item.original_label) for item in config.classes
    }:
        raise ValueError("Inventory must cover exactly the 18 source-specific labels")
    return tuple(rows)


def prepare_preliminary_plan(
    manifest_paths: Mapping[str, Path], assignments: Iterable[Assignment],
    approvals: Mapping[str, GroupApproval], candidates: Iterable[AuditCandidate],
    decision_export: object, decision_evidence: Mapping[str, tuple[str, str, str]],
    *, candidate_completeness_evidence: str,
) -> PreliminaryPlan:
    """Verify frozen manifests and reviewed inputs; never execute or authorize training.

    The candidate attestation describes the reviewed queue and its provenance. It
    does not prove that the similarity search itself discovered every relation.
    """
    config = first_experiment_config()
    if not isinstance(candidate_completeness_evidence, str) or not candidate_completeness_evidence.strip():
        raise ValueError("Candidate queue completeness evidence is required")
    expected = dict(config.manifest_sha256)
    if set(manifest_paths) != set(expected):
        raise ValueError("Complete reference manifests for every source are required")
    rows = _verified_inventory({source: path.read_bytes() for source, path in manifest_paths.items()}, expected, config)
    edges = tuple(candidates)
    references = {(row.source_id, row.image_path): row for row in rows}
    for edge in edges:
        for ref in (edge.first, edge.second):
            row = references.get((ref.source_id, ref.image_path))
            if (row is None or ref.original_label != row.original_label
                    or (ref.sha256 is not None and ref.sha256 != row.sha256)
                    or (ref.near_duplicate_hash is not None and ref.near_duplicate_hash != row.near_duplicate_hash)):
                raise ValueError("Candidate provenance does not match reference inventory")
        if edge.first.stable_id == edge.second.stable_id:
            raise ValueError("Candidate must reference two distinct records")
    selection = select_protected_preliminary(rows, assignments, approvals, edges,
                                               decision_export, decision_evidence, config)
    return PreliminaryPlan(config, selection, tuple(sorted(expected.items())), candidate_completeness_evidence)
