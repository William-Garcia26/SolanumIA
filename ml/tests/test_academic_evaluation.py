import sys
from pathlib import Path

from solanumia_ml.experiment import first_experiment_config

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from evaluate_academic_experiment import calculate_metrics


def test_metrics_and_undefined_precision():
    classes = first_experiment_config().classes[:3]
    result = calculate_metrics([0, 0, 1, 2], [0, 1, 1, 1], classes)
    assert result["confusion_matrix"] == [[1, 1, 0], [0, 1, 0], [0, 1, 0]]
    assert result["accuracy"] == 0.5
    assert result["correct"] == 2
    assert result["prediction_counts"] == [1, 3, 0]
    assert result["balanced_accuracy"] == 0.5
    assert abs(result["macro_f1"] - (2 / 3 + 1 / 2) / 3) < 1e-12
    assert result["classes"][1]["precision"] == 1 / 3
    assert result["classes"][1]["recall"] == 1
    assert result["classes"][2]["precision"] is None
    assert result["classes"][2]["f1"] == 0
    assert not result["single_category_prediction"]
