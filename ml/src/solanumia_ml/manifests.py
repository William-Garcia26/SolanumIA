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


def inspect_dataset(
    root: Path,
    source: DatasetSource,
    excluded_relative_prefixes: tuple[str, ...] = (),
) -> DatasetInspection:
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

    candidates = sorted(
        (path for path in root.rglob("*") if is_image_candidate(path)),
        key=lambda p: p.as_posix(),
    )
    for path in candidates:
        relative_path = path.relative_to(root).as_posix()
        if any(
            relative_path.startswith(prefix) for prefix in excluded_relative_prefixes
        ):
            continue
        parent_path = path.parent.relative_to(root)
        original_label = (
            path.parent.name if source.label_is_leaf_folder else parent_path.as_posix()
        )
        labels.add(original_label)
        try:
            image_format, width, height, color_mode = inspect_image(path)
            if not source.tomato_only and not is_tomato_label(original_label):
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
    records: tuple[ManifestRecord, ...] | list[ManifestRecord],
    max_hamming_distance: int = 4,
    max_candidates: int | None = None,
    max_candidates_per_record: int | None = None,
    max_comparisons_per_record: int | None = None,
) -> tuple[tuple[ManifestRecord, ManifestRecord], ...]:
    """Return average-hash candidate pairs for documented human review.

    The conservative caller-selected threshold is not a decision to merge, exclude,
    or group records. A SHA-256 match is omitted because exact matches are reported
    separately by :func:`find_exact_duplicate_record_groups`.
    """
    if max_hamming_distance < 0:
        raise ValueError("Maximum Hamming distance cannot be negative")
    if max_candidates is not None and max_candidates <= 0:
        raise ValueError("Maximum candidate count must be positive")
    if max_candidates_per_record is not None and max_candidates_per_record <= 0:
        raise ValueError("Maximum candidates per record must be positive")
    if max_comparisons_per_record is not None and max_comparisons_per_record <= 0:
        raise ValueError("Maximum comparisons per record must be positive")
    candidates: list[tuple[ManifestRecord, ManifestRecord]] = []
    fingerprints = [
        (record, *_average_hash_integer(record.near_duplicate_hash))
        for record in sorted(
            records, key=lambda item: (item.source_id or "", item.image_path)
        )
        if record.near_duplicate_hash
    ]
    by_bit_count: dict[int, list[tuple[ManifestRecord, int]]] = defaultdict(list)
    for record, fingerprint, bit_count in fingerprints:
        by_bit_count[bit_count].append((record, fingerprint))

    for bit_count, values in by_bit_count.items():
        # A 64-bit aHash with a distance <= 4 must have at least one of its
        # four 16-bit chunks at Hamming distance <= 1.  This index avoids the
        # quadratic scan that becomes impractical for PlantVillage.
        if bit_count != 64 or max_hamming_distance > 4:
            candidates.extend(
                _brute_force_near_candidates(values, max_hamming_distance)
            )
            continue
        chunk_index: dict[tuple[int, int], list[tuple[ManifestRecord, int]]] = (
            defaultdict(list)
        )
        for record, fingerprint in values:
            seen: set[tuple[str, str]] = set()
            record_candidate_count = 0
            record_comparison_count = 0
            for chunk_number in range(4):
                chunk = (fingerprint >> (chunk_number * 16)) & 0xFFFF
                for bit in range(-1, 16):
                    comparable_chunk = chunk if bit == -1 else chunk ^ (1 << bit)
                    for other, other_fingerprint in chunk_index[
                        (chunk_number, comparable_chunk)
                    ]:
                        key = (other.source_id or "", other.image_path)
                        if key in seen:
                            continue
                        seen.add(key)
                        record_comparison_count += 1
                        if (
                            other.sha256 != record.sha256
                            and (fingerprint ^ other_fingerprint).bit_count()
                            <= max_hamming_distance
                        ):
                            candidates.append((other, record))
                            record_candidate_count += 1
                            if (
                                max_candidates is not None
                                and len(candidates) >= max_candidates
                            ):
                                return tuple(candidates)
                            if (
                                max_candidates_per_record is not None
                                and record_candidate_count >= max_candidates_per_record
                            ):
                                break
                        if (
                            max_comparisons_per_record is not None
                            and record_comparison_count >= max_comparisons_per_record
                        ):
                            break
                    if (
                        max_candidates_per_record is not None
                        and record_candidate_count >= max_candidates_per_record
                    ) or (
                        max_comparisons_per_record is not None
                        and record_comparison_count >= max_comparisons_per_record
                    ):
                        break
                if (
                    max_candidates_per_record is not None
                    and record_candidate_count >= max_candidates_per_record
                ) or (
                    max_comparisons_per_record is not None
                    and record_comparison_count >= max_comparisons_per_record
                ):
                    break
            for chunk_number in range(4):
                chunk = (fingerprint >> (chunk_number * 16)) & 0xFFFF
                chunk_index[(chunk_number, chunk)].append((record, fingerprint))
    return tuple(candidates)


def _brute_force_near_candidates(
    values: list[tuple[ManifestRecord, int]], max_hamming_distance: int
) -> list[tuple[ManifestRecord, ManifestRecord]]:
    candidates: list[tuple[ManifestRecord, ManifestRecord]] = []
    for index, (first, first_value) in enumerate(values):
        for second, second_value in values[index + 1 :]:
            if (
                first.sha256 != second.sha256
                and (first_value ^ second_value).bit_count() <= max_hamming_distance
            ):
                candidates.append((first, second))
    return candidates


def _average_hash_bits(value: str) -> str:
    integer, bit_count = _average_hash_integer(value)
    return format(integer, f"0{bit_count}b")


def _average_hash_integer(value: str) -> tuple[int, int]:
    try:
        _, dimensions, encoded = value.split("-", maxsplit=2)
        width, height = (int(number) for number in dimensions.split("x", maxsplit=1))
        return int(encoded, 16), width * height
    except (TypeError, ValueError) as error:
        raise ValueError(f"Invalid average hash: {value}") from error


def write_manifest(records: list[ManifestRecord], destination: Path) -> None:
    """Persist supplied records as a stable JSON list for interoperable reuse."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload: list[dict[str, Any]] = [
        asdict(record) for record in sorted(records, key=lambda item: item.image_path)
    ]
    destination.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def write_inspection_manifest(inspection: DatasetInspection, destination: Path) -> None:
    """Write a deterministic, provenance-preserving inspection manifest."""
    payload: dict[str, Any] = {
        "schema_version": 1,
        "source": asdict(inspection.source),
        "original_labels": list(inspection.original_labels),
        "discovered_folders": list(inspection.discovered_folders),
        "excluded_non_tomato_labels": list(inspection.excluded_non_tomato_labels),
        "invalid_files": [asdict(issue) for issue in inspection.invalid_files],
        "exact_duplicate_groups": [
            list(group) for group in inspection.exact_duplicate_groups
        ],
        "records": [asdict(record) for record in inspection.records],
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
