"""Sixth experiment: guarded MobileNetV2 fine tuning from the fifth model."""

import argparse
import hashlib
import json
import time
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import tensorflow as tf
from train_fifth_experiment import BATCH_SIZE, ROOT, build_fifth_split
from train_fourth_experiment import (
    EpochCheckpoints,
    _canonical_hash,
    _restore_callback_state,
    evaluate,
)

from solanumia_ml.academic_trainer import make_training_observer
from solanumia_ml.activation_sampling import make_sampler
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import inspect_candidate_batches
from solanumia_ml.training_observer import HttpTrainingObserver

EPOCHS = 8
LEARNING_RATE = 1e-5
FINE_TUNE_LAYERS = ("block_16_expand", "block_16_depthwise", "block_16_project", "Conv_1")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_model_directory(path):
    path = Path(path)
    if not path.is_dir() or not (path / "model.keras").is_file() or not (path / "metadata.json").is_file():
        raise FileNotFoundError(f"Required fifth-model directory is missing or incomplete: {path}")
    return path


def build_observer(args, epochs, batches):
    endpoint = args.telemetry_endpoint
    if args.live and endpoint is None:
        endpoint = HttpTrainingObserver.ENDPOINT
    return make_training_observer(
        epochs=epochs,
        batches=batches,
        observability_path=args.observability_path,
        telemetry_endpoint=endpoint,
    )


def callbacks():
    return [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss", min_delta=0.001, patience=3
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=2, min_delta=0.001,
            min_lr=1e-7,
        ),
    ]


def find_base(model):
    candidates = [
        layer for layer in model.layers
        if isinstance(layer, tf.keras.Model)
        and any(child.name == "Conv1" for child in layer.layers)
        and any(child.name == "out_relu" for child in layer.layers)
    ]
    if len(candidates) != 1:
        raise RuntimeError("Could not identify exactly one MobileNetV2 base")
    return candidates[0]


def configure_trainability(model):
    base = find_base(model)
    # Setting the nested model trainable first is necessary before selecting children.
    base.trainable = True
    authorized = set(FINE_TUNE_LAYERS)
    found = set()
    for layer in base.layers:
        layer.trainable = False
        if isinstance(layer, tf.keras.layers.BatchNormalization):
            continue
        if layer.name in authorized:
            if not isinstance(layer, (tf.keras.layers.Conv2D, tf.keras.layers.DepthwiseConv2D)):
                raise RuntimeError(f"Authorized layer is not convolutional: {layer.name}")
            layer.trainable = True
            found.add(layer.name)
    if found != authorized:
        raise RuntimeError(f"Missing authorized convolutional layers: {authorized - found}")
    classifier = model.get_layer("classification")
    classifier.trainable = True
    trainable_base = [layer.name for layer in base.layers if layer.trainable]
    bn_trainable = [layer.name for layer in base.layers if isinstance(layer, tf.keras.layers.BatchNormalization) and layer.trainable]
    if trainable_base != list(FINE_TUNE_LAYERS) or bn_trainable:
        raise RuntimeError("Fine-tune authorization or BatchNormalization protection failed")
    if classifier.units != 18:
        raise RuntimeError("Classifier does not expose the protected 18 outputs")
    return base, trainable_base


def preflight_checkpoint(output, model, identity):
    store = EpochCheckpoints(output, identity)
    saved = store.save(model, 0, [], float("inf"), 0, [], {})
    restored, state = store.restore(saved, identity["architecture_sha256"])
    if state["completed_epoch"] or int(restored.optimizer.iterations.numpy()) != int(model.optimizer.iterations.numpy()):
        raise RuntimeError("Checkpoint restoration preflight failed")
    for child in saved.iterdir():
        child.unlink()
    saved.rmdir()
    store.directory.rmdir()


def load_verified_final_checkpoint(store, checkpoint):
    """Load the selected immutable archive after validating its recorded digest.

    Keras can normalize nested ``trainable`` flags while deserializing a model.
    That makes a JSON-config fingerprint unsuitable as a final-artifact gate for
    selective fine tuning, although the archive checksum and checkpoint identity
    remain exact.  The generic restore path is retained for resume validation.
    """
    store._validate(checkpoint)
    return tf.keras.models.load_model(checkpoint / "model.keras")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--fifth-model-dir", type=Path, required=True)
    parser.add_argument("--fourth-baseline-metadata", type=Path, required=True)
    parser.add_argument("--observability-path", type=Path)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--telemetry-endpoint")
    args = parser.parse_args()
    fifth_dir = require_model_directory(args.fifth_model_dir)
    fifth = json.loads((fifth_dir / "metadata.json").read_text(encoding="utf-8"))
    if fifth.get("classification") != "EXPERIMENTAL_NO_VALIDADO":
        raise ValueError("Unexpected fifth-model classification")
    config = first_experiment_config()
    manifest, inventory, train, valid, _expansion, _expansion_meta, _fourth = build_fifth_split(
        args.fourth_baseline_metadata
    )
    if len(train) != 1182 or len(valid) != 97:
        raise RuntimeError("Protected fifth split count differs")
    if [r.image_id for r in train] != fifth["split"]["train"] or [r.image_id for r in valid] != fifth["split"]["validation"]:
        raise RuntimeError("Fifth split identities differ")
    if fifth["classes"] != [asdict(c) for c in config.classes]:
        raise RuntimeError("Protected class mapping differs")
    counts = np.bincount([r.class_index for r in train], minlength=18)
    class_weights = (len(train) / (18 * counts)).astype("float32")
    output = args.resume or ROOT / "model_artifacts" / ("academico_sexto_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"))
    if args.resume:
        if not output.is_dir() or (output / "model.keras").exists():
            raise ValueError("Resume requires an unfinished sixth-experiment directory")
    else:
        output.mkdir(exist_ok=False)

    def batches(rows):
        return inspect_candidate_batches(replace(manifest, records=tuple(rows)), "desarrollo", batch_size=BATCH_SIZE, inventory=inventory)

    tf.keras.utils.set_random_seed(20261026)
    rng = np.random.default_rng(20261026)
    started = time.monotonic()
    with tf.device("/CPU:0"):
        model = tf.keras.models.load_model(fifth_dir / "model.keras")
        base, trainable_layers = configure_trainability(model)
        model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE))
        # The base is always invoked with training=False in the inherited fifth graph.
        sampler = make_sampler(base, model.get_layer("preprocessing"), model.get_layer("classification"))
        identity = {
            "classification": "EXPERIMENTAL_NO_VALIDADO", "experiment": "sexto-ajuste-fino-controlado",
            "fifth_model_sha256": digest(fifth_dir / "model.keras"), "fifth_metadata_sha256": digest(fifth_dir / "metadata.json"),
            "max_epochs": EPOCHS, "batch_size": BATCH_SIZE, "learning_rate": LEARNING_RATE,
            "classes": [asdict(c) for c in config.classes],
            "split_sha256": _canonical_hash({"train": [r.image_id for r in train], "validation": [r.image_id for r in valid]}),
            "class_weights": class_weights.tolist(), "fine_tune_layers": trainable_layers,
            "architecture_sha256": _canonical_hash(json.loads(model.to_json())),
        }
        store = EpochCheckpoints(output, identity)
        cbs = callbacks()
        for callback in cbs:
            callback.set_model(model)
            callback.set_params({"epochs": EPOCHS, "steps": (len(train) + BATCH_SIZE - 1) // BATCH_SIZE, "verbose": 0})
            callback.on_train_begin()
        history, best_loss, best_epoch, start_epoch = [], float("inf"), 0, 0
        if args.resume:
            checkpoints = sorted(p for p in store.directory.glob("epoch_*") if p.is_dir())
            if not checkpoints:
                raise ValueError("No complete checkpoint available")
            model, state = store.restore(checkpoints[-1], identity["architecture_sha256"])
            for callback in cbs:
                callback.set_model(model)
            _restore_callback_state(cbs, state["callbacks"])
            rng.bit_generator.state = state["rng_state"]
            history, best_loss, best_epoch, start_epoch = state["history"], state["best_validation_loss"], state["best_epoch"], state["completed_epoch"]
        else:
            preflight_checkpoint(output, model, identity)
        train_pixels, _, _ = next(batches(train[:BATCH_SIZE]))
        valid_pixels, _, _ = next(batches(valid[:BATCH_SIZE]))
        if train_pixels.shape != (BATCH_SIZE, 224, 224, 3) or valid_pixels.shape != (BATCH_SIZE, 224, 224, 3) or not np.isfinite(train_pixels).all() or not np.isfinite(valid_pixels).all():
            raise RuntimeError("Data-flow smoke test failed")
        with build_observer(args, EPOCHS, (len(train) + BATCH_SIZE - 1) // BATCH_SIZE) as live:
            for epoch in range(start_epoch, EPOCHS):
                shuffled = [train[i] for i in rng.permutation(len(train))]
                loss_sum = correct = count = 0
                for number, (pixels, labels, _) in enumerate(batches(shuffled), 1):
                    with tf.GradientTape() as tape:
                        prediction = model(pixels, training=True)
                        losses = tf.keras.losses.sparse_categorical_crossentropy(labels, prediction)
                        loss = tf.reduce_mean(losses * tf.gather(class_weights, labels))
                    gradients = tape.gradient(loss, model.trainable_weights)
                    if not bool(tf.math.is_finite(loss)) or any(g is None or not bool(tf.reduce_all(tf.math.is_finite(g))) for g in gradients):
                        raise RuntimeError("Invalid loss or gradients")
                    model.optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                    loss_sum += float(tf.reduce_sum(losses)); correct += int(np.sum(np.argmax(prediction.numpy(), axis=1) == labels)); count += len(labels)
                    if number == 1:
                        values, seconds = sampler(pixels); live.activations(values, epoch + 1, number, seconds)
                    live.batch(epoch + 1, number, loss_sum / count, correct / count)
                val_loss, metrics, _ = evaluate(model, batches, valid, config.classes)
                entry = {"epoch": epoch + 1, "training_loss": loss_sum / count, "training_accuracy": correct / count, "validation_loss": val_loss, "validation_accuracy": metrics["accuracy"], "validation_macro_f1": metrics["macro_f1"], "learning_rate": float(model.optimizer.learning_rate.numpy())}
                history.append(entry); live.epoch({"epoch": epoch + 1, "loss": entry["training_loss"], "training_accuracy": entry["training_accuracy"], "validation_loss": val_loss, "validation_accuracy": metrics["accuracy"], "validation_macro_f1": metrics["validation_macro_f1"] if "validation_macro_f1" in metrics else metrics["macro_f1"]})
                if val_loss < best_loss: best_loss, best_epoch = val_loss, epoch + 1
                for callback in cbs: callback.on_epoch_end(epoch, {"val_loss": val_loss})
                store.save(model, epoch + 1, history, best_loss, best_epoch, cbs, rng.bit_generator.state)
                print(json.dumps(entry), flush=True)
                if model.stop_training: break
        for callback in cbs: callback.on_train_end()
        model = load_verified_final_checkpoint(
            store, store.directory / f"epoch_{best_epoch:04d}"
        )
        final_loss, metrics, details = evaluate(model, batches, valid, config.classes)
        if abs(final_loss - best_loss) > 1e-5: raise RuntimeError("Best checkpoint validation mismatch")
        model.save(output / "model.keras")
    comparison = {name: metrics[name] - fifth["validation"][name] for name in ("accuracy", "macro_f1", "balanced_accuracy")}
    comparison["validation_loss"] = final_loss - fifth["best_validation_loss"]
    metadata = {
        "classification": "EXPERIMENTAL_NO_VALIDADO",
        "experiment": "sexto-ajuste-fino-controlado",
        "source_model_sha256": digest(fifth_dir / "model.keras"),
        "source_metadata_sha256": digest(fifth_dir / "metadata.json"),
        "epochs": len(history),
        "max_epochs": EPOCHS,
        "best_epoch": best_epoch,
        "best_validation_loss": best_loss,
        "batch_size": BATCH_SIZE,
        "learning_rate": LEARNING_RATE,
        "fine_tune_layers": trainable_layers,
        "batch_normalization": "all frozen; base invoked with training=False",
        "class_weights": class_weights.tolist(),
        "augmentation": "inherited fifth model; train only: horizontal flip, rotation +/-10 degrees, zoom 0.9-1.1",
        "classes": [asdict(c) for c in config.classes],
        "split": {
            "train": [r.image_id for r in train],
            "validation": [r.image_id for r in valid],
        },
        "history": history,
        "validation": metrics,
        "predictions": details,
        "comparison_with_fifth": comparison,
        "checkpoints": "checkpoints/epoch_####: .keras full model optimizer, callback/RNG state, identity and SHA-256",
        "seconds": time.monotonic() - started,
        "tensorflow_version": tf.__version__,
    }
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Results: {output}", flush=True)


if __name__ == "__main__":
    main()
