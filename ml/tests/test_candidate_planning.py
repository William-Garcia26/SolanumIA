import csv
import sys
from collections import defaultdict
from pathlib import Path

import pytest

from solanumia_ml.candidate_planning import plan_unapproved
from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.real_trainer import train_real_selection
from solanumia_ml.splitting import RecordKey, SplitPlanningRecord
from solanumia_ml.visual_audit import AuditCandidate, ImageReference

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from materialize_candidate_plan import CSV_PATH, SEED, VERSION, inputs


def test_indivisible_components_and_deficits():
    rows = [SplitPlanningRecord(RecordKey("s", f"train/{i}"), "label", "label", "g" + str(i // 2), "s")
            for i in range(4)]
    chosen, counts = plan_unapproved(rows, (), set(), (), {("s", "label"): (3, 1)}, 42)
    assert counts[("s", "label")] == (2, 0)
    assert len(chosen) == 2
    assert len({item.component_id for item in chosen}) == 1


def test_test_and_relation_components_are_blocked():
    rows = [SplitPlanningRecord(RecordKey("s", path), "label", "label", str(i), "s")
            for i, path in enumerate(("test/a", "train/b", "train/c", "train/d", "train/e"))]
    edge = AuditCandidate(ImageReference("s", "test/a", "label"),
                          ImageReference("s", "train/b", "label"), 1, "review")
    chosen, counts = plan_unapproved(rows, [edge], {"2"}, [(rows[2].key, rows[3].key)],
                                     {("s", "label"): (1, 0)}, 1)
    assert counts[("s", "label")] == (1, 0)
    assert chosen[0].record.key == rows[4].key


def test_actual_csv_matches_graph_and_training_rejects():
    rows, edges, excluded, relations, quotas = inputs()
    chosen, counts = plan_unapproved(rows, edges, excluded, relations, quotas, SEED)
    assert (chosen, counts) == plan_unapproved(reversed(rows), reversed(edges), excluded,
                                               reversed(relations), quotas, SEED)
    with CSV_PATH.open(encoding="utf-8", newline="") as source:
        csv_rows = list(csv.DictReader(source))
    assert len(csv_rows) == len(chosen) == len({row["image_id"] for row in csv_rows})
    assert all(row["authorization_status"] == "NO_AUTORIZADO" and row["selection_seed"] == str(SEED)
               and row["selection_version"] == VERSION for row in csv_rows)
    assert {(x.record.key.source_id, x.record.key.image_path, x.component_id, x.partition) for x in chosen} == {
        (r["source_id"], r["relative_path"], r["component_id"], r["proposed_partition"]) for r in csv_rows}
    assert all(r["image_id"] == r["source_id"] + ":" + r["relative_path"] for r in csv_rows)
    assert {(x.record.key.source_id, x.record.key.image_path, x.record.original_label) for x in chosen} == {
        (r["source_id"], r["relative_path"], r["original_label"]) for r in csv_rows}
    assert len(counts) == 18 and all(dev and ev for dev, ev in counts.values())
    assert sum(x[0] for x in counts.values()) == 503
    assert sum(x[1] for x in counts.values()) == 88
    assert all(counts[label][i] <= quota[i] for label, quota in quotas.items() for i in (0, 1))
    neighbors = defaultdict(set)
    groups = defaultdict(list)
    by_key = {r.key: r for r in rows}
    for row in rows:
        groups[row.group_id].append(row.key)
    for members in groups.values():
        for key in members[1:]:
            neighbors[members[0]].add(key)
            neighbors[key].add(members[0])
    pairs = [(RecordKey(e.first.source_id, e.first.image_path),
              RecordKey(e.second.source_id, e.second.image_path)) for e in edges] + list(relations)
    for first, second in pairs:
        neighbors[first].add(second)
        neighbors[second].add(first)
    selected = {x.record.key: x for x in chosen}
    visited = set()
    for key in selected:
        if key in visited:
            continue
        stack, component = [key], set()
        while stack:
            node = stack.pop()
            if node not in component:
                component.add(node)
                stack.extend(neighbors[node] - component)
        visited.update(component)
        assert component <= selected.keys()
        assert len({selected[node].component_id for node in component}) == 1
        assert len({selected[node].partition for node in component}) == 1
        assert all(by_key[node].group_id not in excluded and
                   node.image_path.replace("\\", "/").split("/", 1)[0].lower() != "test"
                   for node in component)
    with pytest.raises(ExperimentalStepPending, match="blocked"):
        train_real_selection(CSV_PATH)
