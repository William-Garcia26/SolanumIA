"""Bounded, temporary-fixture-only multi-epoch technical executor."""

from __future__ import annotations

import gc
import math
import tempfile
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from .architectures import preprocessing_function_for
from .experiment import first_experiment_config
from .image_batches import _synthetic_batches
from .preliminary import compile_preliminary_model
from .synthetic_smoke import _synthetic_training_step


@dataclass(frozen=True)
class SyntheticTrainingResult:
    losses: tuple[float, ...]
    weight_change: float
    reload_max_difference: float
    configuration: dict[str, object]
    seed: int
    model_version: str
    classification: str = "synthetic_technical_test_only"


def run_synthetic_training(*, epochs: int = 2, batch_size: int = 2) -> SyntheticTrainingResult:
    """Train on two internally generated images; never accept data or output paths.

    The temporary artifact and all fixtures are deleted before returning. This is
    a technical test, not a validated diagnostic model or real-data authorization.
    """
    if type(epochs) is not int or not 1 <= epochs <= 3:
        raise ValueError("epochs must be an integer between 1 and 3")
    if type(batch_size) is not int or not 1 <= batch_size <= 2:
        raise ValueError("batch_size must be an integer between 1 and 2")

    import tensorflow as tf
    from PIL import Image

    config = replace(first_experiment_config(), epochs=epochs, batch_size=batch_size)
    model = restored = None
    try:
        with tempfile.TemporaryDirectory(prefix="solanumia-executor-") as directory:
            root = Path(directory)
            references = []
            for index in range(2):
                path = root / f"fixture-{index}.png"
                Image.new("RGB", (16, 16), (40 + index * 80, 100, 180)).save(path)
                references.append((path, index))
            references = tuple(references)
            with tf.device("/CPU:0"):
                model = compile_preliminary_model(config)
                losses = []
                max_change = 0.0
                for _ in range(epochs):
                    total = 0.0
                    count = 0
                    for pixels, labels in _synthetic_batches(references, batch_size):
                        loss, _, change, _ = _synthetic_training_step(model, pixels, labels)
                        total += float(loss.numpy()) * len(labels)
                        count += len(labels)
                        max_change = max(max_change, change)
                        if any(not bool(tf.reduce_all(tf.math.is_finite(w)).numpy())
                               for w in model.weights):
                            raise RuntimeError("Non-finite model parameters")
                    epoch_loss = total / count
                    if not math.isfinite(epoch_loss):
                        raise RuntimeError("Non-finite epoch loss")
                    losses.append(epoch_loss)
                pixels, _ = next(_synthetic_batches(references, batch_size))
                expected = model(pixels, training=False).numpy()
                artifact = root / "model.keras"
                model.save(artifact)
                del model
                model = None
                tf.keras.backend.clear_session()
                gc.collect()
                restored = tf.keras.models.load_model(
                    artifact, custom_objects={
                        "preprocess_input": preprocessing_function_for("MobileNetV2")
                    }
                )
                if any(not bool(tf.reduce_all(tf.math.is_finite(w)).numpy())
                       for w in restored.weights):
                    raise RuntimeError("Non-finite restored parameters")
                actual = restored(pixels, training=False).numpy()
                difference = float(tf.reduce_max(tf.abs(expected - actual)).numpy())
                if not math.isfinite(difference) or difference > 1e-6:
                    raise RuntimeError("Reloaded model output differs")
            return SyntheticTrainingResult(
                tuple(losses), max_change, difference, asdict(config), config.seed,
                f"{config.architecture} / contract {config.version} / TensorFlow {tf.__version__}",
            )
    finally:
        del model, restored
        tf.keras.backend.clear_session()
        gc.collect()
