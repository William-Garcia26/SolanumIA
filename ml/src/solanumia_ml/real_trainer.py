"""Preparatory CPU training machinery; real execution is deliberately disabled.

The private executor is a technical primitive, not an authorization boundary.
Only the public entry point is intended for real selections and it always blocks.
"""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from .exceptions import ExperimentalStepPending
from .experiment import ExperimentConfig, first_experiment_config
from .image_batches import _synthetic_batches
from .preliminary import compile_preliminary_model


@dataclass(frozen=True)
class TrainingOptions:
    epochs: int = 3
    batch_size: int = 4

    def validate(self) -> None:
        if type(self.epochs) is not int or not 1 <= self.epochs <= 3:
            raise ValueError("epochs must be an integer between 1 and 3")
        if type(self.batch_size) is not int or not 1 <= self.batch_size <= 16:
            raise ValueError("batch_size must be an integer between 1 and 16")


def train_real_selection(*_args: object, **_kwargs: object) -> None:
    """Block before inspecting any data; a future reviewed authorization is required.

    Neither flags nor a caller-constructed plan can authorize this operation.
    The current selector only emits non-executable proposals, not authorized
    selection manifests. B3C and independent-test protection remain binding.
    """
    raise ExperimentalStepPending("Real training is blocked: B3C and a reviewed selection authorization are required")


def _execute_batches(config: ExperimentConfig, options: TrainingOptions, references,
                     output_dir: Path) -> dict:
    """Internal executor for isolated synthetic tests, never an authorization check.

    Before real use a reviewed entry point must validate complete provenance,
    protected groups and a specific authorization, and bind them to this call.
    """
    options.validate()
    config.validate()
    if (config.classes != first_experiment_config().classes
            or config.resource_limits.device != "cpu"
            or config.resource_limits.pretrained_weights != "none"):
        raise ValueError("The original 18-class CPU contract is required")
    references = tuple(references)
    if not references or len(references) > config.resource_limits.max_images:
        raise ValueError("Invalid image count")
    if any(type(index) is not int or index not in range(18) for _, index in references):
        raise ValueError("Invalid class index")
    if {index for _, index in references} != set(range(18)):
        raise ValueError("All 18 original classes must be represented")
    output_dir = Path(output_dir)
    # An exclusive directory prevents overwriting earlier experiment artifacts.
    output_dir.mkdir(parents=False, exist_ok=False)
    import tensorflow as tf

    configured = replace(config, epochs=options.epochs, batch_size=options.batch_size)
    model = None
    try:
        with tf.device("/CPU:0"):
            model = compile_preliminary_model(configured)
            history = []
            for epoch in range(options.epochs):
                total_loss = total_correct = count = 0
                for pixels, labels in _synthetic_batches(references, options.batch_size):
                    with tf.GradientTape() as tape:
                        predictions = model(pixels, training=True)
                        loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(labels, predictions))
                    gradients = tape.gradient(loss, model.trainable_weights)
                    if (not bool(tf.math.is_finite(loss).numpy()) or not gradients
                            or any(g is None or not bool(tf.reduce_all(tf.math.is_finite(g)).numpy()) for g in gradients)):
                        raise RuntimeError("Non-finite loss or invalid gradients")
                    model.optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                    n = len(labels)
                    total_loss += float(loss.numpy()) * n
                    total_correct += int(tf.reduce_sum(tf.cast(tf.equal(
                        tf.argmax(predictions, axis=1, output_type=tf.int32), labels), tf.int32)).numpy())
                    count += n
                mean_loss = total_loss / count
                if not math.isfinite(mean_loss):
                    raise RuntimeError("Non-finite epoch loss")
                history.append({"epoch": epoch + 1, "loss": mean_loss,
                                "training_accuracy": total_correct / count, "samples": count})
            model.save(output_dir / "model.keras")
            metadata = {"classification": "synthetic_technical_test_only", "config": asdict(configured),
                        "tensorflow_version": tf.__version__, "metrics": history,
                        "evaluation": "training batches only; no independent evaluation"}
            (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
            return metadata
    finally:
        del model
        tf.keras.backend.clear_session()
