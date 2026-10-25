"""Read-only B3C test-set protection analysis for existing aHash candidates.

This module deliberately works on in-memory assignments.  Candidates are not
duplicates, and its quarantine proposal is evidence for human review rather
than an instruction to exclude records or write a partition.
"""

from __future__ import annotations

from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from .splitting import RecordKey, SplitAssignment
from .visual_audit import AuditCandidate


@dataclass(frozen=True)
class TestCrossing:
    candidate: AuditCandidate
    first_split: str
    second_split: str
    connection_count: int
    contradictory_labels: bool
    minority_support: int


@dataclass(frozen=True)
class QuarantineProposal:
    """A bounded, in-memory proposal; records remain in their manifests."""

    record_keys: tuple[RecordKey, ...]
    candidate_ids: tuple[str, ...]
    crossing_pairs_removed: int
    crossing_pairs_remaining: int
    counts_by_label_source: tuple[tuple[str, str, int], ...]
    representation_warnings: tuple[str, ...]


def find_test_crossings(
    candidates: Iterable[AuditCandidate], assignments: Iterable[SplitAssignment]
) -> tuple[TestCrossing, ...]:
    """Find candidates (not unique photos) crossing test and another split."""
    rows = tuple(assignments)
    split_by_key = {item.record.key: item.split for item in rows}
    label_by_key = {item.record.key: item.record.original_label for item in rows}
    support = Counter((item.record.key.source_id, item.record.original_label) for item in rows)
    raw: list[tuple[AuditCandidate, str, str]] = []
    degree: Counter[RecordKey] = Counter()
    for candidate in candidates:
        first_key = RecordKey(candidate.first.source_id, candidate.first.image_path)
        second_key = RecordKey(candidate.second.source_id, candidate.second.image_path)
        try:
            first_split, second_split = split_by_key[first_key], split_by_key[second_key]
        except KeyError as error:
            raise ValueError("Candidate references a record missing from assignments") from error
        if "test" in {first_split, second_split} and first_split != second_split:
            raw.append((candidate, first_split, second_split))
            degree[first_key] += 1
            degree[second_key] += 1
    crossings = []
    for candidate, first_split, second_split in raw:
        first_key = RecordKey(candidate.first.source_id, candidate.first.image_path)
        second_key = RecordKey(candidate.second.source_id, candidate.second.image_path)
        crossings.append(TestCrossing(
            candidate, first_split, second_split,
            degree[first_key] + degree[second_key],
            label_by_key[first_key] != label_by_key[second_key],
            min(support[(first_key.source_id, label_by_key[first_key])], support[(second_key.source_id, label_by_key[second_key])]),
        ))
    return tuple(crossings)


def prioritize_test_crossings(
    crossings: Iterable[TestCrossing], limit: int = 25
) -> tuple[TestCrossing, ...]:
    """Deterministically rank existing candidates for review, never decide them."""
    if limit < 1:
        raise ValueError("Review limit must be positive")
    return tuple(sorted(crossings, key=lambda item: (
        item.candidate.hamming_distance_ahash_8x8,
        not item.contradictory_labels,
        -item.connection_count,
        item.candidate.first.source_id == item.candidate.second.source_id,
        item.minority_support,
        item.candidate.candidate_id,
    ))[:limit])


def propose_limited_quarantine(
    crossings: Iterable[TestCrossing], assignments: Iterable[SplitAssignment], *, max_records: int = 25
) -> QuarantineProposal:
    """Propose only test-side confirmed groups for a bounded set of candidates.

    Selecting the test endpoint is the smallest action that removes a crossing.
    Every member of its already-confirmed group is retained together.  The
    proposal refuses a group that would exceed the budget; it never broadens to
    an inferred similarity component.
    """
    if max_records < 1:
        raise ValueError("Quarantine budget must be positive")
    rows = tuple(assignments)
    by_key = {item.record.key: item for item in rows}
    group_members: dict[str, set[RecordKey]] = defaultdict(set)
    for item in rows:
        group_members[item.record.group_id].add(item.record.key)
    selected: set[RecordKey] = set()
    selected_ids: list[str] = []
    for crossing in prioritize_test_crossings(crossings, limit=max_records):
        first_key = RecordKey(crossing.candidate.first.source_id, crossing.candidate.first.image_path)
        second_key = RecordKey(crossing.candidate.second.source_id, crossing.candidate.second.image_path)
        test_key = first_key if crossing.first_split == "test" else second_key
        members = group_members[by_key[test_key].record.group_id]
        if len(selected | members) <= max_records:
            selected.update(members)
            selected_ids.append(crossing.candidate.candidate_id)
    all_crossings = tuple(crossings)
    remaining = sum(
        RecordKey(item.candidate.first.source_id, item.candidate.first.image_path) not in selected
        and RecordKey(item.candidate.second.source_id, item.candidate.second.image_path) not in selected
        for item in all_crossings
    )
    counts = Counter(
        (by_key[key].record.key.source_id, by_key[key].record.original_label) for key in selected
    )
    remaining_support = Counter(
        (item.record.key.source_id, item.record.original_label)
        for item in rows if item.record.key not in selected
    )
    warnings = tuple(
        f"{source_id}:{label} retains {count} records after proposed quarantine"
        for (source_id, label), count in sorted(remaining_support.items()) if count < 3
    )
    return QuarantineProposal(
        tuple(sorted(selected)), tuple(selected_ids), len(all_crossings) - remaining, remaining,
        tuple((source_id, label, count) for (source_id, label), count in sorted(counts.items())), warnings,
    )
