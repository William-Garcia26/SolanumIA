from dataclasses import replace
from pathlib import Path

import pytest

from solanumia_ml.exceptions import ExperimentalStepPending
from solanumia_ml.experiment import class_index, first_experiment_config
from solanumia_ml.manifests import ManifestRecord
from solanumia_ml.selection import (
    assess_preliminary_selection,
    protected_image_reference,
)
from solanumia_ml.training import train_experiment


def _record(path: str, label: str, sha: str | None = None) -> ManifestRecord:
    return ManifestRecord(
        image_path=path,
        source_dataset="PlantVillage",
        source_id="plantvillage-emmarex-plantdisease",
        original_label=label,
        sha256=sha,
    )


def test_first_experiment_config_is_reproducible_and_has_18_stable_indices() -> None:
    first, second = first_experiment_config(), first_experiment_config()
    assert first == second
    assert [item.index for item in first.classes] == list(range(18))
    assert class_index(first, "plantvillage-emmarex-plantdisease", "Tomato_healthy") == 9


def test_unknown_original_label_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown source-specific"):
        class_index(first_experiment_config(), "plantvillage-emmarex-plantdisease", "unknown")


def test_selection_keeps_exact_duplicate_group_and_is_not_executable() -> None:
    report = assess_preliminary_selection(
        [_record("a.jpg", "Tomato_healthy", "same"), _record("b.jpg", "Tomato_healthy", "same")],
        first_experiment_config(),
    )
    assert report.exact_group_count == 1
    assert report.executable_for_training is False
    assert "B3C" in report.blocking_reason


def test_selection_rejects_unknown_manifest_label() -> None:
    with pytest.raises(ValueError, match="Unknown source-specific"):
        assess_preliminary_selection([_record("a.jpg", "unknown")], first_experiment_config())


def test_protected_reference_cannot_escape_original_root(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="escapes"):
        protected_image_reference(tmp_path, _record("../outside.jpg", "Tomato_healthy"), first_experiment_config())


def test_invalid_parameters_and_training_are_blocked() -> None:
    with pytest.raises(ValueError, match="positive"):
        replace(first_experiment_config(), batch_size=0).validate()
    with pytest.raises(ValueError, match="cannot authorize"):
        replace(first_experiment_config(), training_authorized=True).validate()
    with pytest.raises(ExperimentalStepPending):
        train_experiment(first_experiment_config())
