"""Leakage-aware split planning and validation; never writes image data or splits."""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from .exceptions import ExperimentalStepPending
from .manifests import ManifestRecord
from .visual_audit import AuditCandidate, validate_decision_export


@dataclass(frozen=True, order=True)
class RecordKey:
    """Stable manifest identity; a relative path is unique only within its source."""

    source_id: str
    image_path: str


@dataclass(frozen=True)
class SplitPlanningRecord:
    """A manifest row enriched with a reviewed label and a leakage-control group."""

    key: RecordKey
    original_label: str
    canonical_label: str
    group_id: str
    source_dataset: str


@dataclass(frozen=True)
class SplitAssignment:
    """A proposed assignment, accepted only by validation utilities in this phase."""

    record: SplitPlanningRecord
    split: str


@dataclass(frozen=True)
class StratificationWarning:
    canonical_label: str
    group_count: int
    required_split_count: int
    message: str


@dataclass(frozen=True)
class SplitPlanningPreview:
    """Deterministic group order and audit counts, deliberately not a partition."""

    seed: int
    ordered_group_ids: tuple[str, ...]
    class_counts: tuple[tuple[str, int], ...]
    source_counts: tuple[tuple[str, int], ...]
    warnings: tuple[StratificationWarning, ...]


@dataclass(frozen=True)
class GroupingRiskAudit:
    """Traceable uncertainty summary; it never changes a grouping."""

    exact_group_count: int
    accepted_human_relation_count: int
    pending_candidate_count: int
    minority_labels: tuple[str, ...]
    insufficient_source_coverage: tuple[str, ...]
    conflicting_group_ids: tuple[str, ...]


@dataclass(frozen=True)
class SplitSimulation:
    """An in-memory, non-authoritative allocation proposal."""

    seed: int
    ratios: tuple[tuple[str, float], ...]
    assignments: tuple[SplitAssignment, ...]
    warnings: tuple[StratificationWarning, ...]
    conflicting_group_ids: tuple[str, ...]


def load_inspection_manifest_records(manifest_path: Path) -> tuple[ManifestRecord, ...]:
    """Read B3B's local inspection manifest without touching its source images."""
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
        raise TypeError("Inspection manifest must contain a records list")
    try:
        records = tuple(ManifestRecord(**row) for row in payload["records"])
    except (TypeError, ValueError) as error:
        raise ValueError("Inspection manifest contains an invalid record") from error
    return records


def prepare_grouped_records(
    records: Iterable[ManifestRecord],
    canonical_labels: dict[tuple[str, str], str],
    confirmed_groups: dict[RecordKey, str] | None = None,
) -> tuple[SplitPlanningRecord, ...]:
    """Prepare an in-memory grouping view from inspected manifests.

    Exact SHA-256 matches are joined automatically. ``confirmed_groups`` is for
    reviewed near-duplicates or acquisition metadata; it is never inferred from aHash.
    """
    rows = tuple(records)
    confirmed_groups = confirmed_groups or {}
    keys = [_record_key(row) for row in rows]
    if len(set(keys)) != len(keys):
        raise ValueError("Manifest contains repeated (source_id, image_path) entries")
    unknown_confirmed_keys = set(confirmed_groups).difference(keys)
    if unknown_confirmed_keys:
        raise ValueError("Confirmed group references an unknown manifest record")
    if any(not isinstance(group, str) or not group for group in confirmed_groups.values()):
        raise ValueError("Confirmed group identifiers must be non-empty strings")
    parent = {key: key for key in keys}

    def find(key: RecordKey) -> RecordKey:
        while parent[key] != key:
            parent[key] = parent[parent[key]]
            key = parent[key]
        return key

    def join(first: RecordKey, second: RecordKey) -> None:
        first_root, second_root = find(first), find(second)
        if first_root != second_root:
            parent[max(first_root, second_root)] = min(first_root, second_root)

    by_sha: dict[str, list[RecordKey]] = defaultdict(list)
    by_confirmed_group: dict[str, list[RecordKey]] = defaultdict(list)
    for row, key in zip(rows, keys, strict=True):
        label_key = (key.source_id, row.original_label)
        if label_key not in canonical_labels:
            raise ValueError(f"Unknown source label: {label_key}")
        if not canonical_labels[label_key]:
            raise ValueError(f"Empty canonical label for: {label_key}")
        if row.sha256:
            by_sha[row.sha256].append(key)
        group = confirmed_groups.get(key) or row.group_id
        if group:
            by_confirmed_group[group].append(key)
    for members in (*by_sha.values(), *by_confirmed_group.values()):
        for key in members[1:]:
            join(members[0], key)

    members_by_root: dict[RecordKey, list[RecordKey]] = defaultdict(list)
    for key in keys:
        members_by_root[find(key)].append(key)
    group_ids = {
        root: "group:" + "|".join(
            f"{key.source_id}:{key.image_path}" for key in sorted(members)
        )
        for root, members in members_by_root.items()
    }
    return tuple(
        SplitPlanningRecord(
            key=key,
            original_label=row.original_label,
            canonical_label=canonical_labels[(key.source_id, row.original_label)],
            group_id=group_ids[find(key)],
            source_dataset=row.source_dataset,
        )
        for row, key in sorted(zip(rows, keys, strict=True), key=lambda item: item[1])
    )


def confirmed_groups_from_decisions(
    payload: object, candidates: Iterable[AuditCandidate]
) -> dict[RecordKey, str]:
    """Turn only validated positive human decisions into stable group evidence.

    ``fotografias_diferentes`` and ``pendiente_de_revision`` deliberately have no
    grouping effect.  aHash is only used to identify a reviewed candidate here;
    it is never used as evidence by itself.
    """
    decisions = validate_decision_export(payload, candidates)
    parent: dict[RecordKey, RecordKey] = {}

    def find(key: RecordKey) -> RecordKey:
        parent.setdefault(key, key)
        if parent[key] != key:
            parent[key] = find(parent[key])
        return parent[key]

    for decision in decisions:
        if decision["decision"] not in {
            "duplicado_confirmado",
            "fotografias_relacionadas",
        }:
            continue
        first = _key_from_stable_id(decision["first_id"])
        second = _key_from_stable_id(decision["second_id"])
        first_root, second_root = find(first), find(second)
        if first_root != second_root:
            parent[max(first_root, second_root)] = min(first_root, second_root)
    members: dict[RecordKey, list[RecordKey]] = defaultdict(list)
    for key in parent:
        members[find(key)].append(key)
    return {
        key: "reviewed:" + "|".join(
            f"{item.source_id}:{item.image_path}" for item in sorted(group)
        )
        for group in members.values()
        for key in group
    }


def audit_grouping_risk(
    records: Iterable[ManifestRecord],
    prepared_records: Iterable[SplitPlanningRecord],
    decisions: Iterable[dict[str, str]] = (),
    *,
    candidates: Iterable[AuditCandidate] = (),
    minimum_examples: int = 3,
    minimum_sources: int = 2,
) -> GroupingRiskAudit:
    """Report known leakage and representation risks without resolving them."""
    if minimum_examples < 1 or minimum_sources < 1:
        raise ValueError("Minimum thresholds must be positive")
    raw_rows, rows, decision_rows = tuple(records), tuple(prepared_records), tuple(decisions)
    candidate_ids = {candidate.candidate_id for candidate in candidates}
    exact_group_count = sum(
        len(group) > 1
        for group in _members_by_sha(raw_rows).values()
    )
    accepted = sum(
        item.get("decision") in {"duplicado_confirmado", "fotografias_relacionadas"}
        for item in decision_rows
    )
    decisions_by_candidate = {
        item.get("candidate_id"): item.get("decision") for item in decision_rows
    }
    pending = (
        sum(
            decisions_by_candidate.get(candidate_id) in {None, "pendiente_de_revision"}
            for candidate_id in candidate_ids
        )
        if candidate_ids
        else sum(item.get("decision") == "pendiente_de_revision" for item in decision_rows)
    )
    counts = Counter(row.canonical_label for row in rows)
    sources_by_label: dict[str, set[str]] = defaultdict(set)
    labels_by_group: dict[str, set[str]] = defaultdict(set)
    for row in rows:
        sources_by_label[row.canonical_label].add(row.key.source_id)
        labels_by_group[row.group_id].add(row.canonical_label)
    return GroupingRiskAudit(
        exact_group_count=exact_group_count,
        accepted_human_relation_count=accepted,
        pending_candidate_count=pending,
        minority_labels=tuple(sorted(label for label, count in counts.items() if count < minimum_examples)),
        insufficient_source_coverage=tuple(sorted(label for label, sources in sources_by_label.items() if len(sources) < minimum_sources)),
        conflicting_group_ids=tuple(sorted(group for group, labels in labels_by_group.items() if len(labels) > 1)),
    )


def preview_group_split(
    records: Iterable[SplitPlanningRecord],
    *,
    seed: int,
    split_names: tuple[str, ...] = ("train", "validation", "test"),
) -> SplitPlanningPreview:
    """Return a seeded group order and feasibility audit without assigning a split."""
    if len(split_names) < 2 or len(set(split_names)) != len(split_names):
        raise ValueError("At least two unique split names are required")
    rows = tuple(records)
    _validate_prepared_records(rows)
    group_ids = sorted({row.group_id for row in rows})
    random.Random(seed).shuffle(group_ids)
    return SplitPlanningPreview(
        seed=seed,
        ordered_group_ids=tuple(group_ids),
        class_counts=tuple(sorted(Counter(row.canonical_label for row in rows).items())),
        source_counts=tuple(sorted(Counter(row.key.source_id for row in rows).items())),
        warnings=stratification_warnings(rows, split_names=split_names),
    )


def stratification_warnings(
    records: Iterable[SplitPlanningRecord],
    *,
    split_names: tuple[str, ...] = ("train", "validation", "test"),
) -> tuple[StratificationWarning, ...]:
    """Report labels that cannot be represented in every split at group level."""
    groups_by_label: dict[str, set[str]] = defaultdict(set)
    for row in records:
        groups_by_label[row.canonical_label].add(row.group_id)
    return tuple(
        StratificationWarning(
            canonical_label=label,
            group_count=len(groups),
            required_split_count=len(split_names),
            message=(
                "Group-stratified allocation is not viable: fewer confirmed groups "
                "than requested splits."
            ),
        )
        for label, groups in sorted(groups_by_label.items())
        if len(groups) < len(split_names)
    )


def simulate_group_split(
    records: Iterable[SplitPlanningRecord],
    *,
    ratios: dict[str, float],
    seed: int,
) -> SplitSimulation:
    """Simulate a deterministic group-level split without writing an artifact.

    The greedy score balances every observed (canonical label, source) cell and
    total split size.  Mixed-label groups remain indivisible and are reported.
    """
    rows = tuple(records)
    _validate_prepared_records(rows)
    _validate_ratios(ratios)
    split_names = tuple(ratios)
    by_group: dict[str, list[SplitPlanningRecord]] = defaultdict(list)
    for row in rows:
        by_group[row.group_id].append(row)
    group_ids = sorted(by_group)
    random.Random(seed).shuffle(group_ids)
    total_cells = Counter((row.canonical_label, row.key.source_id) for row in rows)
    total_records = len(rows)
    assigned_cells: dict[str, Counter[tuple[str, str]]] = defaultdict(Counter)
    assigned_sizes: Counter[str] = Counter()
    selected: dict[str, str] = {}
    for group_id in group_ids:
        group_cells = Counter((row.canonical_label, row.key.source_id) for row in by_group[group_id])
        def score(
            split: str,
            cells: Counter[tuple[str, str]] = group_cells,
            member_count: int = len(by_group[group_id]),
        ) -> tuple[float, float, str]:
            # Compare the *change* in normalized squared deviation.  Scoring only
            # the post-assignment absolute count error starves large-ratio splits:
            # an already-filled 15% split appears closer to its target than an
            # empty 70% split.  The delta instead rewards each assignment that
            # moves a split toward its own requested proportion.
            cell_error = sum(
                ((assigned_cells[split][cell] + count) / total - ratios[split]) ** 2
                - (assigned_cells[split][cell] / total - ratios[split]) ** 2
                for cell, count in cells.items()
                for total in (total_cells[cell],)
            )
            size_error = (
                ((assigned_sizes[split] + member_count) / total_records - ratios[split]) ** 2
                - (assigned_sizes[split] / total_records - ratios[split]) ** 2
            )
            return (cell_error, size_error, split)
        split = min(split_names, key=score)
        selected[group_id] = split
        assigned_cells[split].update(group_cells)
        assigned_sizes[split] += len(by_group[group_id])
    assignments = tuple(
        SplitAssignment(row, selected[row.group_id])
        for row in sorted(rows, key=lambda item: item.key)
    )
    validate_split_assignments(assignments)
    conflicts = _conflicting_group_ids(rows)
    return SplitSimulation(
        seed=seed,
        ratios=tuple(ratios.items()),
        assignments=assignments,
        warnings=stratification_warnings(rows, split_names=split_names),
        conflicting_group_ids=conflicts,
    )


def validate_split_assignments(assignments: Iterable[SplitAssignment]) -> None:
    """Reject route reuse and confirmed groups that cross proposed splits."""
    seen_keys: dict[RecordKey, str] = {}
    seen_groups: dict[str, str] = {}
    for assignment in assignments:
        if not assignment.split:
            raise ValueError("Split name is required")
        previous_split = seen_keys.setdefault(assignment.record.key, assignment.split)
        if previous_split != assignment.split:
            raise ValueError(
                f"Record {assignment.record.key} occurs in both {previous_split!r} "
                f"and {assignment.split!r}"
            )
        previous_group_split = seen_groups.setdefault(assignment.record.group_id, assignment.split)
        if previous_group_split != assignment.split:
            raise ValueError(
                f"Confirmed group {assignment.record.group_id!r} crosses "
                f"{previous_group_split!r} and {assignment.split!r}"
            )


def assignment_statistics(
    assignments: Iterable[SplitAssignment],
) -> tuple[tuple[str, str, str, int], ...]:
    """Return stable counts by split, canonical class, and source for auditing."""
    counts = Counter(
        (item.split, item.record.canonical_label, item.record.key.source_id)
        for item in assignments
    )
    return tuple(
        (split, label, source_id, count)
        for (split, label, source_id), count in sorted(counts.items())
    )


def plan_group_split(group_ids: Iterable[str]) -> None:
    """Keep final allocation blocked until protocol review is approved."""
    del group_ids
    raise ExperimentalStepPending(
        "Final group partitioning awaits approved protocol and reviewed groups."
    )


def _record_key(record: ManifestRecord) -> RecordKey:
    if not record.source_id:
        raise ValueError(f"Manifest record lacks source_id: {record.image_path}")
    if not record.image_path:
        raise ValueError("Manifest record lacks image_path")
    return RecordKey(record.source_id, record.image_path)


def _key_from_stable_id(value: str) -> RecordKey:
    source_id, separator, image_path = value.partition(":")
    if not separator or not source_id or not image_path:
        raise ValueError("Invalid reviewed image reference")
    return RecordKey(source_id, image_path)


def _members_by_sha(records: Iterable[ManifestRecord]) -> dict[str, list[ManifestRecord]]:
    members: dict[str, list[ManifestRecord]] = defaultdict(list)
    for record in records:
        if record.sha256:
            members[record.sha256].append(record)
    return members


def _conflicting_group_ids(records: Iterable[SplitPlanningRecord]) -> tuple[str, ...]:
    labels: dict[str, set[str]] = defaultdict(set)
    for record in records:
        labels[record.group_id].add(record.canonical_label)
    return tuple(sorted(group for group, values in labels.items() if len(values) > 1))


def _validate_ratios(ratios: dict[str, float]) -> None:
    if len(ratios) < 2 or any(not name or value <= 0 for name, value in ratios.items()):
        raise ValueError("Ratios require at least two named positive values")
    if abs(sum(ratios.values()) - 1.0) > 1e-9:
        raise ValueError("Ratios must sum to 1.0")


def _validate_prepared_records(records: tuple[SplitPlanningRecord, ...]) -> None:
    for record in records:
        if not record.canonical_label or not record.group_id:
            raise ValueError("Prepared records need canonical_label and group_id")
