import json
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

from .datasets import DatasetSource, is_tomato_label
from .images import average_hash, inspect_image, is_image_candidate, sha256_file


@dataclass(frozen=True)
class ManifestRecord:
    image_path: str
    source_dataset: str
    original_label: str
    group_id: str | None = None
    source_id: str | None = None
    image_format: str | None = None
    width: int | None = None
    height: int | None = None
    color_mode: str | None = None
    sha256: str | None = None
    near_duplicate_hash: str | None = None


@dataclass(frozen=True)
class InspectionIssue:
    image_path: str
    issue: str


@dataclass(frozen=True)
class DatasetInspection:
    """Results of a read-only inspection of one local dataset root."""

    source: DatasetSource
    records: tuple[ManifestRecord, ...]
    original_labels: tuple[str, ...]
    discovered_folders: tuple[str, ...]
    excluded_non_tomato_labels: tuple[str, ...]
    invalid_files: tuple[InspectionIssue, ...]
    exact_duplicate_groups: tuple[tuple[str, ...], ...]


def inspect_dataset(root: Path, source: DatasetSource) -> DatasetInspection:
    """Inventory tomato images under ``root`` without modifying source files.

    Labels are the exact relative parent paths supplied by the dataset. A candidate
    is retained only when at least one label-path token is ``tomato`` or ``tomate``.
    Files with image extensions that Pillow cannot fully decode are reported, never
    silently skipped. The returned ordering is independent of filesystem ordering.
    """
    if not root.is_dir():
        raise FileNotFoundError(f"Dataset root does not exist: {root}")

    records: list[ManifestRecord] = []
    invalid_files: list[InspectionIssue] = []
    labels: set[str] = set()
    folders = {
        folder.relative_to(root).as_posix()
        for folder in root.rglob("*")
        if folder.is_dir()
    }
    excluded: set[str] = set()

    candidates = sorted((path for path in root.rglob("*") if is_image_candidate(path)), key=lambda p: p.as_posix())
    for path in candidates:
        relative_path = path.relative_to(root).as_posix()
        original_label = path.parent.relative_to(root).as_posix()
        labels.add(original_label)
        try:
            image_format, width, height, color_mode = inspect_image(path)
            if not is_tomato_label(original_label):
                excluded.add(original_label)
                continue
            records.append(
                ManifestRecord(
                    image_path=relative_path,
                    source_dataset=source.name,
                    source_id=source.source_id,
                    original_label=original_label,
                    image_format=image_format,
                    width=width,
                    height=height,
                    color_mode=color_mode,
                    sha256=sha256_file(path),
                    near_duplicate_hash=average_hash(path),
                )
            )
        except (OSError, ValueError, SyntaxError) as error:
            invalid_files.append(InspectionIssue(relative_path, str(error)))

    ordered_records = tuple(sorted(records, key=lambda item: item.image_path))
    duplicate_groups = tuple(
        tuple(record.image_path for record in group)
        for group in find_exact_duplicate_record_groups(ordered_records)
    )
    return DatasetInspection(
        source=source,
        records=ordered_records,
        original_labels=tuple(sorted(labels)),
        discovered_folders=tuple(sorted(folders)),
        excluded_non_tomato_labels=tuple(sorted(excluded)),
        invalid_files=tuple(sorted(invalid_files, key=lambda item: item.image_path)),
        exact_duplicate_groups=duplicate_groups,
    )


def find_exact_duplicate_record_groups(
    records: tuple[ManifestRecord, ...] | list[ManifestRecord],
) -> tuple[tuple[ManifestRecord, ...], ...]:
    """Find byte-identical images, including when records come from multiple sources."""
    by_hash: dict[str, list[ManifestRecord]] = defaultdict(list)
    for record in records:
        if record.sha256:
            by_hash[record.sha256].append(record)
    return tuple(
        tuple(sorted(group, key=lambda item: (item.source_id or "", item.image_path)))
        for _, group in sorted(by_hash.items())
        if len(group) > 1
    )


def find_near_duplicate_candidates(
    records: tuple[ManifestRecord, ...] | list[ManifestRecord], max_hamming_distance: int = 4
) -> tuple[tuple[ManifestRecord, ManifestRecord], ...]:
    """Return average-hash candidate pairs for documented human review.

    The conservative caller-selected threshold is not a decision to merge, exclude,
    or group records. A SHA-256 match is omitted because exact matches are reported
    separately by :func:`find_exact_duplicate_record_groups`.
    """
    if max_hamming_distance < 0:
        raise ValueError("Maximum Hamming distance cannot be negative")
    candidates: list[tuple[ManifestRecord, ManifestRecord]] = []
    ordered = sorted(records, key=lambda item: (item.source_id or "", item.image_path))
    for index, first in enumerate(ordered):
        if not first.near_duplicate_hash:
            continue
        first_bits = _average_hash_bits(first.near_duplicate_hash)
        for second in ordered[index + 1 :]:
            if not second.near_duplicate_hash or first.sha256 == second.sha256:
                continue
            second_bits = _average_hash_bits(second.near_duplicate_hash)
            if len(first_bits) == len(second_bits) and sum(a != b for a, b in zip(first_bits, second_bits)) <= max_hamming_distance:
                candidates.append((first, second))
    return tuple(candidates)


def _average_hash_bits(value: str) -> str:
    try:
        _, dimensions, encoded = value.split("-", maxsplit=2)
        width, height = (int(number) for number in dimensions.split("x", maxsplit=1))
        return format(int(encoded, 16), f"0{width * height}b")
    except (TypeError, ValueError) as error:
        raise ValueError(f"Invalid average hash: {value}") from error


def write_manifest(records: list[ManifestRecord], destination: Path) -> None:
    """Persist supplied records as a stable JSON list for interoperable reuse."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload: list[dict[str, Any]] = [asdict(record) for record in sorted(records, key=lambda item: item.image_path)]
    destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def write_inspection_manifest(inspection: DatasetInspection, destination: Path) -> None:
    """Write a deterministic, provenance-preserving inspection manifest."""
    payload: dict[str, Any] = {
        "schema_version": 1,
        "source": asdict(inspection.source),
        "original_labels": list(inspection.original_labels),
        "discovered_folders": list(inspection.discovered_folders),
        "excluded_non_tomato_labels": list(inspection.excluded_non_tomato_labels),
        "invalid_files": [asdict(issue) for issue in inspection.invalid_files],
        "exact_duplicate_groups": [list(group) for group in inspection.exact_duplicate_groups],
        "records": [asdict(record) for record in inspection.records],
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
