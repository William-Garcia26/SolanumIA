"""Batch preparation primitives; real-data execution remains blocked.

The model owns MobileNetV2 preprocessing: batches contain RGB float pixels in
[0, 255], not already-normalized values. Private primitives allow synthetic
contract tests; they do not grant permission to process an inventory.
"""
import csv
import hashlib
import io
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath

from .exceptions import ExperimentalStepPending
from .experiment import class_index, first_experiment_config
from .manifests import ManifestRecord
from .preparation import PreliminaryPlan, _verified_inventory
from .reservation import State
from .selection import protected_image_reference
from .visual_audit import resolve_image_path


@dataclass(frozen=True)
class CandidateImage:
    image_id: str
    source_id: str
    original_label: str
    relative_path: str
    component_id: str
    partition: str
    authorization_status: str
    selection_version: str
    class_index: int
    path: Path


@dataclass(frozen=True)
class CandidateManifest:
    sha256: str
    selection_version: str
    records: tuple[CandidateImage, ...]


def verify_candidate_content(manifest: CandidateManifest, inventory: tuple[ManifestRecord, ...]) -> None:
    """Compare selected files with the frozen inventory, without granting approval.

    Call immediately before consuming images; this check alone cannot prevent a
    file being changed subsequently, or establish independence of acquisitions.
    """
    indexed = {}
    for row in inventory:
        key = (row.source_id, row.image_path)
        if key in indexed:
            raise ValueError("Duplicate inventory identity")
        indexed[key] = row
    hashes = {}
    for candidate in manifest.records:
        row = indexed.get((candidate.source_id, candidate.relative_path))
        if row is None or row.original_label != candidate.original_label:
            raise ValueError("Candidate identity or label does not match inventory")
        if (not isinstance(row.sha256, str) or len(row.sha256) != 64
                or any(c not in "0123456789abcdef" for c in row.sha256)):
            raise ValueError("Invalid inventory SHA-256")
        digest = hashlib.sha256()
        with candidate.path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != row.sha256:
            raise ValueError(f"Image content differs from inventory: {candidate.image_id}")
        previous = hashes.setdefault(row.sha256, (candidate.component_id, candidate.partition,
                                                   candidate.source_id, candidate.original_label))
        if previous != (candidate.component_id, candidate.partition,
                        candidate.source_id, candidate.original_label):
            raise ValueError("Exact duplicate crosses a component, partition or label")


def inspect_candidate_manifest(payload: bytes, roots: Mapping[str, Path]) -> CandidateManifest:
    """Read a candidate CSV for technical inspection; never grant authorization."""
    config = first_experiment_config()
    required = {"image_id", "source_id", "original_label", "relative_path", "component_id",
                "proposed_partition", "authorization_status", "selection_version"}
    reader = csv.DictReader(io.StringIO(payload.decode("utf-8-sig"), newline=""))
    if reader.fieldnames is None or len(reader.fieldnames) != len(set(reader.fieldnames)) or not required <= set(reader.fieldnames):
        raise ValueError("Invalid candidate manifest header")
    records, ids, versions, partitions = [], set(), set(), {}
    paths, file_ids = set(), set()
    for row in reader:
        if None in row or any(not row.get(field) or not row[field].strip() for field in required):
            raise ValueError("Incomplete candidate manifest row")
        source, relative = row["source_id"], row["relative_path"]
        if (source not in roots or row["image_id"] != f"{source}:{relative}"
                or row["image_id"] in ids):
            raise ValueError("Invalid or duplicate image identity or source")
        # Reject traversal and foreign-platform absolute paths on every platform.
        posix, windows = PurePosixPath(relative), PureWindowsPath(relative)
        if (posix.is_absolute() or windows.is_absolute() or windows.drive
                or ".." in posix.parts or ".." in windows.parts
                or "test" in {part.casefold() for part in windows.parts}):
            raise ValueError("Invalid or protected image path")
        partition = row["proposed_partition"]
        if partition not in {"desarrollo", "evaluacion_provisional"}:
            raise ValueError("Invalid partition")
        component = row["component_id"]
        if component in partitions and partitions[component] != partition:
            raise ValueError("Component crosses partitions")
        partitions[component] = partition
        index = class_index(config, source, row["original_label"])
        path = resolve_image_path(Path(roots[source]), relative)
        if not path.is_file():
            raise ValueError("Image path does not reference a file")
        stat = path.stat()
        file_id = (stat.st_dev, stat.st_ino) if stat.st_ino else None
        if path in paths or (file_id is not None and file_id in file_ids):
            raise ValueError("Duplicate physical image file")
        paths.add(path)
        if file_id is not None:
            file_ids.add(file_id)
        records.append(CandidateImage(row["image_id"], source, row["original_label"], relative,
                                      component, partition, row["authorization_status"],
                                      row["selection_version"], index, path))
        ids.add(row["image_id"])
        versions.add(row["selection_version"])
    if not records or len(versions) != 1:
        raise ValueError("Manifest requires records and one selection version")
    return CandidateManifest(hashlib.sha256(payload).hexdigest(), versions.pop(), tuple(records))


def inspect_candidate_batches(manifest: CandidateManifest, partition: str, *, batch_size: int = 4,
                              inventory: tuple[ManifestRecord, ...] | None = None):
    """Decode one partition for inspection; raw RGB is preprocessed by the model."""
    import numpy as np
    from PIL import Image, UnidentifiedImageError

    if partition not in {"desarrollo", "evaluacion_provisional"}:
        raise ValueError("Invalid partition")
    if type(batch_size) is not int or not 1 <= batch_size <= 16:
        raise ValueError("Batch size must be between 1 and 16")
    records = tuple(row for row in manifest.records if row.partition == partition)
    hashes = None
    if inventory is not None:
        hashes = {(row.source_id, row.image_path): row.sha256 for row in inventory}
        if len(hashes) != len(inventory):
            raise ValueError("Duplicate inventory identity")
    for start in range(0, len(records), batch_size):
        batch = records[start:start + batch_size]
        pixels = []
        for row in batch:
            try:
                if hashes is None:
                    source = row.path
                else:
                    content = row.path.read_bytes()
                    expected = hashes.get((row.source_id, row.relative_path))
                    if not expected or hashlib.sha256(content).hexdigest() != expected:
                        raise ValueError(f"Image content differs from inventory: {row.image_id}")
                    source = io.BytesIO(content)
                with Image.open(source) as image:
                    if image.format not in {"JPEG", "PNG"}:
                        raise ValueError("Only JPEG and PNG are supported")
                    image.load()
                    pixels.append(np.asarray(image.convert("RGB").resize((224, 224)), dtype=np.float32))
            except (OSError, SyntaxError, UnidentifiedImageError) as error:
                raise ValueError(f"Invalid image: {row.image_id}") from error
        yield np.stack(pixels), np.asarray([row.class_index for row in batch], dtype=np.int32), batch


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
