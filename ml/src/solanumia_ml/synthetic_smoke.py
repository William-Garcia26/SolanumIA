"""Isolated, synthetic-only CPU training smoke test; no real data inputs."""

from __future__ import annotations

import gc
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .architectures import preprocessing_function_for
from .experiment import first_experiment_config
from .preliminary import compile_preliminary_model


@dataclass(frozen=True)
class SyntheticSmokeResult:
    loss: float
    gradient_norm: float
    weight_change: float
    output_shape: tuple[int, ...]
    reload_max_difference: float
    classification: str = "synthetic_technical_test_only"


def synthetic_batch():
    """Generate the same single artificial image and label on every call."""
    import tensorflow as tf

    config = first_experiment_config()
    pixels = tf.random.stateless_uniform(
        (1, *config.image_size, 3), seed=(config.seed, 1), maxval=255, dtype=tf.float32
    )
    return pixels, tf.constant([0], dtype=tf.int32)


def _synthetic_training_step(model, pixels, labels):
    """Check and apply one training step to an isolated synthetic batch."""
    import tensorflow as tf

    before = [tf.identity(weight) for weight in model.trainable_weights]
    with tf.GradientTape() as tape:
        output = model(pixels, training=True)
        loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(labels, output))
    gradients = tape.gradient(loss, model.trainable_weights)
    if (not bool(tf.math.is_finite(loss).numpy()) or not gradients
            or any(gradient is None for gradient in gradients)
            or any(not bool(tf.reduce_all(tf.math.is_finite(g)).numpy()) for g in gradients)):
        raise RuntimeError('Non-finite loss or invalid gradients')
    gradient_norm = float(tf.linalg.global_norm(gradients).numpy())
    if gradient_norm <= 0:
        raise RuntimeError('No nonzero gradient')
    model.optimizer.apply_gradients(zip(gradients, model.trainable_weights))
    change = max(float(tf.reduce_max(tf.abs(a - b)).numpy())
                 for a, b in zip(before, model.trainable_weights))
    if change <= 0 or tuple(output.shape) != (len(labels), len(first_experiment_config().classes)):
        raise RuntimeError('Weights did not change or output shape is incorrect')
    return loss, gradient_norm, change, output


def run_synthetic_smoke_test() -> SyntheticSmokeResult:
    """Train one batch, verify gradients and round-trip a temporary model.

    No arguments are accepted, so callers cannot supply images, paths or datasets.
    Results have no diagnostic or scientific performance meaning.
    """
    import tensorflow as tf

    model = restored = None
    try:
        with tf.device('/CPU:0'):
            model = compile_preliminary_model(first_experiment_config())
            pixels, labels = synthetic_batch()
            loss, gradient_norm, change, output = _synthetic_training_step(model, pixels, labels)
            expected = model(pixels, training=False).numpy()
            with tempfile.TemporaryDirectory(prefix='solanumia-synthetic-') as directory:
                path = Path(directory) / 'model.keras'
                model.save(path)
                del model
                model = None
                tf.keras.backend.clear_session()
                gc.collect()
                # This file was created locally above, never supplied by the caller.
                restored = tf.keras.models.load_model(
                    path, custom_objects={'preprocess_input': preprocessing_function_for('MobileNetV2')}
                )
                actual = restored(pixels, training=False).numpy()
                difference = float(tf.reduce_max(tf.abs(expected - actual)).numpy())
                if difference > 1e-6:
                    raise RuntimeError('Reloaded model output differs')
            return SyntheticSmokeResult(float(loss.numpy()), gradient_norm, change,
                                        tuple(output.shape), difference)
    finally:
        del model, restored
        tf.keras.backend.clear_session()
        gc.collect()
