"""Aggregate-only reservation simulation using existing manifests and candidate queues."""

from collections import Counter

from audit_b3c_authorization import (
    CANDIDATES,
    MANIFESTS,
    RATIOS,
    SEED,
    _original_labels,
    _records,
)

from solanumia_ml.reservation import State, propose_reservations
from solanumia_ml.splitting import prepare_grouped_records, simulate_group_split
from solanumia_ml.visual_audit import load_candidates, load_manifest_references


def main():
    records = _records()
    grouped = prepare_grouped_records(records, _original_labels(records))
    candidates = load_candidates(CANDIDATES, load_manifest_references(MANIFESTS))
    valid = {(row.source_id, row.original_label) for row in records}
    baseline = propose_reservations(grouped, candidates, {}, valid_labels=valid)
    simulation = simulate_group_split(grouped, ratios=RATIOS, seed=SEED)
    intents = {item.record.group_id: (
        State.RESERVADO_EVALUACION if item.split == "test" else State.DESARROLLO_CANDIDATO,
        "Simulación 70/15/15 provisional",
    ) for item in simulation.assignments}
    result = propose_reservations(grouped, candidates, intents, valid_labels=valid)
    repeated = propose_reservations(reversed(grouped), reversed(candidates), intents, valid_labels=valid)
    assert result == repeated
    for title, proposal in (("initial", baseline), ("simulation", result)):
        group_counts = Counter()
        for state in State:
            group_counts[state.value] = len({a.record.group_id for a in proposal.assignments if a.state == state})
        print(title, "groups", dict(group_counts), "crossings", proposal.unresolved_crossings)
        for source, label in sorted(valid):
            counts = Counter(a.state.value for a in proposal.assignments
                             if (a.record.key.source_id, a.record.original_label) == (source, label))
            print(source, label, *(counts[state.value] for state in State), sep=" | ")
    print("candidates", len(candidates), "reproducible", result == repeated)


if __name__ == "__main__":
    main()
