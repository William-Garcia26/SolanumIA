import csv
import sys
from collections import Counter
from pathlib import Path

import pytest

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.real_trainer import TrainingOptions, _execute_candidate_batches
from solanumia_ml.reduced_candidates import reduce_candidates

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from materialize_candidate_plan import CSV_PATH, inputs


def test_reduced_existing_selection():
    records, edges, excluded, relations, _ = inputs()
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    reduced = reduce_candidates(rows, records, edges, relations, excluded)
    assert len(reduced) == 559
    assert len({r["component_id"] for r in rows} - {r["component_id"] for r in reduced}) == 10
    counts = Counter((r["source_id"], r["original_label"], r["proposed_partition"]) for r in reduced)
    labels = {(r.key.source_id, r.original_label) for r in records}
    assert len(labels) == 18
    assert all(counts[s, label, part] for s, label in labels
               for part in ("desarrollo", "evaluacion_provisional"))
    assert Counter(r["proposed_partition"] for r in reduced) == {
        "desarrollo": 485, "evaluacion_provisional": 74}
    assert all(r["authorization_status"] == "NO_AUTORIZADO" for r in reduced)
    assert all(not r["relative_path"].lower().startswith("test/") for r in reduced)
    with pytest.raises(ValueError, match="Incomplete"):
        reduce_candidates(rows[1:], records, edges, relations, excluded)


def test_executor_requests_only_development(monkeypatch, tmp_path):
    from types import SimpleNamespace

    from solanumia_ml import real_trainer

    records = tuple(SimpleNamespace(partition="desarrollo", class_index=i) for i in range(18))
    records += (SimpleNamespace(partition="evaluacion_provisional", class_index=0),)
    manifest = SimpleNamespace(records=records)
    requested = []
    def batches(_manifest, partition, *, batch_size):
        requested.append(partition)
        yield "pixels", "labels", ()
    def train(_config, _options, factory, _output):
        return list(factory())
    monkeypatch.setattr(real_trainer, "inspect_candidate_batches", batches)
    monkeypatch.setattr(real_trainer, "_train_batches", train)
    assert _execute_candidate_batches(first_experiment_config(), TrainingOptions(1, 2), manifest, tmp_path) == [
        ("pixels", "labels")]
    assert requested == ["desarrollo"]
