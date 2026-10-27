"""Explicit local academic training, separate from the blocked validated-model path."""
import hashlib
import json
import platform
import time
from collections import Counter
from dataclasses import asdict
from pathlib import Path

from .activation_sampling import make_sampler
from .experiment import first_experiment_config
from .image_batches import inspect_candidate_batches
from .real_trainer import _prepare_reduced_candidate_execution
from .training_observer import (
    HttpTrainingObserver,
    NullTrainingObserver,
    TrainingObserver,
)

SELECTION_SHA256 = "ad825316aaa7e57590e3e3f0157def3705d98a31184b636027f59439d8a670fd"
WEIGHTS_SHA256 = "f8aff69536bd77a692c594f559c798c19bf7f3f36668fc9fa00b21c6aab4797c"
WEIGHTS_NAME = "mobilenet_v2_weights_tf_dim_ordering_tf_kernels_1.0_224_no_top.h5"
WEIGHTS_SOURCE = "https://storage.googleapis.com/tensorflow/keras-applications/mobilenet_v2/" + WEIGHTS_NAME


def verify_weights(path):
    path = Path(path)
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != WEIGHTS_SHA256:
        raise ValueError("Missing or altered ImageNet weights")
    return path


def weights_metadata(weights_path):
    """Describe the verified local weights without retaining a user-specific path."""
    return {
        "pretrained_weights": "imagenet",
        "weights_file": Path(weights_path).name,
        "weights_sha256": WEIGHTS_SHA256,
        "weights_source": WEIGHTS_SOURCE,
    }


def prepare_academic_selection(payload, roots, manifests, original_rows, records, edges, relations, excluded):
    """Reconstruct the fixed proposal and verify its inventory and file bytes."""
    manifest, inventory = _prepare_reduced_candidate_execution(
        payload, SELECTION_SHA256, roots, manifests, original_rows, records, edges, relations, excluded)
    counts = Counter(row.partition for row in manifest.records)
    if counts != {"desarrollo": 485, "evaluacion_provisional": 74}:
        raise ValueError("Unexpected partition counts")
    for partition in counts:
        if {r.class_index for r in manifest.records if r.partition == partition} != set(range(18)):
            raise ValueError("Each partition must cover all 18 original labels")
    if any(row["selection_seed"] != str(first_experiment_config().seed) for row in original_rows):
        raise ValueError("Unexpected selection seed")
    return manifest, inventory


def development_batches(manifest, inventory, *, batch_size=4):
    """Only development bytes may reach the optimizer, verified on every read."""
    for pixels, labels, records in inspect_candidate_batches(
        manifest, "desarrollo", batch_size=batch_size, inventory=inventory
    ):
        if any(r.partition != "desarrollo" or "test" in r.relative_path.replace("\\", "/").lower().split("/")
               for r in records):
            raise ValueError("Protected image in training batch")
        yield pixels, labels


def make_training_observer(*, epochs, batches, observability_path=None, telemetry_endpoint=None):
    """Select local-file, explicit HTTP, or no telemetry without network fallback."""
    if observability_path is not None and telemetry_endpoint is not None:
        raise ValueError("Choose either a telemetry file or an HTTP endpoint")
    if observability_path is not None:
        return TrainingObserver(observability_path, epochs, batches)
    if telemetry_endpoint is not None:
        return HttpTrainingObserver(epochs, batches, endpoint=telemetry_endpoint)
    return NullTrainingObserver(epochs, batches)


def train_academic_experiment(*, payload, roots, manifests, original_rows, records, edges, relations,
                              excluded, weights_path, output_dir, epochs=5, batch_size=4, observability_path=None,
                              telemetry_endpoint=None, sample_activations=True):
    """Train the fixed real-data proposal locally; results remain experimental."""
    if type(epochs) is not int or not 1 <= epochs <= 5 or batch_size not in (2, 4):
        raise ValueError("Academic limits are 1-5 epochs and batch size 2 or 4")
    weights = verify_weights(weights_path)
    manifest, inventory = prepare_academic_selection(
        payload, roots, manifests, original_rows, records, edges, relations, excluded)
    config = first_experiment_config()
    output = Path(output_dir)
    output.mkdir(parents=False, exist_ok=False)
    import numpy as np
    import tensorflow as tf

    tf.keras.utils.set_random_seed(config.seed)
    with tf.device("/CPU:0"):
        base = tf.keras.applications.MobileNetV2(include_top=False, weights=None, input_shape=(224, 224, 3))
        base.load_weights(str(weights))
        base.trainable = False
        image = tf.keras.Input((224, 224, 3), name="image")
        x = tf.keras.layers.Rescaling(1.0 / 127.5, offset=-1, name="preprocessing")(image)
        x = base(x, training=False)
        x = tf.keras.layers.GlobalAveragePooling2D(name="global_average_pooling")(x)
        scores = tf.keras.layers.Dense(18, activation="softmax", name="classification")(x)
        model = tf.keras.Model(image, scores, name="academic_mobilenetv2")
        sampler = make_sampler(base, model.get_layer("preprocessing"), model.get_layer("classification")) if sample_activations else None
        optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
        history = []
        started = time.monotonic()
        observer = make_training_observer(
            epochs=epochs,
            batches=(485 + batch_size - 1) // batch_size,
            observability_path=observability_path,
            telemetry_endpoint=telemetry_endpoint,
        )
        with observer as live:
            for epoch in range(epochs):
                loss_sum = correct = count = 0
                for batch, (pixels, labels) in enumerate(development_batches(manifest, inventory, batch_size=batch_size), 1):
                    with tf.GradientTape() as tape:
                        predictions = model(pixels, training=True)
                        loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(labels, predictions))
                    gradients = tape.gradient(loss, model.trainable_weights)
                    if not bool(tf.math.is_finite(loss).numpy()) or any(
                        g is None or not bool(tf.reduce_all(tf.math.is_finite(g)).numpy()) for g in gradients
                    ):
                        raise RuntimeError("Non-finite loss or gradients")
                    optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                    count += len(labels)
                    loss_sum += float(loss.numpy()) * len(labels)
                    correct += int(np.sum(np.argmax(predictions.numpy(), axis=1) == labels))
                    if sampler and batch == 1:
                        activations, seconds = sampler(pixels)
                        live.activations(activations, epoch + 1, batch, seconds)
                    live.batch(epoch + 1, batch, loss_sum / count, correct / count)
                if count != 485:
                    raise RuntimeError("Unexpected training sample count")
                history.append({"epoch": epoch + 1, "loss": loss_sum / count,
                                "training_accuracy": correct / count, "samples": count})
                print(json.dumps(history[-1]), flush=True)
                live.epoch(history[-1])
        training_seconds = time.monotonic() - started
        distribution = [0] * 18
        for pixels, _ in development_batches(manifest, inventory, batch_size=batch_size):
            prediction = np.argmax(model(pixels, training=False).numpy(), axis=1)
            for index in prediction:
                distribution[int(index)] += 1
        model.save(output / "model.keras")
        metadata = {
            "classification": "EXPERIMENTAL_NO_VALIDADO", "mode": "EXPERIMENTO_ACADEMICO",
            "selection_sha256": manifest.sha256, "selection_version": manifest.selection_version,
            "partition_counts": {"desarrollo": 485, "evaluacion_provisional": 74},
            "classes": [asdict(c) for c in config.classes], "seed": config.seed,
            "architecture": "MobileNetV2", "device": "CPU", "epochs": epochs, "batch_size": batch_size,
            **weights_metadata(weights),
            "base_trainable": False, "batch_normalization_training": False,
            "preprocessing": "raw RGB / 127.5 - 1, applied once in model",
            "optimizer": {"name": "Adam", "learning_rate": 0.001, "beta_1": 0.9,
                          "beta_2": 0.999, "epsilon": 1e-7},
            "metrics": history, "development_inference_prediction_counts": distribution,
            "training_seconds": training_seconds, "tensorflow_version": tf.__version__,
            "keras_version": tf.keras.__version__, "python_version": platform.python_version(),
            "limitations": "Experimental only; no independent evaluation or acquisition independence established.",
        }
        (output / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    return metadata
