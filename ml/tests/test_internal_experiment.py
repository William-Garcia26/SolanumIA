import sys
from pathlib import Path

import pytest

from solanumia_ml.image_batches import CandidateImage

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from train_internal_experiment import split_development


def test_group_split_is_reproducible_and_excludes_reserved():
    rows = tuple(CandidateImage(f"{i}-{j}", "source", "label", "x", f"{i}-{j}",
                                "desarrollo", "x", "v", i, Path("x"))
                 for i in range(18) for j in range(5))
    train, valid = split_development(rows)
    assert split_development(rows) == (train, valid)
    assert len(train) == 72 and len(valid) == 18
    assert {r.class_index for r in valid} == set(range(18))
    assert {r.component_id for r in train}.isdisjoint(r.component_id for r in valid)
    protected = CandidateImage("x", "source", "label", "x", "x", "evaluacion_provisional", "x", "v", 0, Path("x"))
    with pytest.raises(ValueError, match="Only development"):
        split_development((*rows, protected))
