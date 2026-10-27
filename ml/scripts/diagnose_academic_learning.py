"""Bounded learning check using verified development images only."""
import csv
import hashlib
import io
import json
from dataclasses import replace
from datetime import UTC, datetime

from audit_b3c_authorization import MANIFESTS, ROOT
from materialize_candidate_plan import CSV_PATH, inputs
from train_academic_experiment import SELECTION_SHA256

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import (
    inspect_candidate_batches,
    inspect_candidate_manifest,
    verify_candidate_content,
)
from solanumia_ml.preparation import _verified_inventory
from solanumia_ml.reduced_candidates import reduce_candidates
from solanumia_ml.splitting import prepare_grouped_records


def verified_development(*, two_only=False):
    config = first_experiment_config()
    payload = (ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv").read_bytes()
    if hashlib.sha256(payload).hexdigest() != SELECTION_SHA256:
        raise ValueError("Selection fingerprint mismatch")
    inventory = _verified_inventory(
        {source: path.read_bytes() for (source, _), path in zip(config.manifest_sha256, MANIFESTS)},
        dict(config.manifest_sha256), config)
    records, edges, excluded, relations, _ = inputs()
    labels = {(r.source_id, r.original_label): f"original:{r.source_id}:{r.original_label}" for r in inventory}
    grouped = prepare_grouped_records(inventory, labels)
    if {r.key: r for r in records} != {r.key: r for r in grouped}:
        raise ValueError("Inventory groups changed")
    with CSV_PATH.open(encoding="utf-8", newline="") as stream:
        original = tuple(csv.DictReader(stream))
    rows = tuple(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"), newline="")))
    if rows != reduce_candidates(original, grouped, edges, relations, excluded):
        raise ValueError("Reduced selection changed")
    development = [r for r in rows if r["proposed_partition"] == "desarrollo"]
    if len(development) != 485 or any(r["selection_seed"] != str(config.seed) for r in rows):
        raise ValueError("Unexpected development selection or seed")
    if two_only:
        classes = {(c.source_id, c.original_label): c.index for c in config.classes}
        development = [next(row for row in development
                            if classes[(row["source_id"], row["original_label"])] == index)
                       for index in (0, 1)]
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
    writer.writeheader()
    writer.writerows(development)
    roots = {config.classes[0].source_id: ROOT / "data/raw/plantvillage/PlantVillage",
             config.classes[10].source_id: ROOT / "data/raw/tomato_village/Variant-a(Multiclass Classification)"}
    manifest = inspect_candidate_manifest(stream.getvalue().encode(), roots)
    verify_candidate_content(manifest, inventory)
    if not two_only and {r.class_index for r in manifest.records} != set(range(18)):
        raise ValueError("Development must cover 18 classes")
    return manifest, inventory


def main():
    import numpy as np
    import tensorflow as tf

    from solanumia_ml.architectures import build_architecture

    manifest, inventory = verified_development(two_only=True)
    selected = tuple(next(r for r in manifest.records if r.class_index == index) for index in (0, 1))
    sample = replace(manifest, records=selected)
    pixels, labels, _ = next(inspect_candidate_batches(sample, "desarrollo", batch_size=2, inventory=inventory))
    tf.keras.utils.set_random_seed(first_experiment_config().seed)
    with tf.device("/CPU:0"):
        model = build_architecture("MobileNetV2", num_classes=18, base_trainable=True)
        for layer in model.get_layer("mobilenetv2_1.00_224").layers:
            if isinstance(layer, tf.keras.layers.BatchNormalization):
                layer.trainable = False
        base = model.get_layer("mobilenetv2_1.00_224")
        bn = [layer for layer in base.layers if isinstance(layer, tf.keras.layers.BatchNormalization)]
        stats_before = [(layer.moving_mean.numpy().copy(), layer.moving_variance.numpy().copy()) for layer in bn]
        base_before = [v.numpy().copy() for v in base.trainable_weights]
        optimizer = tf.keras.optimizers.Adam(learning_rate=0.001)
        before = [v.numpy().copy() for v in model.trainable_weights]
        history = []
        for step in range(12):
            with tf.GradientTape() as tape:
                scores = model(pixels, training=True)
                loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(labels, scores))
            gradients = tape.gradient(loss, model.trainable_weights)
            if not bool(tf.math.is_finite(loss).numpy()) or any(g is None for g in gradients):
                raise RuntimeError("Invalid loss or gradients")
            optimizer.apply_gradients(zip(gradients, model.trainable_weights))
            history.append({"step": step + 1, "loss": float(loss.numpy()),
                            "accuracy": float(np.mean(np.argmax(scores.numpy(), axis=1) == labels))})
        changed = sum(not np.array_equal(v.numpy(), old) for v, old in zip(model.trainable_weights, before))
        inference = model(pixels, training=False).numpy()
        training = model(pixels, training=True).numpy()
        stats_changed = sum(not np.array_equal(layer.moving_mean.numpy(), mean)
                            or not np.array_equal(layer.moving_variance.numpy(), variance)
                            for layer, (mean, variance) in zip(bn, stats_before))
        base_changed = sum(not np.array_equal(v.numpy(), old)
                           for v, old in zip(base.trainable_weights, base_before))
        logits_model = tf.keras.Model(model.input, model.get_layer("classification").input)
        features = logits_model(pixels, training=False)
        head = model.get_layer("classification")
        logits = (tf.linalg.matmul(features, head.kernel) + head.bias).numpy()
        result = {"classification": "EXPERIMENTAL_NO_VALIDADO", "selection_sha256": SELECTION_SHA256,
                  "sample_ids": [r.image_id for r in selected], "classes": labels.tolist(),
                  "configuration": "random MobileNetV2, base trainable, BN frozen, Adam 0.001, batch 2, 12 steps",
                  "changed_trainable_tensors": changed, "total_trainable_tensors": len(before),
                  "bn_layers": len(bn), "bn_statistics_changed": stats_changed,
                  "base_trainable_tensors_changed": base_changed,
                  "base_trainable_tensors": len(base_before),
                  "dropout_layers": sum(isinstance(layer, tf.keras.layers.Dropout) for layer in base.layers),
                  "training_predictions": np.argmax(training, axis=1).tolist(),
                  "max_training_inference_difference": float(np.max(np.abs(training - inference))),
                  "feature_max_abs": float(tf.reduce_max(tf.abs(features)).numpy()),
                  "feature_max_difference": float(tf.reduce_max(tf.abs(features[0] - features[1])).numpy()),
                  "classifier_kernel_max_abs": float(tf.reduce_max(tf.abs(head.kernel)).numpy()),
                  "inference_logits": logits.tolist(),
                  "steps": history, "inference_predictions": np.argmax(inference, axis=1).tolist(),
                  "inference_loss": float(tf.reduce_mean(
                      tf.keras.losses.sparse_categorical_crossentropy(labels, inference)).numpy())}
    output = ROOT / "model_artifacts" / ("diagnostico_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"))
    output.mkdir(exist_ok=False)
    (output / "diagnostic.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result), flush=True)
    print(f"Results: {output}", flush=True)


if __name__ == "__main__":
    main()
