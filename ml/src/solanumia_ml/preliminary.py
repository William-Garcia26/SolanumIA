"""Preliminary building blocks. Real-image training remains unconditionally blocked."""

from __future__ import annotations

import random
from collections.abc import Iterator, Mapping, Sequence
from pathlib import Path

from .architectures import build_architecture
from .exceptions import ExperimentalStepPending
from .experiment import ExperimentConfig, class_index
from .manifests import ManifestRecord
from .selection import protected_image_reference


def choose_whole_groups(group_sizes: Mapping[str, int], *, seed: int, limit: int = 720) -> tuple[str, ...]:
    """Deterministic packing primitive; callers must first exclude reserved groups.

    This is not an authorization or a selection from the B3B manifests.
    """
    if not 1 <= limit <= 720 or any(size < 1 for size in group_sizes.values()):
        raise ValueError("Invalid sample limit or group size")
    groups = sorted(group_sizes)
    random.Random(seed).shuffle(groups)
    chosen: list[str] = []
    count = 0
    for group in groups:
        if count + group_sizes[group] <= limit:
            chosen.append(group)
            count += group_sizes[group]
    return tuple(chosen)


def read_image(path: Path):
    """Decode one image in read-only mode, returning RGB pixels at 224 x 224."""
    import numpy as np
    from PIL import Image, UnidentifiedImageError

    try:
        with Image.open(path) as image:
            image.load()
            return np.asarray(image.convert("RGB").resize((224, 224)), dtype=np.float32)
    except (OSError, ValueError, SyntaxError, UnidentifiedImageError) as error:
        raise ValueError(f"Invalid or unreadable image: {path}") from error


def image_batches(
    records: Sequence[ManifestRecord], roots: Mapping[str, Path], config: ExperimentConfig
) -> Iterator[tuple[object, object]]:
    """Load only one batch at a time; pixels remain in the 0..255 input range.

    The model contains MobileNetV2 preprocessing, so applying it here too would
    scale the pixels twice. This utility does not authorize training.
    """
    import numpy as np

    config.validate()
    if (config.architecture != "MobileNetV2" or config.image_size != (224, 224)
            or not 1 <= config.batch_size <= 16 or len(records) > 720):
        raise ValueError("Preliminary resource or architecture limit exceeded")
    for start in range(0, len(records), config.batch_size):
        pixels, labels = [], []
        for record in records[start:start + config.batch_size]:
            if record.source_id not in roots:
                raise ValueError("Missing source root")
            path = protected_image_reference(roots[record.source_id], record, config)
            pixels.append(read_image(path))
            labels.append(class_index(config, record.source_id, record.original_label))
        yield np.stack(pixels), np.asarray(labels, dtype=np.int32)


def compile_preliminary_model(config: ExperimentConfig):
    """Construct an untrained, randomly initialized CPU model; no fit or download."""
    config.validate()
    if (config.architecture != "MobileNetV2" or config.image_size != (224, 224)
            or config.epochs > 3 or config.batch_size > 16
            or config.resource_limits.max_images > 720):
        raise ValueError("Preliminary resource or architecture limit exceeded")
    import tensorflow as tf

    with tf.device("/CPU:0"):
        tf.keras.utils.set_random_seed(config.seed)
        model = build_architecture("MobileNetV2", num_classes=len(config.classes))
        model.compile(optimizer=tf.keras.optimizers.Adam(),
                      loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    return model


def run_preliminary_training(*_args: object, **_kwargs: object) -> None:
    """Future authorization point: intentionally cannot be enabled by arguments."""
    raise ExperimentalStepPending(
        "Preliminary training is disabled: independent test isolation policy and "
        "a specific reviewed authorization and implementation are required."
    )


def exploratory_metadata(config: ExperimentConfig) -> dict[str, object]:
    """Build a record for future logging; do not write or invent metrics."""
    import platform
    from dataclasses import asdict
    from importlib.metadata import version

    config.validate()
    return {"classification": "exploratory_only", "config": asdict(config),
            "python": platform.python_version(), "tensorflow": version("tensorflow"),
            "keras": version("keras"), "metrics": None,
            "risks": "aHash/pHash candidates and acquisition independence unresolved"}
