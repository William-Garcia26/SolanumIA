"""Review-only candidate planning; similarity links are protective barriers."""

import random
from collections import defaultdict
from dataclasses import dataclass

from .development_proposal import plan_candidates
from .reservation import State
from .splitting import RecordKey


@dataclass(frozen=True)
class Candidate:
    record: object
    component_id: str
    partition: str


def plan_unapproved(records, edges, excluded_groups, relations, quotas, seed):
    """Select entire conservative graph components, never approvals or identities.

    Multi-label components are excluded conservatively. Dynamic programming finds
    the best attainable pair of counts, prioritizing total, then development.
    """
    rows, edges, relations = tuple(records), tuple(edges), tuple(relations)
    by_key = {row.key: row for row in rows}
    if len(by_key) != len(rows):
        raise ValueError("Duplicate record")
    states = plan_candidates(rows, edges, excluded_groups, relations)
    parent = {row.group_id: row.group_id for row in rows}

    def root(group):
        while parent[group] != group:
            parent[group] = parent[parent[group]]
            group = parent[group]
        return group

    def join(first, second):
        if first not in by_key or second not in by_key:
            raise ValueError("Unknown relation endpoint")
        a, b = root(by_key[first].group_id), root(by_key[second].group_id)
        if a != b:
            parent[max(a, b)] = min(a, b)

    for edge in edges:
        join(RecordKey(edge.first.source_id, edge.first.image_path),
             RecordKey(edge.second.source_id, edge.second.image_path))
    for first, second in relations:
        join(first, second)
    components = defaultdict(list)
    for row in rows:
        components[root(row.group_id)].append(row)
    eligible = defaultdict(list)
    for component, members in sorted(components.items()):
        labels = {(row.key.source_id, row.original_label) for row in members}
        if (len(labels) == 1 and all(states[row.group_id] != State.PENDIENTE_DECISION
                                     for row in members)):
            eligible[next(iter(labels))].append((component, tuple(sorted(members, key=lambda r: r.key))))
    if set(quotas) != {(row.key.source_id, row.original_label) for row in rows}:
        raise ValueError("Quotas must cover the complete label inventory")
    rng = random.Random(seed)
    chosen = []
    counts = {}
    for label in sorted(quotas):
        development, evaluation = quotas[label]
        if any(type(n) is not int or n < 0 for n in (development, evaluation)):
            raise ValueError("Invalid quota")
        options = eligible[label][:]
        rng.shuffle(options)
        # Each state stores a persistent path, avoiding copying selected lists.
        paths = {(0, 0): None}
        for component, members in options:
            size = len(members)
            for (dev, ev), path in list(paths.items()):
                for target, state in (("desarrollo", (dev + size, ev)),
                                      ("evaluacion_provisional", (dev, ev + size))):
                    if state[0] <= development and state[1] <= evaluation and state not in paths:
                        paths[state] = (path, component, members, target)
            if (development, evaluation) in paths:
                break
        best = max(paths, key=lambda pair: (sum(pair), pair[0], pair[1]))
        counts[label] = best
        path = paths[best]
        while path is not None:
            path, component, members, target = path
            chosen.extend(Candidate(row, component, target) for row in members)
    return tuple(sorted(chosen, key=lambda item: item.record.key)), counts
