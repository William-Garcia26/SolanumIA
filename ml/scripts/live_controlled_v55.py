"""One-epoch, four-batch academic observability check; no model is saved."""
import argparse
import csv
import hashlib
import io
import json
import os
import sys
import time
from dataclasses import replace
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ml/src"))
from solanumia_ml.academic_trainer import SELECTION_SHA256, WEIGHTS_NAME, verify_weights
from solanumia_ml.activation_sampling import make_sampler
from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import (
    inspect_candidate_batches,
    inspect_candidate_manifest,
)
from solanumia_ml.preparation import _verified_inventory
from solanumia_ml.training_observer import HttpTrainingObserver


def select_development():
    config = first_experiment_config()
    payload = (ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv").read_bytes()
    metadata = json.loads((ROOT / "model_artifacts/academico_interno_20261026T064525240420Z/metadata.json").read_text(encoding="utf-8"))
    if hashlib.sha256(payload).hexdigest() != SELECTION_SHA256 or metadata["selection_sha256"] != SELECTION_SHA256:
        raise ValueError("Selection mismatch")
    rows = list(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"))))
    train, valid = set(metadata["split"]["train"]), set(metadata["split"]["validation"])
    selected = []
    for index in (0, 1):
        cls = config.classes[index]
        choices = [r for r in rows if r["proposed_partition"] == "desarrollo" and r["image_id"] in train
                   and r["image_id"] not in valid and r["source_id"] == cls.source_id
                   and r["original_label"] == cls.original_label]
        if len(choices) < 2:
            raise ValueError("Insufficient development images")
        selected.extend(choices[:2])
    selected = [selected[0], selected[2], selected[1], selected[3]]
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(selected)
    roots = {config.classes[0].source_id: ROOT / "data/raw/plantvillage/PlantVillage",
             config.classes[10].source_id: ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)"}
    manifest = inspect_candidate_manifest(stream.getvalue().encode("utf-8"), roots)
    paths = (ROOT / "data/manifests/plantvillage_tomato_inspection.json",
             ROOT / "data/manifests/tomato_village_inspection.json")
    manifests = {source: path.read_bytes() for (source, _), path in zip(config.manifest_sha256, paths)}
    inventory = _verified_inventory(manifests, dict(config.manifest_sha256), config)
    return manifest, inventory


class AuditedObserver(HttpTrainingObserver):
    def __init__(self, archive):
        super().__init__(1, 4, interval=0)
        self.journal = archive / "events.jsonl"
        self.archive = archive / "entrenamiento.json"
        self.data["batch_history"] = []

    def batch(self, epoch, batch, loss, accuracy):
        self.data["batch_history"].append({"batch": batch, "loss": loss, "accuracy": accuracy})
        super().batch(epoch, batch, loss, accuracy)

    def write(self):
        if not super().write():
            raise RuntimeError("The active V5.5 observer channel could not persist its event")
        with self.journal.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(self.data, allow_nan=False) + "\n")
        self.archive.write_text(json.dumps(self.data, allow_nan=False), encoding="utf-8")


def digest_weights(weights):
    digest = hashlib.sha256()
    for weight in weights:
        digest.update(weight.numpy().tobytes())
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true", required=True)
    parser.add_argument("--live-activations", action="store_true", required=True)
    parser.parse_args()
    os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "1")
    os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    started = time.monotonic()
    print("Phase: TensorFlow import", flush=True)
    import numpy as np
    import tensorflow as tf

    print("Phase: verify selection and local weights", flush=True)
    weights_path = verify_weights(Path.home() / ".keras/models" / WEIGHTS_NAME)
    manifest, inventory = select_development()
    batches = inspect_candidate_batches(replace(manifest, records=tuple(manifest.records)), "desarrollo",
                                         batch_size=1, inventory=inventory)
    print("Phase: construct model", flush=True)
    tf.keras.utils.set_random_seed(20261026)
    with tf.device("/CPU:0"):
        base = tf.keras.applications.MobileNetV2(include_top=False, weights=None, input_shape=(224, 224, 3))
        base.load_weights(str(weights_path))
        base.trainable = False
        image = tf.keras.Input((224, 224, 3), name="image")
        preprocessing = tf.keras.layers.Rescaling(1 / 127.5, offset=-1, name="preprocessing")
        features = base(preprocessing(image), training=False)
        pooled = tf.keras.layers.GlobalAveragePooling2D(name="global_average_pooling")(features)
        classifier = tf.keras.layers.Dense(18, activation="softmax", name="classification")
        model = tf.keras.Model(image, classifier(pooled))
        sampler = make_sampler(base, preprocessing, classifier)
        optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
        base_before = digest_weights(base.weights)
        head_before = digest_weights(classifier.weights)
        output = ROOT / "reports/generated" / ("v55-" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"))
        output.mkdir(parents=True, exist_ok=False)
        loss_sum = correct = count = 0
        print(f"Phase: learning; telemetry endpoint {HttpTrainingObserver.ENDPOINT}", flush=True)
        with AuditedObserver(output) as live:
            for batch, (pixels, labels, _) in enumerate(batches, 1):
                with tf.GradientTape() as tape:
                    predictions = model(pixels, training=True)
                    loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(labels, predictions))
                gradients = tape.gradient(loss, model.trainable_weights)
                if not bool(tf.math.is_finite(loss)) or any(g is None or not bool(tf.reduce_all(tf.math.is_finite(g))) for g in gradients):
                    raise RuntimeError("Invalid gradient")
                optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                count += len(labels)
                loss_sum += float(loss.numpy()) * len(labels)
                correct += int(np.sum(np.argmax(predictions.numpy(), axis=1) == labels))
                before_sample = digest_weights(model.weights)
                activations, seconds = sampler(pixels)
                if digest_weights(model.weights) != before_sample:
                    raise RuntimeError("Sampler modified weights")
                live.activations(activations, 1, batch, seconds)
                live.batch(1, batch, loss_sum / count, correct / count)
                print(f"Batch {batch}: loss={loss_sum / count:.6f}, accuracy={correct / count:.6f}", flush=True)
                time.sleep(12)
            if count != 4 or batch != 4:
                raise ValueError("Unexpected sample count")
            live.epoch({"epoch": 1, "loss": loss_sum / count, "training_accuracy": correct / count})
        if digest_weights(base.weights) != base_before or digest_weights(classifier.weights) == head_before:
            raise RuntimeError("Unexpected weight changes")
        result = {"tensorflow_version": tf.__version__, "images": count, "batches": batch,
                  "seconds": time.monotonic() - started, "base_unchanged": True, "classifier_updated": True,
                  "sampler_unchanged": True, "event": str(output / "entrenamiento.json"),
                  "live_event": HttpTrainingObserver.ENDPOINT}
        (output / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
