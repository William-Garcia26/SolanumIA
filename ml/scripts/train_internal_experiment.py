"""One fixed CPU experiment; only development image bytes are accessed."""
import argparse
import csv
import hashlib
import io
import json
import random
import time
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

from audit_b3c_authorization import MANIFESTS, ROOT
from evaluate_academic_experiment import calculate_metrics
from materialize_candidate_plan import CSV_PATH, inputs

from solanumia_ml.academic_trainer import (
    SELECTION_SHA256,
    WEIGHTS_SHA256,
    make_training_observer,
    verify_weights,
)
from solanumia_ml.activation_sampling import make_sampler
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import (
    inspect_candidate_batches,
    inspect_candidate_manifest,
    verify_candidate_content,
)
from solanumia_ml.preparation import _verified_inventory
from solanumia_ml.reduced_candidates import reduce_candidates
from solanumia_ml.splitting import prepare_grouped_records
from solanumia_ml.training_observer import HttpTrainingObserver

SEED = 20261026
EPOCHS = 8
BATCH_SIZE = 8


def split_development(records):
    """Stratify whole components with deterministic ordering and a fixed seed."""
    groups = defaultdict(list)
    for row in records:
        if row.partition != "desarrollo":
            raise ValueError("Only development records may be split")
        groups[row.component_id].append(row)
    by_class = defaultdict(list)
    for component, rows in groups.items():
        labels = {row.class_index for row in rows}
        if len(labels) != 1:
            raise ValueError("Multiclass component")
        by_class[labels.pop()].append(component)
    if set(by_class) != set(range(18)):
        raise ValueError("Missing class")
    rng = random.Random(SEED)
    validation = set()
    for index in range(18):
        components = sorted(by_class[index])
        if len(components) < 2:
            raise ValueError("Class cannot be split by component")
        rng.shuffle(components)
        validation.update(components[:max(1, round(len(components) * 0.2))])
    train = tuple(row for row in records if row.component_id not in validation)
    valid = tuple(row for row in records if row.component_id in validation)
    return train, valid


def prepare():
    config = first_experiment_config()
    payload = (ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv").read_bytes()
    if hashlib.sha256(payload).hexdigest() != SELECTION_SHA256:
        raise ValueError("Selection fingerprint mismatch")
    manifests = {source: path.read_bytes() for (source, _), path in zip(config.manifest_sha256, MANIFESTS)}
    inventory = _verified_inventory(manifests, dict(config.manifest_sha256), config)
    records, edges, excluded, relations, _ = inputs()
    labels = {(r.source_id, r.original_label): f"original:{r.source_id}:{r.original_label}" for r in inventory}
    grouped = prepare_grouped_records(inventory, labels)
    if {r.key: r for r in records} != {r.key: r for r in grouped}:
        raise ValueError("Inventory groups mismatch")
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        original = tuple(csv.DictReader(stream))
    rows = tuple(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"), newline="")))
    if rows != reduce_candidates(original, grouped, edges, relations, excluded):
        raise ValueError("Selection differs from reviewed proposal")
    dev = [row for row in rows if row["proposed_partition"] == "desarrollo"]
    if len(dev) != 485 or Counter(row["proposed_partition"] for row in rows) != {
        "desarrollo": 485, "evaluacion_provisional": 74
    }:
        raise ValueError("Unexpected selection counts")
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(dev)
    roots = {config.classes[0].source_id: ROOT / "data/raw/plantvillage/PlantVillage",
             config.classes[10].source_id: ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)"}
    manifest = inspect_candidate_manifest(stream.getvalue().encode(), roots)
    verify_candidate_content(manifest, inventory)
    return manifest, inventory


def main():
    import numpy as np
    import tensorflow as tf

    parser = argparse.ArgumentParser()
    parser.add_argument("--pretrained-weights", type=Path, required=True)
    parser.add_argument("--observability-path", type=Path)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--telemetry-endpoint")
    args = parser.parse_args()
    config = first_experiment_config()
    if not args.pretrained_weights.is_file():
        raise FileNotFoundError(f"Required pretrained weights are missing: {args.pretrained_weights}")
    weights = verify_weights(args.pretrained_weights)
    manifest, inventory = prepare()
    train, valid = split_development(manifest.records)
    counts = Counter(row.class_index for row in train)
    class_weights = np.array([len(train) / (18 * counts[i]) for i in range(18)], dtype="float32")
    print(f"Internal split: {len(train)} training, {len(valid)} validation", flush=True)
    tf.keras.utils.set_random_seed(SEED)
    rng = np.random.default_rng(SEED)
    output = ROOT / "model_artifacts" / ("academico_interno_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"))
    output.mkdir(exist_ok=False)

    def batches(rows):
        subset = replace(manifest, records=tuple(rows))
        return inspect_candidate_batches(subset, "desarrollo", batch_size=BATCH_SIZE, inventory=inventory)

    with tf.device("/CPU:0"):
        base = tf.keras.applications.MobileNetV2(include_top=False, weights=None, input_shape=(224, 224, 3))
        base.load_weights(str(weights))
        base.trainable = False
        image = tf.keras.Input((224, 224, 3), name="image")
        x = tf.keras.layers.RandomFlip("horizontal", seed=SEED, name="training_augmentation")(image)
        x = tf.keras.layers.Rescaling(1 / 127.5, offset=-1, name="preprocessing")(x)
        x = base(x, training=False)
        x = tf.keras.layers.GlobalAveragePooling2D()(x)
        x = tf.keras.layers.Dropout(0.2, seed=SEED)(x)
        scores = tf.keras.layers.Dense(18, activation="softmax", name="classification")(x)
        model = tf.keras.Model(image, scores)
        optimizer = tf.keras.optimizers.Adam(learning_rate=0.0003)
        sampler = make_sampler(base, model.get_layer("preprocessing"), model.get_layer("classification"))
        history = []
        started = time.monotonic()
        endpoint = args.telemetry_endpoint
        if args.live and endpoint is None:
            endpoint = HttpTrainingObserver.ENDPOINT
        with make_training_observer(
            epochs=EPOCHS,
            batches=(len(train) + BATCH_SIZE - 1) // BATCH_SIZE,
            observability_path=args.observability_path,
            telemetry_endpoint=endpoint,
        ) as live:
          for epoch in range(EPOCHS):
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
                optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                loss_sum += float(tf.reduce_sum(losses))
                correct += int(np.sum(np.argmax(prediction.numpy(), axis=1) == labels))
                count += len(labels)
                if number == 1:
                    activations, seconds = sampler(pixels)
                    live.activations(activations, epoch + 1, number, seconds)
                live.batch(epoch + 1, number, loss_sum / count, correct / count)
            truth, guesses, details = [], [], []
            validation_loss = 0.0
            for pixels, labels, rows in batches(valid):
                prediction = model(pixels, training=False)
                validation_loss += float(tf.reduce_sum(tf.keras.losses.sparse_categorical_crossentropy(labels, prediction)))
                chosen = np.argmax(prediction.numpy(), axis=1).tolist()
                truth.extend(labels.tolist())
                guesses.extend(chosen)
                details.extend({"image_id": row.image_id, "actual": int(label), "predicted": guess}
                               for row, label, guess in zip(rows, labels, chosen))
            metrics = calculate_metrics(truth, guesses, config.classes)
            entry = {"epoch": epoch + 1, "training_loss": loss_sum / count,
                     "training_accuracy": correct / count, "validation_loss": validation_loss / len(valid),
                     "validation_accuracy": metrics["accuracy"], "validation_macro_f1": metrics["macro_f1"]}
            history.append(entry)
            live.epoch({"epoch": epoch + 1, "loss": entry["training_loss"],
                        "training_accuracy": entry["training_accuracy"],
                        "validation_loss": entry["validation_loss"],
                        "validation_accuracy": entry["validation_accuracy"],
                        "validation_macro_f1": entry["validation_macro_f1"]})
            print(json.dumps(entry), flush=True)
        model.save(output / "model.keras")
    metadata = {"classification": "EXPERIMENTAL_NO_VALIDADO", "selection_sha256": SELECTION_SHA256,
                "seed": SEED, "epochs": EPOCHS, "batch_size": BATCH_SIZE, "learning_rate": 0.0003,
                "architecture": "MobileNetV2 ImageNet frozen, GAP, dropout 0.2, Dense 18",
                "weights_sha256": WEIGHTS_SHA256, "augmentation": "horizontal flip, training only",
                "loss": "class-weighted cross entropy for optimization; unweighted loss reported",
                "class_weights": class_weights.tolist(), "classes": [asdict(c) for c in config.classes],
                "split": {"train": [r.image_id for r in train], "validation": [r.image_id for r in valid]},
                "history": history, "validation": metrics, "predictions": details,
                "seconds": time.monotonic() - started, "tensorflow_version": tf.__version__,
                "limitations": "Internal validation; small classes and unknown plant/session independence; not validated."}
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Results: {output}", flush=True)


if __name__ == "__main__":
    main()
