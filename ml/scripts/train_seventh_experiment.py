"""Seventh controlled experiment: 4,500 audited images from the sixth model.

This program deliberately refuses to start when the frozen selection, protected
validation split, image bytes, checkpoint mechanism, or live observer differ
from their recorded contracts.  It neither changes the selection manifests nor
uses the provisional reservation or test data.
"""

import argparse
import csv
import hashlib
import json
import os
import sys
import time
import urllib.request
from collections import Counter
from dataclasses import asdict, replace
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
# The prior CPU experiments ran with this bounded runtime.  Set it before the
# TensorFlow import so initialization does not probe an unavailable accelerator.
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "1")
os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import tensorflow as tf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ml/src"))
sys.path.insert(0, str(ROOT / "ml/scripts"))

from evaluate_academic_experiment import calculate_metrics
from prepare_seventh_mass_expansion import (  # read-only validation helpers
    INSPECTIONS, OUT_FINAL, OUT_METADATA, ROOTS, SAFE_CANDIDATES, SIXTH,
    TARGET_TOTAL, digest, load_inventory, load_current, verify_bytes,
)
from train_fourth_experiment import EpochCheckpoints, _canonical_hash, _restore_callback_state, evaluate
from train_sixth_experiment import FINE_TUNE_LAYERS, configure_trainability, load_verified_final_checkpoint

from solanumia_ml.experiment import first_experiment_config
from solanumia_ml.image_batches import CandidateImage, CandidateManifest, inspect_candidate_batches, verify_candidate_content
from solanumia_ml.preparation import _verified_inventory
from solanumia_ml.training_observer import HttpTrainingObserver, TrainingObserver
from solanumia_ml.activation_sampling import make_sampler

EPOCHS = 8
BATCH_SIZE = 8
# Sixth ended at 5e-6 after ReduceLROnPlateau.  Keeping that proven small rate
# avoids a discontinuity when adding data while retaining its fitted weights.
LEARNING_RATE = 5e-6
SEED = 20261027
SIXTH_DIR = SIXTH.parent
PROTECTED = ROOT / "reports/candidatos-reducidos-485-74-no-autorizados.csv"


def callbacks():
    return [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", min_delta=0.001, patience=3),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2,
                                             min_delta=0.001, min_lr=1e-7),
    ]


class StrictObserver(HttpTrainingObserver):
    """Observer that turns failed local publication/HTTP serving into a stop."""
    def write(self):
        if not super().write():
            raise RuntimeError("The live observer could not persist its event")
        with urllib.request.urlopen(self.endpoint, timeout=5) as response:
            if response.status != 200:
                raise RuntimeError(f"Visualizer channel returned HTTP {response.status}")
            served = json.loads(response.read().decode("utf-8"))
        if served.get("updated_at") != self.data.get("updated_at"):
            raise RuntimeError("The live observer did not persist its event")
        if served.get("state") != self.data["state"] or served.get("epoch") != self.data["epoch"]:
            raise RuntimeError("Vite is not serving the published observer event")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _candidate_components():
    """Map every approved prior candidate to its audited component identifier."""
    mapping = {}
    for source in (SAFE_CANDIDATES, PROTECTED):
        with source.open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                value = row["image_id"]
                previous = mapping.setdefault(value, row)
                if previous["component_id"] != row["component_id"]:
                    raise ValueError(f"Inconsistent component provenance: {value}")
    return mapping


def build_seventh_split():
    """Return the 4,500 development records and the frozen 97-image validation."""
    source_meta = json.loads((SIXTH_DIR / "metadata.json").read_text(encoding="utf-8-sig"))
    proposal = json.loads(OUT_METADATA.read_text(encoding="utf-8"))
    config = first_experiment_config()
    if source_meta.get("classification") != "EXPERIMENTAL_NO_VALIDADO":
        raise ValueError("Sixth artifact classification changed")
    if source_meta["classes"] != [asdict(item) for item in config.classes]:
        raise ValueError("Sixth artifact no longer has the protected 18 outputs")
    if proposal.get("classification") != "EXPERIMENTAL_NO_VALIDADO" or proposal.get("target_total") != TARGET_TOTAL:
        raise ValueError("Seventh proposal identity changed")
    if sha256(OUT_FINAL) != proposal["output_sha256"]["reports\\manifiesto-septimo-4500-no-autorizado.csv"]:
        raise ValueError("Seventh manifest checksum differs from its record")
    inventory_index = load_inventory()
    retained = load_current(source_meta["classes"], inventory_index)
    with OUT_FINAL.open(encoding="utf-8", newline="") as stream:
        selected = list(csv.DictReader(stream))
    if len(selected) != TARGET_TOTAL or len({row["image_id"] for row in selected}) != TARGET_TOTAL:
        raise ValueError("Expected exactly 4,500 unique selected photographs")
    if Counter(row["role"] for row in selected) != {"retained_sixth_training": 1182, "seventh_added": 3318}:
        raise ValueError("Retained/added selection counts differ")
    if any(row["proposed_partition"] != "desarrollo" for row in selected):
        raise ValueError("Training manifest includes a non-development partition")
    selected_ids = {row["image_id"] for row in selected}
    if selected_ids != {item["image_id"] for item in retained} | (selected_ids - {item["image_id"] for item in retained}):
        raise ValueError("Invalid selected identity set")
    if not {item["image_id"] for item in retained} <= selected_ids:
        raise ValueError("One of the 1,182 sixth training images is missing")
    components = _candidate_components()
    validation_ids = set(source_meta["split"]["validation"])
    if len(validation_ids) != 97 or validation_ids & selected_ids:
        raise ValueError("Frozen internal validation overlaps seventh training")
    with PROTECTED.open(encoding="utf-8", newline="") as stream:
        protected_rows = list(csv.DictReader(stream))
    reservation = {row["image_id"] for row in protected_rows if row["proposed_partition"] == "evaluacion_provisional"}
    if len(reservation) != 74 or reservation & selected_ids:
        raise ValueError("Provisional reservation overlaps seventh training")
    if not validation_ids <= {row["image_id"] for row in protected_rows}:
        raise ValueError("The 97 frozen validation identities are not protected")
    rows = []
    for row in selected:
        component = components.get(row["image_id"])
        if component is None:
            raise ValueError(f"Missing component provenance: {row['image_id']}")
        source, relative = row["source_id"], row["relative_path"]
        if "test" in {part.casefold() for part in Path(relative).parts}:
            raise ValueError(f"Test path included: {row['image_id']}")
        expected = inventory_index.get((source, relative.replace("\\", "/")))
        if expected is None or expected["sha256"] != row["sha256"] or expected["original_label"] != row["original_label"]:
            raise ValueError(f"Manifest provenance, label, or SHA differs: {row['image_id']}")
        rows.append(CandidateImage(row["image_id"], source, row["original_label"], relative,
                                   component["component_id"], "desarrollo", "NO_AUTORIZADO",
                                   proposal["selection_version"], next(c.index for c in config.classes if (c.source_id, c.original_label) == (source, row["original_label"])),
                                   ROOTS[source] / relative))
    valid = []
    for value in source_meta["split"]["validation"]:
        row = components.get(value)
        if row is None:
            raise ValueError(f"Missing validation component provenance: {value}")
        source, relative = value.split(":", 1)
        expected = inventory_index[(source, relative)]
        valid.append(CandidateImage(value, source, expected["original_label"], relative, row["component_id"],
                                    "desarrollo", "NO_AUTORIZADO", proposal["selection_version"],
                                    next(c.index for c in config.classes if (c.source_id, c.original_label) == (source, expected["original_label"])), ROOTS[source] / relative))
    if {item.component_id for item in rows} & {item.component_id for item in valid}:
        raise ValueError("Known component conflict crosses training/validation")
    # Hash all selected bytes immediately before creating a trainable output.
    verify_bytes(selected)
    manifests = {source: path.read_bytes() for source, path in zip((c.source_id for c in config.classes[::10]), INSPECTIONS, strict=True)}
    inventory = _verified_inventory(manifests, dict(config.manifest_sha256), config)
    manifest = CandidateManifest(sha256(OUT_FINAL), proposal["selection_version"], tuple(rows))
    verify_candidate_content(manifest, inventory)
    return manifest, inventory, tuple(rows), tuple(valid), source_meta, proposal


def preflight_checkpoint(output, model, identity):
    store = EpochCheckpoints(output, identity)
    saved = store.save(model, 0, [], float("inf"), 0, [], {})
    restored, state = store.restore(saved, identity["architecture_sha256"])
    if state["completed_epoch"] or int(restored.optimizer.iterations.numpy()) != int(model.optimizer.iterations.numpy()):
        raise RuntimeError("Checkpoint restoration preflight failed")
    for child in saved.iterdir(): child.unlink()
    saved.rmdir(); store.directory.rmdir()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--resume", type=Path)
    args = parser.parse_args()
    if not (SIXTH_DIR / "model.keras").is_file() or not (SIXTH_DIR / "metadata.json").is_file():
        raise FileNotFoundError("Sixth model artifacts are missing")
    manifest, inventory, train, valid, sixth, proposal = build_seventh_split()
    counts = np.bincount([row.class_index for row in train], minlength=18)
    class_weights = (len(train) / (18 * counts)).astype("float32")
    output = args.resume or ROOT / "model_artifacts" / ("academico_septimo_" + datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ"))
    if args.resume:
        if not output.is_dir() or (output / "model.keras").exists(): raise ValueError("Resume needs an unfinished seventh directory")
    else:
        output.mkdir(exist_ok=False)

    def batches(rows):
        return inspect_candidate_batches(replace(manifest, records=tuple(rows)), "desarrollo", batch_size=BATCH_SIZE, inventory=inventory)

    tf.keras.utils.set_random_seed(SEED); rng = np.random.default_rng(SEED); started = time.monotonic()
    with tf.device("/CPU:0"):
        model = tf.keras.models.load_model(SIXTH_DIR / "model.keras")
        base, layers = configure_trainability(model)
        model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE))
        sampler = make_sampler(base, model.get_layer("preprocessing"), model.get_layer("classification"))
        identity = {"classification": "EXPERIMENTAL_NO_VALIDADO", "experiment": "septimo-ajuste-fino-4500-controlado", "seed": SEED, "sixth_model_sha256": sha256(SIXTH_DIR / "model.keras"), "sixth_metadata_sha256": sha256(SIXTH_DIR / "metadata.json"), "manifest_sha256": sha256(OUT_FINAL), "max_epochs": EPOCHS, "batch_size": BATCH_SIZE, "learning_rate": LEARNING_RATE, "classes": [asdict(c) for c in first_experiment_config().classes], "split_sha256": _canonical_hash({"train": [r.image_id for r in train], "validation": [r.image_id for r in valid]}), "class_weights": class_weights.tolist(), "fine_tune_layers": layers, "architecture_sha256": _canonical_hash(json.loads(model.to_json()))}
        store = EpochCheckpoints(output, identity); cbs = callbacks()
        for callback in cbs:
            callback.set_model(model); callback.set_params({"epochs": EPOCHS, "steps": (len(train) + BATCH_SIZE - 1) // BATCH_SIZE, "verbose": 0}); callback.on_train_begin()
        history, best_loss, best_epoch, start_epoch = [], float("inf"), 0, 0
        if args.resume:
            checkpoints = sorted(path for path in store.directory.glob("epoch_*") if path.is_dir())
            if not checkpoints: raise ValueError("No complete checkpoint available")
            model, state = store.restore(checkpoints[-1], identity["architecture_sha256"])
            for callback in cbs: callback.set_model(model)
            _restore_callback_state(cbs, state["callbacks"]); rng.bit_generator.state = state["rng_state"]
            history, best_loss, best_epoch, start_epoch = state["history"], state["best_validation_loss"], state["best_epoch"], state["completed_epoch"]
        else:
            preflight_checkpoint(output, model, identity)
        train_pixels, _, _ = next(batches(train[:BATCH_SIZE])); valid_pixels, _, _ = next(batches(valid[:BATCH_SIZE]))
        if train_pixels.shape != (BATCH_SIZE, 224, 224, 3) or valid_pixels.shape != (BATCH_SIZE, 224, 224, 3) or not np.isfinite(train_pixels).all() or not np.isfinite(valid_pixels).all(): raise RuntimeError("Data-flow smoke test failed")
        with StrictObserver(EPOCHS, (len(train) + BATCH_SIZE - 1) // BATCH_SIZE) as live:
            for epoch in range(start_epoch, EPOCHS):
                loss_sum = correct = count = 0
                shuffled = [train[i] for i in rng.permutation(len(train))]
                for number, (pixels, labels, _) in enumerate(batches(shuffled), 1):
                    with tf.GradientTape() as tape:
                        prediction = model(pixels, training=True); losses = tf.keras.losses.sparse_categorical_crossentropy(labels, prediction); loss = tf.reduce_mean(losses * tf.gather(class_weights, labels))
                    gradients = tape.gradient(loss, model.trainable_weights)
                    if not bool(tf.math.is_finite(loss)) or any(g is None or not bool(tf.reduce_all(tf.math.is_finite(g))) for g in gradients): raise RuntimeError("Invalid loss or gradients")
                    model.optimizer.apply_gradients(zip(gradients, model.trainable_weights)); loss_sum += float(tf.reduce_sum(losses)); correct += int(np.sum(np.argmax(prediction.numpy(), axis=1) == labels)); count += len(labels)
                    if number == 1:
                        values, seconds = sampler(pixels); live.activations(values, epoch + 1, number, seconds)
                    live.batch(epoch + 1, number, loss_sum / count, correct / count)
                val_loss, metrics, _ = evaluate(model, batches, valid, first_experiment_config().classes)
                entry = {"epoch": epoch + 1, "training_loss": loss_sum / count, "training_accuracy": correct / count, "validation_loss": val_loss, "validation_accuracy": metrics["accuracy"], "validation_macro_f1": metrics["macro_f1"], "learning_rate": float(model.optimizer.learning_rate.numpy())}
                history.append(entry); live.epoch({"epoch": epoch + 1, "loss": entry["training_loss"], "training_accuracy": entry["training_accuracy"], "validation_loss": val_loss, "validation_accuracy": metrics["accuracy"], "validation_macro_f1": metrics["macro_f1"]})
                if val_loss < best_loss: best_loss, best_epoch = val_loss, epoch + 1
                for callback in cbs: callback.on_epoch_end(epoch, {"val_loss": val_loss})
                store.save(model, epoch + 1, history, best_loss, best_epoch, cbs, rng.bit_generator.state); print(json.dumps(entry), flush=True)
                if model.stop_training: break
        for callback in cbs: callback.on_train_end()
        model = load_verified_final_checkpoint(store, store.directory / f"epoch_{best_epoch:04d}")
        final_loss, metrics, details = evaluate(model, batches, valid, first_experiment_config().classes)
        if abs(final_loss - best_loss) > 1e-5: raise RuntimeError("Best checkpoint validation mismatch")
        model.save(output / "model.keras")
    final_hash = sha256(output / "model.keras")
    comparison = {name: metrics[name] - sixth["validation"][name] for name in ("accuracy", "macro_f1", "balanced_accuracy")}; comparison["validation_loss"] = final_loss - sixth["best_validation_loss"]
    evaluation = {**metrics, "validation_loss": final_loss, "samples": len(valid), "predictions": details, "model_sha256": final_hash}
    (output / "evaluation.json").write_text(json.dumps(evaluation, indent=2, ensure_ascii=False), encoding="utf-8")
    metadata = {"classification": "EXPERIMENTAL_NO_VALIDADO", "experiment": "septimo-ajuste-fino-4500-controlado", "source_model": str(SIXTH_DIR / "model.keras"), "source_model_sha256": identity["sixth_model_sha256"], "manifest": str(OUT_FINAL), "manifest_sha256": identity["manifest_sha256"], "images": {"total": len(train), "retained_sixth": 1182, "added": 3318, "validation_internal": len(valid)}, "epochs": len(history), "max_epochs": EPOCHS, "best_epoch": best_epoch, "best_validation_loss": best_loss, "batch_size": BATCH_SIZE, "learning_rate": LEARNING_RATE, "learning_rate_rationale": "Continues the sixth model at its final reduced rate (5e-6)", "seed": SEED, "fine_tune_layers": layers, "batch_normalization": "all frozen; inherited base invoked with training=False", "class_weights": class_weights.tolist(), "augmentation": "inherited sixth model; train only: horizontal flip, rotation +/-10 degrees, zoom 0.9-1.1", "classes": [asdict(c) for c in first_experiment_config().classes], "split": {"train": [r.image_id for r in train], "validation": [r.image_id for r in valid]}, "history": history, "validation": metrics, "predictions": details, "comparison_with_sixth": comparison, "final_model_sha256": final_hash, "checkpoints": "checkpoints/epoch_#### contains verified full model, optimizer, callback state and RNG state", "seconds": time.monotonic() - started, "tensorflow_version": tf.__version__, "limitations": "Internal validation only; EXPERIMENTAL_NO_VALIDADO."}
    (output / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Results: {output}", flush=True)


if __name__ == "__main__": main()
