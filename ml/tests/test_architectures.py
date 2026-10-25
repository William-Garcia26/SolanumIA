import gc

import pytest

from solanumia_ml.architectures import (
    IMAGE_SIZE,
    SUPPORTED_ARCHITECTURES,
    build_architecture,
    preprocessing_for,
)


def test_approved_architectures_are_declared() -> None:
    assert SUPPORTED_ARCHITECTURES == ("MobileNetV2", "EfficientNetB0", "ResNet50")
    assert IMAGE_SIZE == (224, 224)


def test_each_architecture_declares_its_keras_preprocessing_contract() -> None:
    assert preprocessing_for("MobileNetV2").endswith("mobilenet_v2.preprocess_input")
    assert preprocessing_for("EfficientNetB0").endswith("efficientnet.preprocess_input")
    assert preprocessing_for("ResNet50").endswith("resnet50.preprocess_input")


@pytest.mark.tensorflow
@pytest.mark.parametrize("architecture", SUPPORTED_ARCHITECTURES)
def test_architecture_builds_with_catalog_output_count_and_accepts_synthetic_tensor(
    architecture: str, monkeypatch: pytest.MonkeyPatch,
) -> None:
    tf = pytest.importorskip("tensorflow")
    builder = getattr(tf.keras.applications, architecture)
    supplied_weights = []

    def record_weights(*args, **kwargs):
        supplied_weights.append(kwargs.get("weights"))
        return builder(*args, **kwargs)

    monkeypatch.setattr(tf.keras.applications, architecture, record_weights)
    model = build_architecture(architecture, num_classes=18)
    output = model(tf.zeros((1, 224, 224, 3), dtype=tf.float32), training=False)
    assert model.output_shape == (None, 18)
    assert tuple(output.shape) == (1, 18)
    assert model.get_layer("classification").units == 18
    assert supplied_weights == [None]
    del model, output
    tf.keras.backend.clear_session()
    gc.collect()


def test_architecture_requires_catalog_count_and_expected_image_shape() -> None:
    with pytest.raises(ValueError, match="num_classes"):
        build_architecture("MobileNetV2", num_classes=0)
    with pytest.raises(ValueError, match="input_shape"):
        build_architecture("MobileNetV2", num_classes=18, input_shape=(128, 128, 3))
