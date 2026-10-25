import json
from collections import Counter
from pathlib import Path

import pytest

from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.splitting import (
    RecordKey,
    SplitAssignment,
    SplitPlanningRecord,
    audit_grouping_risk,
    confirmed_groups_from_decisions,
    load_inspection_manifest_records,
    prepare_grouped_records,
    preview_group_split,
    simulate_group_split,
    stratification_warnings,
    validate_split_assignments,
)
from solanumia_ml.visual_audit import AuditCandidate, ImageReference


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


def _candidate() -> AuditCandidate:
    return AuditCandidate(
        ImageReference("synthetic-source", "a.jpg", "healthy"),
        ImageReference("synthetic-source", "b.jpg", "healthy"),
        1,
        "misma_fuente",
    )


def test_validated_human_related_photos_are_grouped_but_pending_and_different_are_not() -> None:
    candidate = _candidate()
    payload = {"schema_version": 1, "decisions": [{
        "candidate_id": candidate.candidate_id,
        "first_id": candidate.first.stable_id,
        "second_id": candidate.second.stable_id,
        "decision": "fotografias_relacionadas",
    }]}
    confirmed = confirmed_groups_from_decisions(payload, [candidate])
    records = prepare_grouped_records(
        [_manifest("a.jpg", "healthy"), _manifest("b.jpg", "healthy")],
        {("synthetic-source", "healthy"): "healthy"}, confirmed,
    )
    assert records[0].group_id == records[1].group_id
    for decision in ("pendiente_de_revision", "fotografias_diferentes"):
        payload["decisions"][0]["decision"] = decision
        assert confirmed_groups_from_decisions(payload, [candidate]) == {}


def test_unvalidated_human_reference_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown"):
        confirmed_groups_from_decisions(
            {"schema_version": 1, "decisions": [{
                "candidate_id": "unknown", "first_id": "one:a.jpg", "second_id": "one:b.jpg",
                "decision": "duplicado_confirmado",
            }]},
            [],
        )


def test_confirmed_group_reference_not_in_manifest_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown manifest"):
        prepare_grouped_records(
            [_manifest("a.jpg", "healthy")],
            {("synthetic-source", "healthy"): "healthy"},
            {RecordKey("synthetic-source", "missing.jpg"): "plant-session-1"},
        )


def test_simulation_is_reproducible_indivisible_and_reports_conflicts() -> None:
    rows = [
        _prepared("a.jpg", "duplicate", "healthy"),
        _prepared("b.jpg", "duplicate", "diseased"),
        _prepared("c.jpg", "alone", "healthy"),
        _prepared("d.jpg", "third", "healthy"),
    ]
    first = simulate_group_split(rows, ratios={"train": 0.5, "validation": 0.25, "test": 0.25}, seed=7)
    second = simulate_group_split(reversed(rows), ratios={"train": 0.5, "validation": 0.25, "test": 0.25}, seed=7)
    assert first == second
    assert first.conflicting_group_ids == ("duplicate",)
    duplicate_splits = {item.split for item in first.assignments if item.record.group_id == "duplicate"}
    assert len(duplicate_splits) == 1
    validate_split_assignments(first.assignments)


def test_simulation_honors_requested_ratios_for_many_indivisible_records() -> None:
    rows = [_prepared(f"{number}.jpg", f"group-{number}") for number in range(100)]
    simulation = simulate_group_split(
        rows,
        ratios={"train": 0.70, "validation": 0.15, "test": 0.15},
        seed=20261024,
    )
    assert Counter(item.split for item in simulation.assignments) == {
        "train": 70,
        "validation": 15,
        "test": 15,
    }


def test_risk_audit_reports_exact_pending_minority_coverage_and_conflicts() -> None:
    raw = [_manifest("a.jpg", "healthy", "same"), _manifest("b.jpg", "healthy", "same")]
    prepared = [
        _prepared("a.jpg", "joined", "healthy"),
        _prepared("b.jpg", "joined", "diseased"),
    ]
    audit = audit_grouping_risk(
        raw, prepared,
        [{"decision": "pendiente_de_revision"}, {"decision": "fotografias_relacionadas"}],
        minimum_examples=2, minimum_sources=2,
    )
    assert audit.exact_group_count == 1
    assert audit.accepted_human_relation_count == 1
    assert audit.pending_candidate_count == 1
    assert audit.minority_labels == ("diseased", "healthy")
    assert audit.insufficient_source_coverage == ("diseased", "healthy")
    assert audit.conflicting_group_ids == ("joined",)


def test_risk_audit_counts_unreviewed_candidates_as_pending() -> None:
    audit = audit_grouping_risk(
        [_manifest("a.jpg", "healthy")],
        [_prepared("a.jpg", "one")],
        candidates=[_candidate()],
    )
    assert audit.pending_candidate_count == 1
