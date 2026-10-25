import pytest

from solanumia_ml.architectures import (
    SUPPORTED_ARCHITECTURES,
    build_architecture,
    preprocessing_for,
)
from solanumia_ml.exceptions import ExperimentalStepPending


def test_approved_architectures_are_declared_without_building_them() -> None:
    assert SUPPORTED_ARCHITECTURES == ("MobileNetV2", "EfficientNetB0", "ResNet50")
    with pytest.raises(ExperimentalStepPending):
        build_architecture("MobileNetV2")


def test_each_architecture_declares_its_keras_preprocessing_contract() -> None:
    assert preprocessing_for("MobileNetV2").endswith("mobilenet_v2.preprocess_input")
    assert preprocessing_for("EfficientNetB0").endswith("efficientnet.preprocess_input")
    assert preprocessing_for("ResNet50").endswith("resnet50.preprocess_input")
