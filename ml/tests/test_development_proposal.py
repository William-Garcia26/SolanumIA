from solanumia_ml.development_proposal import plan_candidates
from solanumia_ml.reservation import State, propose_reservations
from solanumia_ml.splitting import RecordKey, SplitPlanningRecord
from solanumia_ml.visual_audit import AuditCandidate, ImageReference


def test_proposal_keeps_similarity_components_and_test_protected():
    def row(path, group):
        return SplitPlanningRecord(RecordKey("s", path), "label", "label", group, "source")

    rows = [row("test/a", "a"), row("train/b", "b"), row("train/c", "c"),
            row("train/d", "d"), row("train/e", "e"), row("train/f", "f"),
            row("train/g", "g"), row("train/h", "h")]
    def edge(first, second):
        return AuditCandidate(ImageReference("s", first, "label"),
                              ImageReference("s", second, "label"), 1, "review")

    candidates = [edge("test/a", "train/b"), edge("train/c", "train/d")]
    states = plan_candidates(rows, candidates, {"e"}, [(rows[4].key, rows[5].key)])
    assert states["a"] == states["b"] == State.PENDIENTE_DECISION
    assert states["e"] == states["f"] == State.PENDIENTE_DECISION
    assert states["c"] == states["d"]
    assert {states["g"], states["h"]} == {State.DESARROLLO_CANDIDATO, State.RESERVADO_EVALUACION}
    proposal = propose_reservations(rows, candidates, {key: (value, "proposal")
                                                       for key, value in states.items()},
                                    valid_labels={("s", "label")})
    assert proposal.unresolved_crossings == 0
    assert all(item.state == states[item.record.group_id] for item in proposal.assignments)
    assert states == plan_candidates(reversed(rows), reversed(candidates), {"e"},
                                     [(rows[4].key, rows[5].key)])
