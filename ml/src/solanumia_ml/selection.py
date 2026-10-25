"""Read-only preliminary selection safeguards; no split or training list is emitted."""

from __future__ import annotations

import random
from collections import Counter, defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from pathlib import Path

from .experiment import ExperimentConfig, first_experiment_config
from .manifests import ManifestRecord
from .reservation import Assignment, State, propose_reservations, validate_assignments
from .splitting import confirmed_groups_from_decisions, prepare_grouped_records
from .visual_audit import AuditCandidate, resolve_image_path, validate_decision_export


@dataclass(frozen=True)
class PreliminarySelectionReport:
    eligible_record_count: int
    exact_group_count: int
    unrepresentable_classes: tuple[tuple[str, str], ...]
    unresolved_near_duplicate_risk: str
    executable_for_training: bool
    blocking_reason: str


def assess_preliminary_selection(records: Iterable[ManifestRecord], config: ExperimentConfig) -> PreliminarySelectionReport:
    """Inspect supplied manifest rows in memory and always block execution.

    Future independent-test exclusions are not approved, so returning image IDs
    for development would risk reusing observed data as final validation.
    """
    config.validate()
    rows = tuple(records)
    mappings = {(item.source_id, item.original_label): str(item.index) for item in config.classes}
    represented = {(row.source_id, row.original_label) for row in rows}
    unknown = represented.difference(mappings)
    if unknown:
        raise ValueError(f"Unknown source-specific original labels in manifest: {sorted(unknown)}")
    grouped = prepare_grouped_records(rows, mappings)
    groups = {row.group_id for row in grouped}
    absent = tuple((item.source_id, item.original_label) for item in config.classes if (item.source_id, item.original_label) not in represented)
    return PreliminarySelectionReport(
        eligible_record_count=len(rows), exact_group_count=sum(1 for group in groups if sum(row.group_id == group for row in grouped) > 1),
        unrepresentable_classes=absent,
        unresolved_near_duplicate_risk="aHash/pHash candidates remain unresolved; they are not grouped or treated as duplicates.",
        executable_for_training=False,
        blocking_reason="B3C gates and a future-independent-test exclusion policy are not approved; no training selection is emitted.",
    )


def protected_image_reference(
    root: Path, record: ManifestRecord, config: ExperimentConfig
) -> Path:
    """Validate a local manifest reference without copying, moving, or opening it."""
    if (record.source_id, record.original_label) not in {
        (item.source_id, item.original_label) for item in config.classes
    }:
        raise ValueError("Record label is not in the experimental catalog")
    return resolve_image_path(root, record.image_path)


@dataclass(frozen=True)
class GroupApproval:
    """Explicit human approval of one complete group's state, with evidence."""

    state: State
    reviewer: str
    date: str
    evidence: str


@dataclass(frozen=True)
class ProtectedSelection:
    """In-memory technical proposal; never an authorization or a partition."""

    assignments: tuple[Assignment, ...]
    class_counts: tuple[tuple[str, str, int], ...]
    seed: int
    approvals: tuple[tuple[str, GroupApproval], ...]
    candidate_evidence: tuple[tuple[str, tuple[str, str, str, str]], ...]
    executable_for_training: bool = False


def select_protected_preliminary(
    records: Iterable[ManifestRecord],
    assignments: Iterable[Assignment],
    approvals: Mapping[str, GroupApproval],
    candidates: Iterable[AuditCandidate],
    decision_export: object,
    decision_evidence: Mapping[str, tuple[str, str, str]],
    config: ExperimentConfig,
) -> ProtectedSelection:
    """Validate the complete supplied inventory and propose whole eligible groups.

    The caller must supply the complete versioned inventory and complete candidate
    queue; this function cannot independently prove their external completeness.
    Evidence is traceability metadata, not proof of scientific independence.
    """
    config.validate()
    if config != first_experiment_config():
        raise ValueError("The frozen preliminary experiment contract is required")
    raw, assigned, edges = tuple(records), tuple(assignments), tuple(candidates)
    if not raw or any(not row.sha256 or not row.sha256.strip() for row in raw):
        raise ValueError("Complete inventory with existing SHA-256 evidence is required")
    ids = [edge.candidate_id for edge in edges]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate candidate identifier")
    decisions = validate_decision_export(decision_export, edges)
    if {item["candidate_id"] for item in decisions} != set(ids) or set(decision_evidence) != set(ids):
        raise ValueError("Every candidate requires a reviewed decision and evidence")
    if any(len(value) != 3 or any(not isinstance(part, str) or not part.strip()
                                  for part in value) for value in decision_evidence.values()):
        raise ValueError("Candidate reviewer, date and evidence are required")
    if any(item["decision"] == "pendiente_de_revision" for item in decisions):
        raise ValueError("Pending candidate decision")
    labels = {(item.source_id, item.original_label): str(item.index) for item in config.classes}
    confirmed = confirmed_groups_from_decisions(decision_export, edges)
    grouped = prepare_grouped_records(raw, labels, confirmed)
    valid_labels = set(labels)
    validate_assignments(assigned, valid_labels)
    expected = {row.key: row for row in grouped}
    actual = {item.record.key: item.record for item in assigned}
    if actual != expected:
        raise ValueError("Assignments must cover the complete validated groups and provenance")
    groups = {row.group_id for row in grouped}
    if set(approvals) != groups:
        raise ValueError("Every group requires an explicit approval; unknown groups are rejected")
    for approval in approvals.values():
        if (not isinstance(approval, GroupApproval) or not isinstance(approval.state, State)
                or any(not isinstance(value, str) or not value.strip()
                       for value in (approval.reviewer, approval.date, approval.evidence))):
            raise ValueError("Group approval requires state, reviewer, date and evidence")
    if any(approvals[item.record.group_id].state != item.state for item in assigned):
        raise ValueError("Assignment conflicts with approved group state")
    evidence = {item["candidate_id"]: (item["decision"], *decision_evidence[item["candidate_id"]])
                for item in decisions}
    # Reuse the reservation contract to reject contradictory reviewed relations.
    propose_reservations(
        grouped, edges, {group: (approval.state, approval.evidence)
                         for group, approval in approvals.items()},
        valid_labels=valid_labels, decisions=evidence,
    )
    eligible: dict[str, list[Assignment]] = defaultdict(list)
    for item in assigned:
        if item.state == State.DESARROLLO_CANDIDATO:
            eligible[item.record.group_id].append(item)
    available = Counter((item.record.key.source_id, item.record.original_label)
                        for members in eligible.values() for item in members)
    if set(available) != valid_labels:
        raise ValueError("Eligible development groups must cover all 18 original labels")
    order = sorted(eligible)
    random.Random(config.seed).shuffle(order)
    # Rare labels get first choice; each indivisible group must fit the cap.
    selected: set[str] = set()
    size = 0
    covered: set[tuple[str, str]] = set()
    for label in sorted(valid_labels, key=lambda key: (available[key], key)):
        if label in covered:
            continue
        options = [group for group in order if group not in selected
                   and any((x.record.key.source_id, x.record.original_label) == label
                           for x in eligible[group])
                   and size + len(eligible[group]) <= config.resource_limits.max_images]
        if not options:
            raise ValueError("Whole groups cannot preserve all labels within the image limit")
        group = min(options, key=lambda name: (len(eligible[name]), order.index(name)))
        selected.add(group)
        size += len(eligible[group])
        covered.update((x.record.key.source_id, x.record.original_label) for x in eligible[group])
    for group in order:
        if group not in selected and size + len(eligible[group]) <= config.resource_limits.max_images:
            selected.add(group)
            size += len(eligible[group])
    result = tuple(sorted((item for group in selected for item in eligible[group]),
                          key=lambda item: item.record.key))
    counts = Counter((item.record.key.source_id, item.record.original_label) for item in result)
    return ProtectedSelection(
        result, tuple((*key, counts[key]) for key in sorted(valid_labels)), config.seed,
        tuple(sorted(approvals.items())), tuple(sorted(evidence.items())),
    )
