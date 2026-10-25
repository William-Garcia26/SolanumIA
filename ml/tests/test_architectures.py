import pytest

from solanumia_ml.architectures import SUPPORTED_ARCHITECTURES, build_architecture
from solanumia_ml.exceptions import ExperimentalStepPending


def test_approved_architectures_are_declared_without_building_them() -> None:
    assert SUPPORTED_ARCHITECTURES == ("MobileNetV2", "EfficientNetB0", "ResNet50")
    with pytest.raises(ExperimentalStepPending):
        build_architecture("MobileNetV2")
