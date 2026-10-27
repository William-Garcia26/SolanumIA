"""Unit coverage for explicit local inputs and opt-in telemetry."""

import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
import tensorflow as tf

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import train_fifth_experiment
import train_fourth_experiment
import train_sixth_experiment
from train_fifth_experiment import require_file as require_fifth_file
from train_fifth_experiment import select_expansion_rows
from train_fourth_experiment import build_observer, require_file
from train_sixth_experiment import (
    FINE_TUNE_LAYERS,
    configure_trainability,
    require_model_directory,
)

from solanumia_ml.training_observer import HttpTrainingObserver, NullTrainingObserver


def test_importing_trainers_does_not_construct_or_train_models(monkeypatch):
    def fail_if_called(*_args, **_kwargs):
        raise AssertionError("model construction during import")

    monkeypatch.setattr(tf.keras.applications, "MobileNetV2", fail_if_called)
    for module in (train_fourth_experiment, train_fifth_experiment, train_sixth_experiment):
        importlib.reload(module)


def test_explicit_files_do_not_fall_back_to_personal_paths(tmp_path):
    missing = tmp_path / "missing.json"
    with pytest.raises(FileNotFoundError, match="baseline"):
        require_file(missing, "baseline metadata")
    with pytest.raises(FileNotFoundError, match="fourth-experiment"):
        require_fifth_file(missing, "fourth-experiment baseline metadata")


def test_fifth_model_directory_requires_both_artifacts(tmp_path):
    with pytest.raises(FileNotFoundError, match="fifth-model"):
        require_model_directory(tmp_path)
    (tmp_path / "model.keras").write_bytes(b"not-a-model")
    with pytest.raises(FileNotFoundError, match="fifth-model"):
        require_model_directory(tmp_path)
    (tmp_path / "metadata.json").write_text("{}", encoding="utf-8")
    assert require_model_directory(tmp_path) == tmp_path


def test_telemetry_is_disabled_unless_requested(tmp_path):
    disabled = SimpleNamespace(observability_path=None, live=False, telemetry_endpoint=None)
    assert isinstance(build_observer(disabled, 2, 3), NullTrainingObserver)

    local = SimpleNamespace(observability_path=tmp_path / "telemetry.json", live=False, telemetry_endpoint=None)
    assert not isinstance(build_observer(local, 2, 3), NullTrainingObserver)

    live = SimpleNamespace(observability_path=None, live=True, telemetry_endpoint=None)
    observer = build_observer(live, 2, 3)
    assert isinstance(observer, HttpTrainingObserver)
    assert observer.endpoint == HttpTrainingObserver.ENDPOINT


def test_fifth_selection_keeps_all_rows_when_each_group_is_unique():
    accepted = [
        {"source_id": f"source-{index:03d}", "original_label": "label", "image_id": str(index)}
        for index in range(794)
    ]
    selected = select_expansion_rows(list(reversed(accepted)))
    assert [row["image_id"] for row in selected] == [str(index) for index in range(794)]


def test_sixth_fine_tuning_only_enables_authorized_convolutions():
    base = tf.keras.applications.MobileNetV2(include_top=False, weights=None, input_shape=(32, 32, 3))
    image = tf.keras.Input((32, 32, 3), name="image")
    x = tf.keras.layers.Rescaling(1 / 127.5, offset=-1, name="preprocessing")(image)
    x = base(x, training=False)
    x = tf.keras.layers.GlobalAveragePooling2D()(x)
    model = tf.keras.Model(image, tf.keras.layers.Dense(18, name="classification")(x))

    configured_base, layers = configure_trainability(model)

    assert configured_base is base
    assert layers == list(FINE_TUNE_LAYERS)
    assert not any(
        layer.trainable
        for layer in base.layers
        if isinstance(layer, tf.keras.layers.BatchNormalization)
    )
    assert np.array_equal(model.get_layer("classification").kernel.shape, (1280, 18))
