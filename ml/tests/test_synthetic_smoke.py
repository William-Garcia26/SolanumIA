import inspect
import math

import pytest

from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.preliminary import run_preliminary_training
from solanumia_ml.synthetic_smoke import run_synthetic_smoke_test, synthetic_batch
from solanumia_ml.training import train_experiment


def test_smoke_has_no_external_data_inputs_and_official_paths_remain_blocked():
    assert not inspect.signature(run_synthetic_smoke_test).parameters
    assert not inspect.signature(synthetic_batch).parameters
    with pytest.raises(TypeError):
        run_synthetic_smoke_test('real-data')
    with pytest.raises(ExperimentalStepPending):
        run_preliminary_training(authorized=True)
    with pytest.raises(ExperimentalStepPending):
        train_experiment(authorized=True)


@pytest.mark.tensorflow
def test_synthetic_training_and_roundtrip():
    tf = pytest.importorskip('tensorflow')
    first, label = synthetic_batch()
    second, other_label = synthetic_batch()
    assert bool(tf.reduce_all(first == second))
    assert bool(tf.reduce_all(label == other_label))
    result = run_synthetic_smoke_test()
    print(result)
    assert result.output_shape == (1, 18)
    assert math.isfinite(result.loss)
    assert math.isfinite(result.gradient_norm) and result.gradient_norm > 0
    assert result.weight_change > 0
    assert result.reload_max_difference <= 1e-6
    assert result.classification == 'synthetic_technical_test_only'
