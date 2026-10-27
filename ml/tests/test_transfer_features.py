import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from check_transfer_features import feature_metrics


def test_feature_metrics_accepts_distinct_finite_vectors():
    result = feature_metrics([[0, 1, 2], [0, 2, 3]])
    assert result["max_image_difference"] == 1


@pytest.mark.parametrize("features", [
    [[1, 1], [2, 2]],
    [[0, 1], [0, 1]],
    [[0, np.nan], [1, 2]],
    [[0, 1]],
])
def test_feature_metrics_rejects_invalid_features(features):
    with pytest.raises(ValueError):
        feature_metrics(features)
