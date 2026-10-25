"""Batch preparation primitives; real-data execution remains blocked.

The model owns MobileNetV2 preprocessing: batches contain RGB float pixels in
[0, 255], not already-normalized values. Private primitives allow synthetic
contract tests; they do not grant permission to process an inventory.
"""
from collections.abc import Iterator, Mapping
from pathlib import Path

from .exceptions import ExperimentalStepPending
from .preparation import PreliminaryPlan, _verified_inventory
from .reservation import State
from .selection import protected_image_reference


def prepare_image_batches(plan: PreliminaryPlan, manifests: Mapping[str, bytes],
                          roots: Mapping[str, Path]):
    """Reject all execution until the existing authorization contract permits it."""
    raise ExperimentalStepPending(
        "Real image preparation is blocked: no executable authorization exists"
    )


def _validated_references(plan: PreliminaryPlan, manifests: Mapping[str, bytes],
                          roots: Mapping[str, Path]) -> tuple[tuple[Path, int], ...]:
    """Validate technical traceability for isolated synthetic contract tests."""
    config = plan.config
    config.validate()
    if plan.manifest_sha256 != tuple(sorted(config.manifest_sha256)):
        raise ValueError("Plan must reference the complete inventory")
    records = _verified_inventory(manifests, dict(config.manifest_sha256), config)
    if set(roots) != {row.source_id for row in records}:
        raise ValueError("A root for every inventory source is required")
    inventory = {(row.source_id, row.image_path): row for row in records}
    labels = {(item.source_id, item.original_label): item.index for item in config.classes}
    approvals = dict(plan.selection.approvals)
    seen = set()
    result = []
    for assignment in plan.selection.assignments:
        record = assignment.record
        key = (record.key.source_id, record.key.image_path)
        row = inventory.get(key)
        if row is None or key in seen:
            raise ValueError("Selection contains an unknown or repeated inventory identity")
        seen.add(key)
        label_key = (row.source_id, row.original_label)
        if (label_key not in labels or record.original_label != row.original_label
                or record.source_dataset != row.source_dataset
                or record.canonical_label != str(labels[label_key])):
            raise ValueError("Selection label or provenance does not match inventory")
        approval = approvals.get(record.group_id)
        if (assignment.state != State.DESARROLLO_CANDIDATO or approval is None
                or approval.state != State.DESARROLLO_CANDIDATO):
            raise ValueError("Reserved, quarantined, pending or unapproved group")
        result.append((protected_image_reference(roots[row.source_id], row, config), labels[label_key]))
    if not result or len(result) > config.resource_limits.max_images:
        raise ValueError("Selection exceeds the configured image limit")
    if {index for _, index in result} != set(range(18)):
        raise ValueError("Selection must preserve all 18 labels")
    return tuple(result)


def _synthetic_batches(references: tuple[tuple[Path, int], ...], batch_size: int
                       ) -> Iterator[tuple[object, object]]:
    """Decode one small batch at a time for synthetic tests only."""
    if not 1 <= batch_size <= 16:
        raise ValueError("Batch size must be between 1 and 16")
    import numpy as np
    from PIL import Image

    for start in range(0, len(references), batch_size):
        images, labels = [], []
        for path, index in references[start:start + batch_size]:
            with Image.open(path) as image:
                rgb = image.convert("RGB").resize((224, 224))
                images.append(np.asarray(rgb, dtype=np.float32))
            labels.append(index)
        yield np.stack(images), np.asarray(labels, dtype=np.int32)
