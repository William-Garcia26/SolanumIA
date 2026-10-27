"""Fourth controlled CPU experiment; access only the fixed development split."""

import argparse
import hashlib
import json
import os
import time
from collections import Counter
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import tensorflow as tf
from evaluate_academic_experiment import calculate_metrics
from train_internal_experiment import ROOT, SEED, prepare, split_development

from solanumia_ml.academic_trainer import (
    SELECTION_SHA256,
    WEIGHTS_SHA256,
    make_training_observer,
    verify_weights,
)
from solanumia_ml.activation_sampling import make_sampler
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import inspect_candidate_batches
from solanumia_ml.training_observer import HttpTrainingObserver

BATCH_SIZE = 8
EPOCHS = 16
CHECKPOINT_FORMAT = 1


def augmentations():
    return [
        tf.keras.layers.RandomFlip("horizontal", seed=SEED),
        tf.keras.layers.RandomRotation(10 / 360, seed=SEED + 1),
        tf.keras.layers.RandomZoom((-0.1, 0.1), seed=SEED + 2),
    ]


def callbacks():
    return [
        tf.keras.callbacks.EarlyStopping(
            monitor="val_loss", min_delta=0.01, patience=5
        ),
        tf.keras.callbacks.ReduceLROnPlateau(
            monitor="val_loss", factor=0.5, patience=3, min_delta=0.01, min_lr=1e-5
        ),
    ]


def _canonical_hash(value):
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_file(path, description):
    """Return an explicitly supplied file, without choosing a local fallback."""
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Required {description} is missing: {path}")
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


def _callback_state(cbs):
    """Persist the state Keras callbacks need to make the same next decision."""
    fields = ("best", "wait", "cooldown_counter", "stopped_epoch", "best_epoch")

    def plain(value):
        return value.item() if isinstance(value, np.generic) else value

    return [
        {name: plain(getattr(cb, name)) for name in fields if hasattr(cb, name)}
        for cb in cbs
    ]


def _restore_callback_state(cbs, saved):
    if len(cbs) != len(saved):
        raise ValueError("Checkpoint callback configuration differs")
    for callback, values in zip(cbs, saved):
        for name, value in values.items():
            setattr(callback, name, value)


class EpochCheckpoints:
    """Immutable, complete end-of-epoch snapshots for an interruptible run."""

    def __init__(self, output, identity):
        self.output = output
        self.directory = output / "checkpoints"
        self.identity = identity

    def save(self, model, epoch, history, best_loss, best_epoch, callbacks, rng_state):
        self.directory.mkdir(exist_ok=True)
        target = self.directory / f"epoch_{epoch:04d}"
        if target.exists():
            raise FileExistsError(f"Refusing to overwrite checkpoint {target}")
        temporary = self.directory / f".epoch_{epoch:04d}.{os.getpid()}.tmp"
        temporary.mkdir()
        model_path = temporary / "model.keras"
        try:
            model.save(model_path)
            # A Keras .keras archive includes the compiled optimizer state.
            state = {
                "format": CHECKPOINT_FORMAT,
                "completed_epoch": epoch,
                "history": history,
                "best_validation_loss": best_loss,
                "best_epoch": best_epoch,
                "callbacks": _callback_state(callbacks),
                "rng_state": rng_state,
                "identity": self.identity,
                "model_sha256": _sha256(model_path),
            }
            (temporary / "state.json").write_text(
                json.dumps(state, indent=2, ensure_ascii=False), encoding="utf-8"
            )
            self._validate(temporary)
            temporary.replace(target)
        except BaseException:
            # An incomplete temporary directory is intentionally never considered a checkpoint.
            if temporary.exists():
                for child in temporary.iterdir():
                    child.unlink()
                temporary.rmdir()
            raise
        return target

    def _validate(self, checkpoint):
        state = json.loads((checkpoint / "state.json").read_text(encoding="utf-8"))
        if (
            state.get("format") != CHECKPOINT_FORMAT
            or state.get("identity") != self.identity
        ):
            raise ValueError("Checkpoint identity or format is incompatible")
        model_path = checkpoint / "model.keras"
        if not model_path.is_file() or state.get("model_sha256") != _sha256(model_path):
            raise ValueError("Checkpoint model checksum mismatch")
        return state

    def restore(self, checkpoint, model_fingerprint):
        state = self._validate(checkpoint)
        model = tf.keras.models.load_model(checkpoint / "model.keras")
        if _canonical_hash(json.loads(model.to_json())) != model_fingerprint:
            raise ValueError("Checkpoint architecture differs")
        if len(state["history"]) != state["completed_epoch"]:
            raise ValueError("Checkpoint history is incomplete")
        return model, state


def verify_split(train, valid, baseline, classes):
    if baseline["selection_sha256"] != SELECTION_SHA256 or baseline["classes"] != [
        asdict(c) for c in classes
    ]:
        raise ValueError("Baseline selection or classes differ")
    if len(train) != 388 or len(valid) != 97:
        raise ValueError("Unexpected internal split counts")
    for key, rows in (("train", train), ("validation", valid)):
        ids = [r.image_id for r in rows]
        if len(ids) != len(set(ids)) or set(ids) != set(baseline["split"][key]):
            raise ValueError("Internal split differs from baseline")
    if {r.component_id for r in train} & {r.component_id for r in valid}:
        raise ValueError("Component crosses internal split")
    actual = {r.image_id: r.class_index for r in valid}
    if (
        len(baseline["predictions"]) != 97
        or {p["image_id"]: p["actual"] for p in baseline["predictions"]} != actual
    ):
        raise ValueError("Baseline labels differ")


def evaluate(model, batches, valid, classes):
    truth, guesses, details = [], [], []
    loss = 0.0
    for pixels, labels, rows in batches(valid):
        prediction = model(pixels, training=False)
        loss += float(
            tf.reduce_sum(
                tf.keras.losses.sparse_categorical_crossentropy(labels, prediction)
            )
        )
        chosen = np.argmax(prediction.numpy(), axis=1).tolist()
        truth.extend(labels.tolist())
        guesses.extend(chosen)
        details.extend(
            {"image_id": row.image_id, "actual": int(label), "predicted": guess}
            for row, label, guess in zip(rows, labels, chosen)
        )
    return loss / len(valid), calculate_metrics(truth, guesses, classes), details


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--baseline-metadata", type=Path, required=True)
    parser.add_argument("--pretrained-weights", type=Path, required=True)
    parser.add_argument("--observability-path", type=Path)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--telemetry-endpoint")
    parser.add_argument(
        "--resume",
        type=Path,
        help="Existing fourth-experiment directory; restores its latest complete checkpoint.",
    )
    args = parser.parse_args()
    config = first_experiment_config()
    baseline_path = require_file(args.baseline_metadata, "baseline metadata")
    baseline_bytes = baseline_path.read_bytes()
    baseline = json.loads(baseline_bytes)
    weights = verify_weights(require_file(args.pretrained_weights, "pretrained weights"))
    manifest, inventory = prepare()
    train, valid = split_development(manifest.records)
    verify_split(train, valid, baseline, config.classes)
    counts = Counter(row.class_index for row in train)
    class_weights = np.array(
        [len(train) / (18 * counts[i]) for i in range(18)], dtype="float32"
    )
    tf.keras.utils.set_random_seed(SEED)
    rng = np.random.default_rng(SEED)
    output = args.resume or ROOT / "model_artifacts" / (
        "academico_cuarto_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    )
    if args.resume:
        if not output.is_dir() or (output / "model.keras").exists():
            raise ValueError(
                "Resume directory must be an unfinished experiment without a final model"
            )
    else:
        output.mkdir(exist_ok=False)

    def batches(rows):
        return inspect_candidate_batches(
            replace(manifest, records=tuple(rows)),
            "desarrollo",
            batch_size=BATCH_SIZE,
            inventory=inventory,
        )

    started = time.monotonic()
    with tf.device("/CPU:0"):
        base = tf.keras.applications.MobileNetV2(
            include_top=False, weights=None, input_shape=(224, 224, 3)
        )
        base.load_weights(str(weights))
        base.trainable = False
        image = tf.keras.Input((224, 224, 3), name="image")
        x = image
        for layer in augmentations():
            x = layer(x)
        x = tf.keras.layers.Rescaling(1 / 127.5, offset=-1, name="preprocessing")(x)
        x = base(x, training=False)
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        x = tf.keras.layers.Dropout(0.2, seed=SEED)(x)
        model = tf.keras.Model(
            image,
            tf.keras.layers.Dense(18, activation="softmax", name="classification")(x),
        )
        optimizer = tf.keras.optimizers.Adam(learning_rate=0.0003)
        model.compile(optimizer=optimizer)
        identity = {
            "classification": "EXPERIMENTAL_NO_VALIDADO",
            "seed": SEED,
            "max_epochs": EPOCHS,
            "batch_size": BATCH_SIZE,
            "learning_rate": 0.0003,
            "weights_sha256": WEIGHTS_SHA256,
            "baseline_metadata_sha256": hashlib.sha256(baseline_bytes).hexdigest(),
            "selection_sha256": SELECTION_SHA256,
            "classes": [asdict(c) for c in config.classes],
            "split_sha256": _canonical_hash(
                {
                    "train": [r.image_id for r in train],
                    "validation": [r.image_id for r in valid],
                }
            ),
            "class_weights": class_weights.tolist(),
            "architecture_sha256": _canonical_hash(json.loads(model.to_json())),
            "callbacks": {
                "early_stopping": {
                    "monitor": "val_loss",
                    "patience": 5,
                    "min_delta": 0.01,
                },
                "reduce_lr": {
                    "monitor": "val_loss",
                    "patience": 3,
                    "factor": 0.5,
                    "min_delta": 0.01,
                    "min_lr": 1e-5,
                },
            },
        }
        checkpoint_store = EpochCheckpoints(output, identity)
        cbs = callbacks()
        for cb in cbs:
            cb.set_model(model)
            cb.set_params(
                {"epochs": EPOCHS, "steps": (len(train) + 7) // 8, "verbose": 0}
            )
            cb.on_train_begin()
        history, best_loss, best_epoch, start_epoch = [], float("inf"), 0, 0
        if args.resume:
            available = sorted(
                path
                for path in checkpoint_store.directory.glob("epoch_*")
                if path.is_dir()
            )
            if not available:
                raise ValueError("No complete checkpoint available to resume")
            model, state = checkpoint_store.restore(
                available[-1], identity["architecture_sha256"]
            )
            optimizer = model.optimizer
            for cb in cbs:
                cb.set_model(model)
            _restore_callback_state(cbs, state["callbacks"])
            rng.bit_generator.state = state["rng_state"]
            history, best_loss, best_epoch = (
                state["history"],
                state["best_validation_loss"],
                state["best_epoch"],
            )
            start_epoch = state["completed_epoch"]
            print(
                f"Resuming after completed epoch {start_epoch}: {available[-1]}",
                flush=True,
            )
        observer = build_observer(args, EPOCHS, (len(train) + 7) // 8)
        sampler = make_sampler(base, model.get_layer("preprocessing"), model.get_layer("classification"))
        with observer as live:
            for epoch in range(start_epoch, EPOCHS):
                shuffled = [train[i] for i in rng.permutation(len(train))]
                loss_sum = correct = count = 0
                for number, (pixels, labels, _) in enumerate(batches(shuffled), 1):
                    with tf.GradientTape() as tape:
                        prediction = model(pixels, training=True)
                        losses = tf.keras.losses.sparse_categorical_crossentropy(
                            labels, prediction
                        )
                        loss = tf.reduce_mean(losses * tf.gather(class_weights, labels))
                    gradients = tape.gradient(loss, model.trainable_weights)
                    if not bool(tf.math.is_finite(loss)) or any(
                        g is None or not bool(tf.reduce_all(tf.math.is_finite(g)))
                        for g in gradients
                    ):
                        raise RuntimeError("Invalid loss or gradients")
                    optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                    loss_sum += float(tf.reduce_sum(losses))
                    correct += int(
                        np.sum(np.argmax(prediction.numpy(), axis=1) == labels)
                    )
                    count += len(labels)
                    if number == 1:
                        activations, seconds = sampler(pixels)
                        live.activations(activations, epoch + 1, number, seconds)
                    live.batch(epoch + 1, number, loss_sum / count, correct / count)
                val_loss, metrics, _ = evaluate(model, batches, valid, config.classes)
                entry = {
                    "epoch": epoch + 1,
                    "training_loss": loss_sum / count,
                    "training_accuracy": correct / count,
                    "validation_loss": val_loss,
                    "validation_accuracy": metrics["accuracy"],
                    "validation_macro_f1": metrics["macro_f1"],
                    "learning_rate": float(optimizer.learning_rate.numpy()),
                }
                history.append(entry)
                if val_loss < best_loss:
                    best_loss, best_epoch = val_loss, epoch + 1
                live.epoch({"epoch": epoch + 1, "loss": entry["training_loss"],
                            "training_accuracy": entry["training_accuracy"],
                            "validation_loss": val_loss,
                            "validation_accuracy": metrics["accuracy"],
                            "validation_macro_f1": metrics["macro_f1"]})
                for cb in cbs:
                    cb.on_epoch_end(epoch, {"val_loss": val_loss})
                checkpoint_store.save(
                    model,
                    epoch + 1,
                    history,
                    best_loss,
                    best_epoch,
                    cbs,
                    rng.bit_generator.state,
                )
                print(json.dumps(entry), flush=True)
                if model.stop_training:
                    break
        for cb in cbs:
            cb.on_train_end()
        best_checkpoint = checkpoint_store.directory / f"epoch_{best_epoch:04d}"
        model, _ = checkpoint_store.restore(
            best_checkpoint, identity["architecture_sha256"]
        )
        final_loss, metrics, details = evaluate(model, batches, valid, config.classes)
        if abs(final_loss - best_loss) > 1e-5:
            raise ValueError("Restored validation loss does not match best checkpoint")
        model.save(output / "model.keras")
    metadata = {
        "classification": "EXPERIMENTAL_NO_VALIDADO",
        "selection_sha256": SELECTION_SHA256,
        "baseline_metadata_sha256": hashlib.sha256(baseline_bytes).hexdigest(),
        "seed": SEED,
        "epochs": len(history),
        "max_epochs": EPOCHS,
        "best_epoch": best_epoch,
        "best_validation_loss": best_loss,
        "batch_size": BATCH_SIZE,
        "learning_rate": 0.0003,
        "architecture": "MobileNetV2 ImageNet frozen, BN inference, GAP, dropout 0.2, Dense 18",
        "weights_sha256": WEIGHTS_SHA256,
        "augmentation": "train only: horizontal flip, rotation +/-10 degrees, zoom 0.9-1.1",
        "callbacks": {
            "early_stopping": {"monitor": "val_loss", "patience": 5, "min_delta": 0.01},
            "reduce_lr": {
                "monitor": "val_loss",
                "patience": 3,
                "factor": 0.5,
                "min_delta": 0.01,
                "min_lr": 1e-5,
            },
            "restoration": "minimum validation loss",
        },
        "checkpointing": {
            "format": CHECKPOINT_FORMAT,
            "directory": "checkpoints",
            "resume": "latest complete immutable epoch checkpoint; optimizer, callback and RNG state restored",
            "reproducibility": "Continuation is configuration-equivalent; bit-for-bit equivalence is not claimed.",
        },
        "loss": "class-weighted cross entropy for optimization; unweighted loss reported",
        "class_weights": class_weights.tolist(),
        "classes": [asdict(c) for c in config.classes],
        "split": {
            "train": [r.image_id for r in train],
            "validation": [r.image_id for r in valid],
        },
        "history": history,
        "validation": metrics,
        "predictions": details,
        "seconds": time.monotonic() - started,
        "tensorflow_version": tf.__version__,
        "limitations": "Internal validation; small classes and unknown plant/session independence; not validated.",
    }
    (output / "metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Results: {output}", flush=True)


if __name__ == "__main__":
    main()
