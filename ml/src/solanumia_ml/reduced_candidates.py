"""Reduce an existing candidate manifest without granting authorization."""
from collections import defaultdict

from .splitting import RecordKey


def reduce_candidates(manifest_rows, records, edges, relations, excluded_groups):
    """Remove whole components with similarity links, test or exclusions.

    The complete inventory and all existing links are required. The returned rows
    retain their original partitions and authorization status.
    """
    rows, edges, relations = tuple(records), tuple(edges), tuple(relations)
    by_key = {row.key: row for row in rows}
    if len(by_key) != len(rows):
        raise ValueError("Duplicate inventory identity")
    parent = {row.group_id: row.group_id for row in rows}
    if not parent or "" in parent or set(excluded_groups) - set(parent):
        raise ValueError("Invalid group inventory")

    def root(group):
        while parent[group] != group:
            parent[group] = parent[parent[group]]
            group = parent[group]
        return group

    def join(a, b):
        if a not in by_key or b not in by_key:
            raise ValueError("Unknown relation endpoint")
        a, b = root(by_key[a].group_id), root(by_key[b].group_id)
        if a != b:
            parent[max(a, b)] = min(a, b)

    pairs = [(RecordKey(e.first.source_id, e.first.image_path),
              RecordKey(e.second.source_id, e.second.image_path)) for e in edges]
    for a, b in (*pairs, *relations):
        join(a, b)
    components = defaultdict(set)
    for row in rows:
        components[root(row.group_id)].add(row.key)
    selected = defaultdict(list)
    seen = set()
    for item in manifest_rows:
        key = RecordKey(item["source_id"], item["relative_path"])
        if key not in by_key or key in seen or item["image_id"] != f"{key.source_id}:{key.image_path}":
            raise ValueError("Unknown or duplicate candidate")
        seen.add(key)
        component = root(by_key[key].group_id)
        if (item["component_id"] != component or item["original_label"] != by_key[key].original_label
                or item["authorization_status"] != "NO_AUTORIZADO"
                or item["proposed_partition"] not in {"desarrollo", "evaluacion_provisional"}):
            raise ValueError("Candidate metadata mismatch")
        selected[component].append(item)
    blocked = {root(by_key[a].group_id) for a, _ in (*pairs, *relations)}
    result = []
    for component, items in selected.items():
        keys = {RecordKey(item["source_id"], item["relative_path"]) for item in items}
        members = [by_key[key] for key in components[component]]
        if keys != components[component] or len({item["proposed_partition"] for item in items}) != 1:
            raise ValueError("Incomplete or divided component")
        if (component in blocked or any(row.group_id in excluded_groups or
                row.key.image_path.replace("\\", "/").split("/", 1)[0].casefold() == "test"
                for row in members) or len({(row.key.source_id, row.original_label) for row in members}) != 1):
            continue
        result.extend(items)
    return tuple(result)
