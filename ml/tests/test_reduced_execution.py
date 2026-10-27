import csv
import hashlib
import io

import pytest
from PIL import Image

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import (
    CandidateImage,
    CandidateManifest,
    inspect_candidate_batches,
)
from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.real_trainer import (
    TrainingOptions,
    _execute_candidate_batches,
    _orchestrate_reduced_candidate_test,
    _prepare_reduced_candidate_execution,
)


def test_preparation_orchestration_and_bytes(monkeypatch, tmp_path):
    from solanumia_ml import real_trainer

    cls = first_experiment_config().classes[0]
    path = tmp_path / "image.png"
    Image.new("RGB", (3, 3), (50, 80, 100)).save(path)
    row = {"image_id": f"{cls.source_id}:image.png", "source_id": cls.source_id,
           "original_label": cls.original_label, "component_id": "group",
           "proposed_partition": "desarrollo", "relative_path": "image.png",
           "authorization_status": "NO_AUTORIZADO", "selection_version": "v1"}
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=list(row))
    writer.writeheader()
    writer.writerow(row)
    payload = buf.getvalue().encode()
    digest = hashlib.sha256(payload).hexdigest()
    record = ManifestRecord("image.png", "dataset", cls.original_label, source_id=cls.source_id,
                            sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    monkeypatch.setattr(real_trainer, "reduce_candidates", lambda *_: (row,))
    monkeypatch.setattr(real_trainer, "_verified_inventory", lambda *_: (record,))
    monkeypatch.setattr(real_trainer, "prepare_grouped_records", lambda *_: ())
    args = (payload, digest, {cls.source_id: tmp_path}, {}, (), (), (), (), set())
    manifest, inventory = _prepare_reduced_candidate_execution(*args)
    pixels, labels, _ = next(inspect_candidate_batches(manifest, "desarrollo", inventory=inventory))
    assert pixels.shape == (1, 224, 224, 3) and labels.tolist() == [0]
    called = []
    def execute(config, options, selected, output, *, inventory):
        called.append((config, options, selected, output, inventory))
        return "engine"
    monkeypatch.setattr(real_trainer, "_execute_candidate_batches", execute)
    assert _orchestrate_reduced_candidate_test(*args, tmp_path / "out") == "engine"
    config, options, selected, _, used = called[0]
    assert config.architecture == "MobileNetV2" and len(config.classes) == 18
    assert options.epochs == 1 and options.batch_size == 4
    assert selected == manifest and used == inventory
    with pytest.raises(ValueError, match="fingerprint"):
        _prepare_reduced_candidate_execution(payload, "0" * 64, *args[2:])
    Image.new("RGB", (3, 3), (20, 30, 40)).save(path)
    with pytest.raises(ValueError, match="differs from inventory"):
        next(inspect_candidate_batches(manifest, "desarrollo", inventory=inventory))
    with pytest.raises(ValueError, match="differs from inventory"):
        _prepare_reduced_candidate_execution(*args)


def test_candidate_executor_consumes_only_development(monkeypatch, tmp_path):
    from solanumia_ml import real_trainer

    config = first_experiment_config()
    records, inventory = [], []
    for index, cls in enumerate(config.classes):
        path = tmp_path / f"{index}.png"
        Image.new("RGB", (2, 2), (index, 0, 0)).save(path)
        records.append(CandidateImage(str(index), cls.source_id, cls.original_label, path.name,
                                      str(index), "desarrollo", "NO_AUTORIZADO", "v1", index, path))
        inventory.append(ManifestRecord(path.name, "dataset", cls.original_label,
                                        source_id=cls.source_id,
                                        sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
    evaluation = tmp_path / "evaluation.png"
    Image.new("RGB", (2, 2), (255, 0, 0)).save(evaluation)
    cls = config.classes[0]
    records.append(CandidateImage("evaluation", cls.source_id, cls.original_label, evaluation.name,
                                  "evaluation", "evaluacion_provisional", "NO_AUTORIZADO",
                                  "v1", 0, evaluation))
    inventory.append(ManifestRecord(evaluation.name, "dataset", cls.original_label,
                                    source_id=cls.source_id,
                                    sha256=hashlib.sha256(evaluation.read_bytes()).hexdigest()))
    manifest = CandidateManifest("synthetic", "v1", tuple(records))

    def train(_config, _options, batches, _output):
        return [int(label) for _, labels in batches() for label in labels]

    monkeypatch.setattr(real_trainer, "_train_batches", train)
    assert _execute_candidate_batches(config, TrainingOptions(1, 4), manifest, tmp_path / "out",
                                      inventory=tuple(inventory)) == list(range(18))
