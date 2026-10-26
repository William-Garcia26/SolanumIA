import pytest

from solanumia_ml.reservation import (
    Assignment,
    State,
    propose_reservations,
    proposed_exclusion_groups,
    validate_assignments,
)
from solanumia_ml.splitting import RecordKey, SplitPlanningRecord
from solanumia_ml.visual_audit import AuditCandidate, ImageReference


def row(name, group):
    return SplitPlanningRecord(RecordKey("s", name), "rare", "rare", group, "dataset")


def test_group_integrity_and_traceability():
    a, b = row("a", "g"), row("b", "g")
    valid = {("s", "rare")}
    with pytest.raises(ValueError, match="crosses"):
        validate_assignments([Assignment(a, State.CUARENTENA, "review"),
                              Assignment(b, State.DESARROLLO_CANDIDATO, "review")], valid)
    with pytest.raises(ValueError, match="Repeated"):
        validate_assignments([Assignment(a, State.CUARENTENA, "review")] * 2, valid)
    with pytest.raises(ValueError, match="Invalid"):
        validate_assignments([Assignment(a, State.CUARENTENA, "")], valid)


def test_proposed_exclusions_cover_existing_groups_without_merging():
    a, b, c = row("a", "g"), row("b", "g"), row("c", "h")
    relations = {"11": (a.key, c.key), "pending": (b.key, c.key)}
    assert proposed_exclusion_groups([a, b, c], relations) == {
        "g": ("11", "pending"), "h": ("11", "pending")
    }
    with pytest.raises(ValueError, match="missing"):
        proposed_exclusion_groups([a, b], relations)


def test_default_pending_and_reproducible():
    rows = [row("a", "a"), row("b", "b")]
    valid = {("s", "rare")}
    result = propose_reservations(rows, [], {}, valid_labels=valid)
    assert result == propose_reservations(reversed(rows), [], {}, valid_labels=valid)
    assert all(item.state == State.PENDIENTE_DECISION for item in result.assignments)
    with pytest.raises(ValueError, match="label"):
        propose_reservations(rows, [], {}, valid_labels=set())


def test_unresolved_crossing_is_not_merged():
    a, b = row("a", "a"), row("b", "b")
    first = ImageReference("s", "a", "rare")
    second = ImageReference("s", "b", "rare")
    edge = AuditCandidate(first, second, 1, "review")
    intents = {"a": (State.DESARROLLO_CANDIDATO, "proposal"),
               "b": (State.RESERVADO_EVALUACION, "proposal")}
    result = propose_reservations([a, b], [edge], intents, valid_labels={("s", "rare")})
    assert result.unresolved_crossings == 1
    assert {item.state for item in result.assignments} == {State.PENDIENTE_DECISION}
    assert len({item.record.group_id for item in result.assignments}) == 2
    assert "Sin cobertura" in result.blocking_reason
    with pytest.raises(ValueError, match="not grouped"):
        propose_reservations([a, b], [edge], intents, valid_labels={("s", "rare")},
                             decisions={edge.candidate_id: ("duplicado_confirmado", "reviewer", "date", "evidence")})
    quarantined = propose_reservations(
        [a, b], [edge], {"a": (State.CUARENTENA, "ambiguous"),
                         "b": (State.RESERVADO_EVALUACION, "proposal")},
        valid_labels={("s", "rare")},
    )
    assert {item.state for item in quarantined.assignments} == {
        State.CUARENTENA, State.RESERVADO_EVALUACION
    }
