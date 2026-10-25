from solanumia_ml.splitting import RecordKey, SplitAssignment, SplitPlanningRecord
from solanumia_ml.test_protection import (
    find_test_crossings,
    prioritize_test_crossings,
    propose_limited_quarantine,
)
from solanumia_ml.visual_audit import AuditCandidate, ImageReference


def _assignment(path: str, split: str, group: str, label: str = "healthy") -> SplitAssignment:
    row = SplitPlanningRecord(RecordKey("source", path), label, label, group, "synthetic")
    return SplitAssignment(row, split)


def _candidate(first: str, second: str, distance: int, first_label: str = "healthy", second_label: str = "healthy") -> AuditCandidate:
    return AuditCandidate(ImageReference("source", first, first_label), ImageReference("source", second, second_label), distance, "misma_fuente")


def test_priority_is_reproducible_and_uses_contradiction_and_connections() -> None:
    assignments = [_assignment("a.jpg", "test", "a"), _assignment("b.jpg", "train", "b"), _assignment("c.jpg", "train", "c", "disease")]
    crossings = find_test_crossings([_candidate("a.jpg", "b.jpg", 1), _candidate("a.jpg", "c.jpg", 1, second_label="disease")], assignments)
    assert prioritize_test_crossings(reversed(crossings), 2) == prioritize_test_crossings(crossings, 2)
    assert prioritize_test_crossings(crossings, 2)[0].contradictory_labels


def test_limited_quarantine_keeps_confirmed_groups_intact_and_is_in_memory() -> None:
    assignments = [_assignment("a.jpg", "test", "joined"), _assignment("a2.jpg", "test", "joined"), _assignment("b.jpg", "train", "b")]
    crossings = find_test_crossings([_candidate("a.jpg", "b.jpg", 0)], assignments)
    proposal = propose_limited_quarantine(crossings, assignments, max_records=2)
    assert proposal.record_keys == (RecordKey("source", "a.jpg"), RecordKey("source", "a2.jpg"))
    assert proposal.crossing_pairs_remaining == 0
