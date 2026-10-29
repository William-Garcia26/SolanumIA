"""Isolated one-update checkpoint smoke test for the eighth experiment.

This is deliberately not an eighth-experiment training entry point.  It reads
only one batch from the authorized eighth training manifest, writes all output
under an explicitly supplied private directory, and never writes model
artifacts in the repository.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import os
import sys
import traceback
from datetime import UTC, datetime
from pathlib import Path

import numpy as np

# Keep this before importing the training module (which imports TensorFlow).
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
os.environ.setdefault("TF_NUM_INTRAOP_THREADS", "1")
os.environ.setdefault("TF_NUM_INTEROP_THREADS", "1")

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "ml/scripts"), str(ROOT / "ml/src")]


def _peak_working_set_bytes() -> int | None:
    """Return Windows peak working set without requiring an extra package."""
    if os.name != "nt":
        return None

    class PROCESS_MEMORY_COUNTERS_EX(ctypes.Structure):
        _fields_ = [
            ("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong),
            ("PeakWorkingSetSize", ctypes.c_size_t), ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t), ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t), ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t), ("PeakPagefileUsage", ctypes.c_size_t),
            ("PrivateUsage", ctypes.c_size_t),
        ]

    counters = PROCESS_MEMORY_COUNTERS_EX()
    counters.cb = ctypes.sizeof(counters)
    ok = ctypes.WinDLL("psapi").GetProcessMemoryInfo(
        ctypes.WinDLL("kernel32").GetCurrentProcess(),
        ctypes.byref(counters),
        counters.cb,
    )
    return int(counters.PeakWorkingSetSize) if ok else None


def _json(path: Path, value: object) -> None:
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False), encoding="utf-8")


def _default_output() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%S%fZ")
    return base / "SolanumIA" / "private-checkpoint-smoke" / f"run-{stamp}"


def _train_one_update(output: Path) -> dict[str, object]:
    # Imports here guarantee that --restore starts a fresh Python process and
    # avoids building the training data pipeline at all.
    import tensorflow as tf
    from train_eighth_experiment import (
        BATCH_SIZE,
        LEARNING_RATE,
        MANIFEST,
        SEED,
        SEVENTH,
        build,
        callbacks,
        restore_checkpoint,
        sha,
    )
    from train_fourth_experiment import EpochCheckpoints, _canonical_hash
    from train_sixth_experiment import configure_trainability
    from dataclasses import asdict, replace
    from solanumia_ml.image_batches import inspect_candidate_batches

    cfg, manifest, train, _valid, inventory, _seventh = build()
    # The only batch iterator instantiated here is based on ``train`` from the
    # authorized eighth manifest.  Protected validation records are never read.
    def batches(records):
        return inspect_candidate_batches(
            replace(manifest, records=tuple(records)),
            "desarrollo", batch_size=BATCH_SIZE, inventory=inventory,
        )

    source_before = sha(SEVENTH / "model.keras")
    tf.keras.utils.set_random_seed(SEED)
    rng = np.random.default_rng(SEED)
    with tf.device("/CPU:0"):
        model = tf.keras.models.load_model(SEVENTH / "model.keras")
        _base, layers = configure_trainability(model)
        model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE))
        identity = {
            "purpose": "isolated-eighth-one-update-checkpoint-smoke",
            "source_model": str(SEVENTH / "model.keras"),
            "source_model_sha256": source_before,
            "training_manifest": str(MANIFEST),
            "training_manifest_sha256": sha(MANIFEST),
            "training_image_count": len(train),
            "batch_size": BATCH_SIZE,
            "learning_rate": LEARNING_RATE,
            "seed": SEED,
            "classes": [asdict(c) for c in cfg.classes],
            "fine_tune_layers": layers,
            "architecture_sha256": _canonical_hash(json.loads(model.to_json())),
        }
        store = EpochCheckpoints(output, identity)
        cbs = callbacks()
        for callback in cbs:
            callback.set_model(model)
            callback.set_params({"epochs": 1, "steps": 1, "verbose": 0})
            callback.on_train_begin()

        selected = [train[index] for index in rng.permutation(len(train))[:BATCH_SIZE]]
        pixels, labels, batch_rows = next(batches(selected))
        if len(batch_rows) != BATCH_SIZE or any(row not in train for row in batch_rows):
            raise RuntimeError("Smoke-test batch is not exactly the authorized training batch")
        before = [weight.numpy().copy() for weight in model.trainable_weights]
        iterations_before = int(model.optimizer.iterations.numpy())
        with tf.GradientTape() as tape:
            prediction = model(pixels, training=True)
            losses = tf.keras.losses.sparse_categorical_crossentropy(labels, prediction)
            counts = np.bincount([row.class_index for row in train], minlength=18)
            weights = np.minimum(np.sqrt(len(train) / (18 * counts)), 4).astype("float32")
            loss = tf.reduce_mean(losses * tf.gather(weights, labels))
        gradients = tape.gradient(loss, model.trainable_weights)
        if not bool(tf.math.is_finite(loss)) or any(
            grad is None or not bool(tf.reduce_all(tf.math.is_finite(grad))) for grad in gradients
        ):
            raise RuntimeError("Invalid loss or gradients during isolated update")
        model.optimizer.apply_gradients(zip(gradients, model.trainable_weights))
        iterations_after = int(model.optimizer.iterations.numpy())
        delta_l1 = float(sum(np.abs(old - new.numpy()).sum() for old, new in zip(before, model.trainable_weights)))
        if iterations_after != iterations_before + 1 or not np.isfinite(delta_l1) or delta_l1 <= 0:
            raise RuntimeError("Expected exactly one real weight update was not observed")

        checkpoint = store.save(model, 1, [], float("inf"), 0, cbs, rng.bit_generator.state)
        # Validate from disk in this process; the explicit --restore mode does
        # the required independent-process validation.
        state = store._validate(checkpoint)
        if state["identity"] != identity:
            raise RuntimeError("Saved checkpoint identity differs from requested identity")

    source_after = sha(SEVENTH / "model.keras")
    if source_after != source_before:
        raise RuntimeError("Seventh source model changed during smoke test")
    result = {
        "status": "trained-and-checkpoint-validated",
        "checkpoint": str(checkpoint),
        "checkpoint_model_sha256": state["model_sha256"],
        "source_model_sha256_before": source_before,
        "source_model_sha256_after": source_after,
        "optimizer_iterations_before": iterations_before,
        "optimizer_iterations_after": iterations_after,
        "weight_delta_l1": delta_l1,
        "batch_image_ids": [row.image_id for row in batch_rows],
    }
    _json(output / "update.json", result)
    return result


def _restore(checkpoint: Path) -> dict[str, object]:
    import tensorflow as tf  # Deliberately a new process invocation.
    from train_eighth_experiment import restore_checkpoint, sha
    from train_fourth_experiment import EpochCheckpoints

    checkpoint = checkpoint.resolve()
    output = checkpoint.parent.parent
    update = json.loads((output / "update.json").read_text(encoding="utf-8"))
    state = json.loads((checkpoint / "state.json").read_text(encoding="utf-8"))
    identity = state["identity"]
    store = EpochCheckpoints(output, identity)
    model, restored_state = restore_checkpoint(store, checkpoint)
    source = Path(identity["source_model"])
    if sha(source) != identity["source_model_sha256"]:
        raise RuntimeError("The protected seventh source digest no longer matches checkpoint identity")
    if restored_state["identity"] != identity or restored_state["model_sha256"] != update["checkpoint_model_sha256"]:
        raise RuntimeError("Checkpoint identity or digest changed before independent restore")
    if int(model.optimizer.iterations.numpy()) != update["optimizer_iterations_after"]:
        raise RuntimeError("Restored optimizer state does not match the one-update record")
    result = {
        "status": "independent-restore-validated",
        "checkpoint": str(checkpoint),
        "checkpoint_model_sha256": restored_state["model_sha256"],
        "optimizer_iterations": int(model.optimizer.iterations.numpy()),
        "identity": identity,
    }
    _json(output / "restore-verification.json", result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, help="New private directory for this run")
    parser.add_argument("--restore", type=Path, metavar="CHECKPOINT", help="Validate a completed checkpoint in a separate process")
    args = parser.parse_args()
    if bool(args.output) == bool(args.restore):
        parser.error("supply exactly one of --output or --restore")

    output = args.restore.resolve().parent.parent if args.restore else args.output or _default_output()
    if args.restore:
        if not args.restore.is_dir():
            raise FileNotFoundError(f"Checkpoint directory does not exist: {args.restore}")
    else:
        output.mkdir(parents=True, exist_ok=False)
    try:
        result = _restore(args.restore) if args.restore else _train_one_update(output)
        result["exit_code"] = 0
        result["peak_working_set_bytes"] = _peak_working_set_bytes()
        result["timestamp_utc"] = datetime.now(UTC).isoformat()
        _json(output / ("restore-process.json" if args.restore else "result.json"), result)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except BaseException as exc:
        error = {
            "status": "failed",
            "exit_code": 1,
            "error_type": type(exc).__name__,
            "error": str(exc),
            "traceback": traceback.format_exc(),
            "peak_working_set_bytes": _peak_working_set_bytes(),
            "timestamp_utc": datetime.now(UTC).isoformat(),
        }
        output.mkdir(parents=True, exist_ok=True)
        _json(output / ("restore-error.json" if args.restore else "error.json"), error)
        print(json.dumps(error, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
