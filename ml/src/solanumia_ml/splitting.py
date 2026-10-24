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


def _validate_prepared_records(records: tuple[SplitPlanningRecord, ...]) -> None:
    for record in records:
        if not record.canonical_label or not record.group_id:
            raise ValueError("Prepared records need canonical_label and group_id")
