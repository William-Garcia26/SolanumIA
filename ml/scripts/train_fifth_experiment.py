"""Fifth controlled CPU experiment: frozen validation plus reviewed expansion."""

import argparse
import csv
import hashlib
import io
import json
import time
from collections import Counter, defaultdict
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import tensorflow as tf
from prepare_fifth_candidate_expansion import (
    MANIFESTS,
    NEAR_DUPLICATE_FILES,
    OUT_ACCEPTED,
    OUT_EXCLUDED,
    OUT_METADATA,
    PRIOR_SELECTION,
    RELATIONS,
    classify,
    evidence_sets,
    load_inventory,
)
from train_fourth_experiment import (
    EpochCheckpoints,
    _canonical_hash,
    _restore_callback_state,
    augmentations,
    callbacks,
    evaluate,
    verify_split,
)
from train_internal_experiment import ROOT, SEED, prepare, split_development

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
from solanumia_ml.training_observer import HttpTrainingObserver

BATCH_SIZE = 8
EPOCHS = 8
EXPANSION_LIMIT = 50
FIELDS = (
    "image_id",
    "source_id",
    "original_label",
    "relative_path",
    "component_id",
    "proposed_partition",
    "authorization_status",
    "selection_version",
)


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require_file(path, description):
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


def _csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def select_expansion_rows(accepted):
    """Select the deterministic fifty-row cap for each source-label group."""
    grouped = defaultdict(list)
    for row in accepted:
        grouped[row["source_id"], row["original_label"]].append(row)
    selected = [
        row for key in sorted(grouped) for row in grouped[key][:EXPANSION_LIMIT]
    ]
    if len(selected) != 794:
        raise ValueError("Unexpected deterministic expansion size")
    return selected


def _expansion_rows():
    """Re-derive the proposal and take its first sorted 50 rows per source-label."""
    metadata = json.loads(OUT_METADATA.read_text(encoding="utf-8"))
    inputs = (*MANIFESTS, *NEAR_DUPLICATE_FILES, PRIOR_SELECTION, RELATIONS)
    actual_inputs = {str(path.relative_to(ROOT)): _sha256(path) for path in inputs}
    if actual_inputs != metadata["input_sha256"]:
        raise ValueError("Expansion input fingerprint differs")
    if (
        _sha256(OUT_ACCEPTED) != metadata["accepted_csv_sha256"]
        or _sha256(OUT_EXCLUDED) != metadata["excluded_csv_sha256"]
    ):
        raise ValueError("Expansion CSV fingerprint differs")
    inventory = load_inventory()
    accepted, excluded = classify(inventory, evidence_sets(inventory))
    with OUT_ACCEPTED.open(encoding="utf-8", newline="") as stream:
        stored_accepted = list(csv.DictReader(stream))
    with OUT_EXCLUDED.open(encoding="utf-8", newline="") as stream:
        stored_excluded = list(csv.DictReader(stream))
    if accepted != stored_accepted or excluded != stored_excluded:
        raise ValueError(
            "Expansion provenance, labels, components, or exclusions differ"
        )
    return select_expansion_rows(accepted), metadata


def build_fifth_split(baseline_path):
    """Return a fully content-verifiable manifest without the 74-image reservation."""
    baseline_path = require_file(baseline_path, "fourth-experiment baseline metadata")
    config = first_experiment_config()
    original, inventory = prepare()
    train, valid = split_development(original.records)
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    verify_split(train, valid, baseline, config.classes)
    expansion, expansion_metadata = _expansion_rows()
    protected = ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv"
    with protected.open(encoding="utf-8", newline="") as stream:
        protected_rows = list(csv.DictReader(stream))
    protected_ids = {row["image_id"] for row in protected_rows}
    selected_ids = {row["image_id"] for row in expansion}
    if (
        len(protected_rows) != 559
        or len(selected_ids) != len(expansion)
        or protected_ids & selected_ids
    ):
        raise ValueError(
            "Expansion intersects protected development or provisional evaluation"
        )
    original_rows = [
        {
            "image_id": row.image_id,
            "source_id": row.source_id,
            "original_label": row.original_label,
            "relative_path": row.relative_path,
            "component_id": row.component_id,
            "proposed_partition": "desarrollo",
            "authorization_status": row.authorization_status,
            "selection_version": expansion_metadata["selection_version"],
        }
        for row in (*train, *valid)
    ]
    extra_rows = [
        {
            "image_id": row["image_id"],
            "source_id": row["source_id"],
            "original_label": row["original_label"],
            "relative_path": row["relative_path"],
            "component_id": row["component_id"],
            "proposed_partition": "desarrollo",
            "authorization_status": "NO_AUTORIZADO",
            "selection_version": row["selection_version"],
        }
        for row in expansion
    ]
    roots = {
        config.classes[0].source_id: ROOT / "data/raw/plantvillage/PlantVillage",
        config.classes[10].source_id: ROOT
        / "data/raw/tomato_village/Variant-a(Multiclass Classification)",
    }
    manifest = inspect_candidate_manifest(
        _csv_bytes([*original_rows, *extra_rows]), roots
    )
    all_train = (
        *train,
        *(row for row in manifest.records if row.image_id in selected_ids),
    )
    # Retain exactly the original objects/identity and never expose the 74 reservation.
    if (
        len(all_train) != 1182
        or len(valid) != 97
        or {r.image_id for r in valid} != set(baseline["split"]["validation"])
    ):
        raise ValueError(
            "Frozen internal validation or expanded training count differs"
        )
    if {r.component_id for r in all_train} & {r.component_id for r in valid}:
        raise ValueError("Component crosses fifth-experiment split")
    verify_candidate_content(manifest, inventory)
    return (
        manifest,
        inventory,
        all_train,
        valid,
        expansion,
        expansion_metadata,
        baseline,
    )


def _preflight_checkpoint(output, model, identity):
    """Exercise the same full-model/optimizer restoration path before the real loop."""
    store = EpochCheckpoints(output, identity)
    saved = store.save(model, 0, [], float("inf"), 0, [], {})
    restored, state = store.restore(saved, identity["architecture_sha256"])
    if state["completed_epoch"] != 0 or int(
        restored.optimizer.iterations.numpy()
    ) != int(model.optimizer.iterations.numpy()):
        raise RuntimeError("Real trainer checkpoint restoration failed")
    for child in saved.iterdir():
        child.unlink()
    saved.rmdir()
    store.directory.rmdir()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--resume", type=Path, help="Unfinished fifth-experiment directory."
    )
    parser.add_argument("--baseline-metadata", type=Path, required=True)
    parser.add_argument("--pretrained-weights", type=Path, required=True)
    parser.add_argument("--observability-path", type=Path)
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--telemetry-endpoint")
    args = parser.parse_args()
    config = first_experiment_config()
    manifest, inventory, train, valid, expansion, expansion_meta, baseline = (
        build_fifth_split(args.baseline_metadata)
    )
    counts = Counter(row.class_index for row in train)
    class_weights = np.array(
        [len(train) / (18 * counts[i]) for i in range(18)], dtype="float32"
    )
    weights = verify_weights(require_file(args.pretrained_weights, "pretrained weights"))
    tf.keras.utils.set_random_seed(SEED)
    rng = np.random.default_rng(SEED)
    output = args.resume or ROOT / "model_artifacts" / (
        "academico_quinto_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    )
    if args.resume:
        if not output.is_dir() or (output / "model.keras").exists():
            raise ValueError("Resume directory must be an unfinished fifth experiment")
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
        sampler = make_sampler(base, model.get_layer("preprocessing"), model.get_layer("classification"))
        identity = {
            "classification": "EXPERIMENTAL_NO_VALIDADO",
            "seed": SEED,
            "max_epochs": EPOCHS,
            "batch_size": BATCH_SIZE,
            "learning_rate": 0.0003,
            "weights_sha256": WEIGHTS_SHA256,
            "baseline_metadata_sha256": _sha256(args.baseline_metadata),
            "expansion_metadata_sha256": _sha256(OUT_METADATA),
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
        }
        store = EpochCheckpoints(output, identity)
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
                path for path in store.directory.glob("epoch_*") if path.is_dir()
            )
            if not available:
                raise ValueError("No complete checkpoint available to resume")
            model, state = store.restore(available[-1], identity["architecture_sha256"])
            optimizer = model.optimizer
            for cb in cbs:
                cb.set_model(model)
            _restore_callback_state(cbs, state["callbacks"])
            rng.bit_generator.state = state["rng_state"]
            history, best_loss, best_epoch, start_epoch = (
                state["history"],
                state["best_validation_loss"],
                state["best_epoch"],
                state["completed_epoch"],
            )
        else:
            _preflight_checkpoint(output, model, identity)
        # One real decoded train and validation batch establishes the data path before epochs.
        train_pixels, _train_labels, _ = next(batches(train[:BATCH_SIZE]))
        valid_pixels, _valid_labels, _ = next(batches(valid[:BATCH_SIZE]))
        if (
            train_pixels.shape != (BATCH_SIZE, 224, 224, 3)
            or valid_pixels.shape != (BATCH_SIZE, 224, 224, 3)
            or not np.isfinite(train_pixels).all()
            or not np.isfinite(valid_pixels).all()
        ):
            raise RuntimeError("Data-flow smoke test failed")
        with build_observer(args, EPOCHS, (len(train) + 7) // 8) as live:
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
                correct += int(np.sum(np.argmax(prediction.numpy(), axis=1) == labels))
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
            live.epoch({"epoch": epoch + 1, "loss": entry["training_loss"],
                        "training_accuracy": entry["training_accuracy"],
                        "validation_loss": val_loss,
                        "validation_accuracy": metrics["accuracy"],
                        "validation_macro_f1": metrics["macro_f1"]})
            if val_loss < best_loss:
                best_loss, best_epoch = val_loss, epoch + 1
            for cb in cbs:
                cb.on_epoch_end(epoch, {"val_loss": val_loss})
            store.save(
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
        model, _ = store.restore(
            store.directory / f"epoch_{best_epoch:04d}", identity["architecture_sha256"]
        )
        final_loss, metrics, details = evaluate(model, batches, valid, config.classes)
        if abs(final_loss - best_loss) > 1e-5:
            raise ValueError("Restored validation loss does not match best checkpoint")
        model.save(output / "model.keras")
    comparison = {
        name: metrics[name] - baseline["validation"][name]
        for name in ("accuracy", "macro_f1", "balanced_accuracy")
    }
    comparison["validation_loss"] = final_loss - baseline["best_validation_loss"]
    metadata = {
        "classification": "EXPERIMENTAL_NO_VALIDADO",
        "experiment": "quinto-ampliacion-controlada",
        "selection_sha256": SELECTION_SHA256,
        "expansion_selection_version": expansion_meta["selection_version"],
        "expansion_metadata_sha256": _sha256(OUT_METADATA),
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
        "loss": "class-weighted cross entropy for optimization; unweighted loss reported",
        "class_weights": class_weights.tolist(),
        "classes": [asdict(c) for c in config.classes],
        "split": {
            "train": [r.image_id for r in train],
            "validation": [r.image_id for r in valid],
        },
        "incorporated_by_source_label": [
            {"source_id": source, "original_label": label, "count": count}
            for (source, label), count in sorted(
                Counter(
                    (r["source_id"], r["original_label"]) for r in expansion
                ).items()
            )
        ],
        "history": history,
        "validation": metrics,
        "predictions": details,
        "comparison_with_fourth": {"baseline_metadata_sha256": _sha256(args.baseline_metadata), "delta": comparison},
        "checkpointing": {
            "directory": "checkpoints",
            "resume": "immutable epoch checkpoint restores model, optimizer, callbacks and RNG",
            "preflight": "real trainer save/load path passed before epochs",
        },
        "seconds": time.monotonic() - started,
        "tensorflow_version": tf.__version__,
        "limitations": "Internal validation only; not validated.",
    }
    (output / "metadata.json").write_text(
        json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"Results: {output}", flush=True)


if __name__ == "__main__":
    main()
