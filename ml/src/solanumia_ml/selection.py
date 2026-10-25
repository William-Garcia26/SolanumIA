"""Read-only preliminary selection safeguards; no split or training list is emitted."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from .experiment import ExperimentConfig
from .manifests import ManifestRecord
from .splitting import prepare_grouped_records
from .visual_audit import resolve_image_path


@dataclass(frozen=True)
class PreliminarySelectionReport:
    eligible_record_count: int
    exact_group_count: int
    unrepresentable_classes: tuple[tuple[str, str], ...]
    unresolved_near_duplicate_risk: str
    executable_for_training: bool
    blocking_reason: str


def assess_preliminary_selection(records: Iterable[ManifestRecord], config: ExperimentConfig) -> PreliminarySelectionReport:
    """Inspect supplied manifest rows in memory and always block execution.

    Future independent-test exclusions are not approved, so returning image IDs
    for development would risk reusing observed data as final validation.
    """
    config.validate()
    rows = tuple(records)
    mappings = {(item.source_id, item.original_label): str(item.index) for item in config.classes}
    represented = {(row.source_id, row.original_label) for row in rows}
    unknown = represented.difference(mappings)
    if unknown:
        raise ValueError(f"Unknown source-specific original labels in manifest: {sorted(unknown)}")
    grouped = prepare_grouped_records(rows, mappings)
    groups = {row.group_id for row in grouped}
    absent = tuple((item.source_id, item.original_label) for item in config.classes if (item.source_id, item.original_label) not in represented)
    return PreliminarySelectionReport(
        eligible_record_count=len(rows), exact_group_count=sum(1 for group in groups if sum(row.group_id == group for row in grouped) > 1),
        unrepresentable_classes=absent,
        unresolved_near_duplicate_risk="aHash/pHash candidates remain unresolved; they are not grouped or treated as duplicates.",
        executable_for_training=False,
        blocking_reason="B3C gates and a future-independent-test exclusion policy are not approved; no training selection is emitted.",
    )


def protected_image_reference(
    root: Path, record: ManifestRecord, config: ExperimentConfig
) -> Path:
    """Validate a local manifest reference without copying, moving, or opening it."""
    if (record.source_id, record.original_label) not in {
        (item.source_id, item.original_label) for item in config.classes
    }:
        raise ValueError("Record label is not in the experimental catalog")
    return resolve_image_path(root, record.image_path)
