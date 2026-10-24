import json
from pathlib import Path

import pytest

from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.splitting import (
    RecordKey,
    SplitAssignment,
    SplitPlanningRecord,
    load_inspection_manifest_records,
    prepare_grouped_records,
    preview_group_split,
    stratification_warnings,
    validate_split_assignments,
)


def _manifest(path: str, label: str, sha256: str | None = None) -> ManifestRecord:
    return ManifestRecord(
        path,
        "synthetic",
        label,
        source_id="synthetic-source",
        sha256=sha256,
    )


def _prepared(path: str, group: str, label: str = "healthy") -> SplitPlanningRecord:
    return SplitPlanningRecord(
        RecordKey("synthetic-source", path), label, label, group, "synthetic"
    )


def test_confirmed_exact_duplicate_group_cannot_cross_splits() -> None:
    records = prepare_grouped_records(
        [
            _manifest("a.jpg", "healthy", "same"),
            _manifest("b.jpg", "healthy", "same"),
        ],
        {("synthetic-source", "healthy"): "healthy"},
    )
    with pytest.raises(ValueError, match="crosses"):
        validate_split_assignments(
            [SplitAssignment(records[0], "train"), SplitAssignment(records[1], "test")]
        )


def test_repeated_route_cannot_cross_splits() -> None:
    item = _prepared("same.jpg", "one")
    with pytest.raises(ValueError, match="occurs in both"):
        validate_split_assignments(
            [SplitAssignment(item, "train"), SplitAssignment(item, "validation")]
        )


def test_preview_is_reproducible_for_a_fixed_seed() -> None:
    rows = [_prepared(f"{number}.jpg", f"group-{number}") for number in range(5)]
    assert preview_group_split(rows, seed=20261024) == preview_group_split(
        reversed(rows), seed=20261024
    )


def test_small_classes_report_non_viable_group_stratification() -> None:
    warnings = stratification_warnings([_prepared("small.jpg", "only-group", "rare")])
    assert (
        warnings[0].canonical_label,
        warnings[0].group_count,
        warnings[0].required_split_count,
    ) == ("rare", 1, 3)


def test_unknown_source_label_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown source label"):
        prepare_grouped_records([_manifest("a.jpg", "unknown")], {})


def test_local_inspection_manifest_is_read_without_writing_it(tmp_path: Path) -> None:
    manifest = tmp_path / "inspection.json"
    payload = {"records": [_manifest("a.jpg", "healthy").__dict__]}
    manifest.write_text(json.dumps(payload), encoding="utf-8")
    before = manifest.read_bytes()
    assert load_inspection_manifest_records(manifest)[0].image_path == "a.jpg"
    assert manifest.read_bytes() == before


def test_planning_does_not_modify_an_original_image(tmp_path: Path) -> None:
    image = tmp_path / "original.jpg"
    image.write_bytes(b"original bytes")
    before = image.read_bytes()
    prepare_grouped_records(
        [_manifest("original.jpg", "healthy")],
        {("synthetic-source", "healthy"): "healthy"},
    )
    assert image.read_bytes() == before
