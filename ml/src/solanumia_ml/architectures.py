from typing import Literal

from .exceptions import ExperimentalStepPending

ArchitectureName = Literal["MobileNetV2", "EfficientNetB0", "ResNet50"]
SUPPORTED_ARCHITECTURES: tuple[ArchitectureName, ...] = (
    "MobileNetV2",
    "EfficientNetB0",
    "ResNet50",
)

PREPROCESSING_BY_ARCHITECTURE: dict[ArchitectureName, str] = {
    "MobileNetV2": "tensorflow.keras.applications.mobilenet_v2.preprocess_input",
    "EfficientNetB0": "tensorflow.keras.applications.efficientnet.preprocess_input",
    "ResNet50": "tensorflow.keras.applications.resnet50.preprocess_input",
}


def preprocessing_for(architecture: ArchitectureName) -> str:
    """Return the Keras preprocessing contract without importing TensorFlow."""
    try:
        return PREPROCESSING_BY_ARCHITECTURE[architecture]
    except KeyError as error:
        raise ValueError(f"Unsupported architecture: {architecture}") from error


def build_architecture(_: ArchitectureName) -> None:
    """Reserved for a data-informed TensorFlow/Keras construction.

    No pretrained weights are requested and no output dimension is assumed in Fase 1.
    """
    raise ExperimentalStepPending(
        "Architecture construction requires approved class inventory and experiment config."
    )
