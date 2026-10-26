"""Non-authoritative group-level planning with conservative similarity barriers."""

from collections import Counter, defaultdict
from collections.abc import Iterable

from .reservation import State
from .splitting import RecordKey, SplitPlanningRecord
from .visual_audit import AuditCandidate


def plan_candidates(
    records: Iterable[SplitPlanningRecord],
    candidates: Iterable[AuditCandidate],
    excluded_groups: set[str],
    extra_relations: Iterable[tuple[RecordKey, RecordKey]],
) -> dict[str, State]:
    """Assign candidate states to entire similarity components, never approvals.

    Similarity edges are protective barriers, not confirmed identity. Components
    touching test or an excluded group remain pending. Reserve components are
    chosen only if each of their labels retains another component for development.
    """
    rows = tuple(records)
    by_key = {r.key: r for r in rows}
    if len(by_key) != len(rows):
        raise ValueError("Duplicate records")
    groups = {r.group_id for r in rows}
    if not groups or "" in groups or excluded_groups - groups:
        raise ValueError("Invalid group inventory or exclusions")
    parent = {group: group for group in groups}

    def root(group):
        while parent[group] != group:
            parent[group] = parent[parent[group]]
            group = parent[group]
        return group

    def join(first, second):
        if first not in by_key or second not in by_key:
            raise ValueError("Relation references unknown record")
        a, b = root(by_key[first].group_id), root(by_key[second].group_id)
        if a != b:
            parent[max(a, b)] = min(a, b)

    for edge in candidates:
        join(RecordKey(edge.first.source_id, edge.first.image_path),
             RecordKey(edge.second.source_id, edge.second.image_path))
    for first, second in extra_relations:
        join(first, second)
    components = defaultdict(list)
    for row in rows:
        components[root(row.group_id)].append(row)
    blocked = {component for component, members in components.items()
               if any(r.group_id in excluded_groups or
                      r.key.image_path.replace("\\", "/").split("/", 1)[0].lower() == "test"
                      for r in members)}
    eligible = {key: members for key, members in components.items() if key not in blocked}
    labels = {key: {(r.key.source_id, r.original_label) for r in members}
              for key, members in eligible.items()}
    availability = Counter(label for values in labels.values() for label in values)
    reserve = set()
    for label in sorted(availability, key=lambda item: (availability[item], item)):
        if any(label in labels[key] for key in reserve):
            continue
        options = [key for key in eligible if key not in reserve and label in labels[key]
                   and all(availability[item] > 1 for item in labels[key])]
        if options:
            chosen = min(options, key=lambda key: (len(eligible[key]), key))
            reserve.add(chosen)
            availability.subtract(labels[chosen])
    result = {}
    for component, members in components.items():
        state = (State.PENDIENTE_DECISION if component in blocked else
                 State.RESERVADO_EVALUACION if component in reserve else
                 State.DESARROLLO_CANDIDATO)
        for row in members:
            result[row.group_id] = state
    return result
