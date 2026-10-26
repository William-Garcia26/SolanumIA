import json
import math
import tempfile
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
from PIL import Image

from solanumia_ml.architectures import preprocessing_function_for
from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.real_trainer import (
    TrainingOptions,
    _execute_batches,
    train_real_selection,
)


def test_real_entry_is_unconditionally_blocked(tmp_path):
    forged = SimpleNamespace(approval_sha256="a" * 64, manifest_sha256="b" * 64,
                             selection_version="fake", seed=42, reviewer="reviewer")
    for selection in (None, {"authorized": True, "b3c": "AUTORIZADO"}, forged):
        with pytest.raises(ExperimentalStepPending, match="B3C"):
            train_real_selection(selection, output_dir=tmp_path, authorized=True,
                                 registry_path=tmp_path, trusted_approval_sha256="a" * 64)
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("options", [TrainingOptions(0, 1), TrainingOptions(4, 1),
                                     TrainingOptions(1, 0), TrainingOptions(1, 17),
                                     TrainingOptions(True, 1)])
def test_invalid_options(options):
    with pytest.raises(ValueError):
        options.validate()


def test_rejects_invalid_classes_and_counts(tmp_path):
    config = first_experiment_config()
    with pytest.raises(ValueError, match="All 18"):
        _execute_batches(config, TrainingOptions(), [(tmp_path / "x", 0)], tmp_path / "out")
    with pytest.raises(ValueError, match="class index"):
        _execute_batches(config, TrainingOptions(), [(tmp_path / "x", 18)], tmp_path / "out")
    altered = replace(config, classes=tuple(replace(c, original_label="other") if c.index == 0 else c
                                           for c in config.classes))
    with pytest.raises(ValueError, match="18-class"):
        _execute_batches(altered, TrainingOptions(), [], tmp_path / "out")
    assert not (tmp_path / "out").exists()


@pytest.mark.tensorflow
def test_synthetic_epoch_and_artifacts(tmp_path):
    tf = pytest.importorskip("tensorflow")
    with tempfile.TemporaryDirectory(dir=tmp_path, prefix="synthetic-engine-") as directory:
        root = Path(directory)
        references = []
        for index in range(18):
            path = root / f"{index}.png"
            Image.new("RGB", (8, 8), (index * 10, 100, 120)).save(path)
            references.append((path, index))
        output = root / "run"
        result = _execute_batches(first_experiment_config(), TrainingOptions(1, 2), references, output)
        assert (output / "model.keras").is_file()
        assert json.loads((output / "metadata.json").read_text(encoding="utf-8")) == json.loads(json.dumps(result))
        assert result["classification"] == "synthetic_technical_test_only"
        assert result["metrics"][0]["samples"] == 18
        assert math.isfinite(result["metrics"][0]["training_accuracy"])
        assert 0 <= result["metrics"][0]["training_accuracy"] <= 1
        assert math.isfinite(result["metrics"][0]["loss"])
        assert result["metrics"][0]["loss"] >= 0
        with tf.device("/CPU:0"):
            restored = tf.keras.models.load_model(
                output / "model.keras",
                custom_objects={"preprocess_input": preprocessing_function_for("MobileNetV2")},
            )
            predictions = restored(tf.zeros((1, 224, 224, 3)), training=False)
            assert tuple(predictions.shape) == (1, 18)
            assert bool(tf.reduce_all(tf.math.is_finite(predictions)).numpy())
            del restored
            tf.keras.backend.clear_session()
        with pytest.raises(FileExistsError):
            _execute_batches(first_experiment_config(), TrainingOptions(1, 2), references, output)
    assert not root.exists()
