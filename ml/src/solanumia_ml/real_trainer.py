"""CPU training primitives; the validated-model entry remains blocked.

The separate local academic script checks the fixed selection before using these
primitives. It does not approve a model or satisfy B3C.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import math
from dataclasses import asdict, dataclass, replace
from pathlib import Path

from .exceptions import ExperimentalStepPending
from .experiment import ExperimentConfig, first_experiment_config
from .image_batches import (
    _synthetic_batches,
    inspect_candidate_batches,
    inspect_candidate_manifest,
    verify_candidate_content,
)
from .preliminary import compile_preliminary_model
from .preparation import _verified_inventory
from .reduced_candidates import reduce_candidates
from .splitting import prepare_grouped_records


@dataclass(frozen=True)
class TrainingOptions:
    epochs: int = 3
    batch_size: int = 4

    def validate(self) -> None:
        if type(self.epochs) is not int or not 1 <= self.epochs <= 3:
            raise ValueError("epochs must be an integer between 1 and 3")
        if type(self.batch_size) is not int or not 1 <= self.batch_size <= 16:
            raise ValueError("batch_size must be an integer between 1 and 16")


def train_real_selection(*_args: object, **_kwargs: object) -> None:
    """Block before inspecting any data; a future reviewed authorization is required.

    Neither flags, registry paths, hashes nor caller-constructed verification
    results can authorize this operation. The experimental B3C registry has no
    established trust boundary. Verification and consumption must also bind
    the protected reservation and the exact image bytes used by the trainer.
    """
    raise ExperimentalStepPending("Real training is blocked: B3C and a reviewed selection authorization are required")


def _execute_batches(config: ExperimentConfig, options: TrainingOptions, references,
                     output_dir: Path) -> dict:
    """Internal executor for isolated synthetic tests, never an authorization check.

    Before real use a reviewed entry point must validate complete provenance,
    protected groups and a specific authorization, and bind them to this call.
    """
    options.validate()
    config.validate()
    if (config.classes != first_experiment_config().classes
            or config.resource_limits.device != "cpu"
            or config.resource_limits.pretrained_weights != "none"):
        raise ValueError("The original 18-class CPU contract is required")
    references = tuple(references)
    if not references or len(references) > config.resource_limits.max_images:
        raise ValueError("Invalid image count")
    if any(type(index) is not int or index not in range(18) for _, index in references):
        raise ValueError("Invalid class index")
    if {index for _, index in references} != set(range(18)):
        raise ValueError("All 18 original classes must be represented")
    return _train_batches(config, options, lambda: _synthetic_batches(references, options.batch_size), output_dir)


def _prepare_reduced_candidate_execution(payload, expected_sha256, roots, manifests, original_rows,
                                         grouped_records, edges, relations, excluded_groups):
    """Validate the reduced proposal and its bytes; never authorize execution."""
    if hashlib.sha256(payload).hexdigest() != expected_sha256:
        raise ValueError("Candidate manifest fingerprint mismatch")
    config = first_experiment_config()
    inventory = _verified_inventory(manifests, dict(config.manifest_sha256), config)
    labels = {(r.source_id, r.original_label): f"original:{r.source_id}:{r.original_label}"
              for r in inventory}
    verified_groups = prepare_grouped_records(inventory, labels)
    if {r.key: r for r in grouped_records} != {r.key: r for r in verified_groups}:
        raise ValueError("Groups differ from the frozen inventory")
    expected = reduce_candidates(original_rows, verified_groups, edges, relations, excluded_groups)
    actual = tuple(csv.DictReader(io.StringIO(payload.decode("utf-8-sig"), newline="")))
    if actual != expected:
        raise ValueError("Reduced manifest differs from the reviewed candidate proposal")
    manifest = inspect_candidate_manifest(payload, roots)
    verify_candidate_content(manifest, inventory)
    return manifest, inventory


def _orchestrate_reduced_candidate_test(payload, expected_sha256, roots, manifests, original_rows,
                                        grouped_records, edges, relations, excluded_groups, output_dir,
                                        *, options=None):
    """Internal technical integration primitive; not an authorization boundary."""
    manifest, inventory = _prepare_reduced_candidate_execution(
        payload, expected_sha256, roots, manifests, original_rows, grouped_records,
        edges, relations, excluded_groups,
    )
    return _execute_candidate_batches(first_experiment_config(), options or TrainingOptions(1, 4), manifest,
                                      output_dir, inventory=inventory)


def _execute_candidate_batches(config, options, manifest, output_dir, *, inventory=None, experiment_metadata=None):
    """Exercise the candidate adapter in synthetic tests; does not authorize real data."""
    options.validate()
    records = tuple(row for row in manifest.records if row.partition == "desarrollo")
    if not records or len(records) > config.resource_limits.max_images:
        raise ValueError("Invalid image count")
    if {row.class_index for row in records} != set(range(18)):
        raise ValueError("All 18 original classes must be represented")
    def batches():
        kwargs = {} if inventory is None else {"inventory": inventory}
        for pixels, labels, _ in inspect_candidate_batches(
                manifest, "desarrollo", batch_size=options.batch_size, **kwargs):
            yield pixels, labels
    if experiment_metadata is None:
        return _train_batches(config, options, batches, output_dir)
    return _train_batches(config, options, batches, output_dir, experiment_metadata=experiment_metadata)


def _train_batches(config, options, batches, output_dir, *, experiment_metadata=None):
    options.validate()
    config.validate()
    if (config.classes != first_experiment_config().classes
            or config.resource_limits.device != "cpu"
            or config.resource_limits.pretrained_weights != "none"):
        raise ValueError("The original 18-class CPU contract is required")
    output_dir = Path(output_dir)
    # An exclusive directory prevents overwriting earlier experiment artifacts.
    output_dir.mkdir(parents=False, exist_ok=False)
    import platform
    import time

    import tensorflow as tf

    configured = replace(config, epochs=options.epochs, batch_size=options.batch_size)
    model = None
    try:
        with tf.device("/CPU:0"):
            model = compile_preliminary_model(configured)
            history = []
            started = time.monotonic()
            for epoch in range(options.epochs):
                total_loss = total_correct = count = 0
                for pixels, labels in batches():
                    with tf.GradientTape() as tape:
                        predictions = model(pixels, training=True)
                        loss = tf.reduce_mean(tf.keras.losses.sparse_categorical_crossentropy(labels, predictions))
                    gradients = tape.gradient(loss, model.trainable_weights)
                    if (not bool(tf.math.is_finite(loss).numpy()) or not gradients
                            or any(g is None or not bool(tf.reduce_all(tf.math.is_finite(g)).numpy()) for g in gradients)):
                        raise RuntimeError("Non-finite loss or invalid gradients")
                    model.optimizer.apply_gradients(zip(gradients, model.trainable_weights))
                    n = len(labels)
                    total_loss += float(loss.numpy()) * n
                    total_correct += int(tf.reduce_sum(tf.cast(tf.equal(
                        tf.argmax(predictions, axis=1, output_type=tf.int32), labels), tf.int32)).numpy())
                    count += n
                mean_loss = total_loss / count
                if not math.isfinite(mean_loss):
                    raise RuntimeError("Non-finite epoch loss")
                history.append({"epoch": epoch + 1, "loss": mean_loss,
                                "training_accuracy": total_correct / count, "samples": count})
            model.save(output_dir / "model.keras")
            metadata = {"classification": "synthetic_technical_test_only", "config": asdict(configured),
                        "tensorflow_version": tf.__version__, "metrics": history,
                        "evaluation": "training batches only; no independent evaluation"}
            if experiment_metadata is not None:
                metadata.update(experiment_metadata)
                metadata.update({"classification": "EXPERIMENTAL_NO_VALIDADO",
                                 "python_version": platform.python_version(),
                                 "keras_version": tf.keras.__version__,
                                 "training_seconds": time.monotonic() - started})
            (output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
            return metadata
    finally:
        del model
        tf.keras.backend.clear_session()
