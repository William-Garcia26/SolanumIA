from typing import Literal

from .exceptions import ExperimentalStepPending

ArchitectureName = Literal["MobileNetV2", "EfficientNetB0", "ResNet50"]
SUPPORTED_ARCHITECTURES: tuple[ArchitectureName, ...] = (
    "MobileNetV2",
    "EfficientNetB0",
    "ResNet50",
)


def build_architecture(_: ArchitectureName) -> None:
    """Reserved for a data-informed TensorFlow/Keras construction.

    No pretrained weights are requested and no output dimension is assumed in Fase 1.
    """
    raise ExperimentalStepPending(
        "Architecture construction requires approved class inventory and experiment config."
    )
