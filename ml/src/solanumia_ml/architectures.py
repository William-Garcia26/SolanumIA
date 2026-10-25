from collections.abc import Callable
from typing import Literal

ArchitectureName = Literal["MobileNetV2", "EfficientNetB0", "ResNet50"]
SUPPORTED_ARCHITECTURES: tuple[ArchitectureName, ...] = (
    "MobileNetV2",
    "EfficientNetB0",
    "ResNet50",
)
IMAGE_SIZE: tuple[int, int] = (224, 224)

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


def preprocessing_function_for(architecture: ArchitectureName) -> Callable:
    """Return the architecture-specific Keras preprocessing callable lazily."""
    import tensorflow as tf

    functions: dict[ArchitectureName, Callable] = {
        "MobileNetV2": tf.keras.applications.mobilenet_v2.preprocess_input,
        "EfficientNetB0": tf.keras.applications.efficientnet.preprocess_input,
        "ResNet50": tf.keras.applications.resnet50.preprocess_input,
    }
    try:
        return functions[architecture]
    except KeyError as error:
        raise ValueError(f"Unsupported architecture: {architecture}") from error


def build_architecture(
    architecture: ArchitectureName,
    *,
    num_classes: int,
    input_shape: tuple[int, int, int] = (224, 224, 3),
    classifier_activation: str | Callable | None = "softmax",
    base_trainable: bool = False,
):
    """Build one untrained image classifier with randomly initialized weights.

    ``num_classes`` must come from the approved source-preserving class catalog.
    The factory never loads pretrained weights (``weights=None``) and performs
    no fitting, image I/O, partitioning, or other experiment execution.
    """
    if architecture not in SUPPORTED_ARCHITECTURES:
        raise ValueError(f"Unsupported architecture: {architecture}")
    if num_classes < 1:
        raise ValueError("num_classes must be positive")
    if input_shape[:2] != IMAGE_SIZE or input_shape[2:] != (3,):
        raise ValueError("input_shape must be (224, 224, 3)")

    import tensorflow as tf

    builders: dict[ArchitectureName, Callable] = {
        "MobileNetV2": tf.keras.applications.MobileNetV2,
        "EfficientNetB0": tf.keras.applications.EfficientNetB0,
        "ResNet50": tf.keras.applications.ResNet50,
    }
    inputs = tf.keras.Input(shape=input_shape, name="image")
    x = tf.keras.layers.Lambda(
        preprocessing_function_for(architecture), name="preprocessing"
    )(inputs)
    base = builders[architecture](
        include_top=False,
        weights=None,
        input_shape=input_shape,
    )
    base.trainable = base_trainable
    x = base(x)
    x = tf.keras.layers.GlobalAveragePooling2D(name="global_average_pooling")(x)
    outputs = tf.keras.layers.Dense(
        num_classes, activation=classifier_activation, name="classification"
    )(x)
    return tf.keras.Model(inputs=inputs, outputs=outputs, name=architecture)
