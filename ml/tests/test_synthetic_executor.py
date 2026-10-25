import inspect
import math

import pytest

from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.preliminary import run_preliminary_training
from solanumia_ml.synthetic_executor import run_synthetic_training
from solanumia_ml.training import train_experiment


def test_interface_and_resource_limits():
    assert set(inspect.signature(run_synthetic_training).parameters) == {"epochs", "batch_size"}
    for arguments in ({"epochs": 0}, {"epochs": 4}, {"epochs": True},
                      {"batch_size": 0}, {"batch_size": 3}, {"batch_size": 1.5}):
        with pytest.raises(ValueError):
            run_synthetic_training(**arguments)
    for arguments in ({"dataset": "real"}, {"plan": object()}, {"path": "real"}):
        with pytest.raises(TypeError):
            run_synthetic_training(**arguments)
    with pytest.raises(ExperimentalStepPending):
        run_preliminary_training(authorized=True)
    with pytest.raises(ExperimentalStepPending):
        train_experiment(authorized=True)


@pytest.mark.tensorflow
def test_multi_epoch_training_and_artifact_roundtrip(monkeypatch):
    tf = pytest.importorskip("tensorflow")
    builder = tf.keras.applications.MobileNetV2
    weights = []

    def record_weights(*args, **kwargs):
        weights.append(kwargs.get("weights"))
        return builder(*args, **kwargs)

    monkeypatch.setattr(tf.keras.applications, "MobileNetV2", record_weights)
    result = run_synthetic_training(epochs=3, batch_size=2)
    print(result)
    assert weights == [None]
    assert len(result.losses) == 3 and all(math.isfinite(x) for x in result.losses)
    assert math.isfinite(result.weight_change) and result.weight_change > 0
    assert result.reload_max_difference <= 1e-6
    assert result.configuration["epochs"] == 3
    assert result.configuration["batch_size"] == 2
    assert result.seed == result.configuration["seed"]
    assert result.model_version and result.classification == "synthetic_technical_test_only"
