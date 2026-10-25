from dataclasses import asdict

import pytest
from pydantic import ValidationError
from solanumia_ml.detector import UnavailableTomatoLeafDetector

from app.schemas.diagnosis import DetectorResult


def test_ml_result_matches_backend_contract():
    result = DetectorResult.model_validate(asdict(UnavailableTomatoLeafDetector().detect(b"bad")))
    assert result.outcome == "INCONCLUSIVE"
    assert result.availability == "unavailable"
    assert result.model is None
    assert result.reason == "invalid_image"


@pytest.mark.parametrize("outcome", ["TOMATO_LEAF", "NOT_TOMATO_LEAF"])
def test_unavailable_contract_rejects_species_predictions(outcome):
    with pytest.raises(ValidationError):
        DetectorResult.model_validate(
            {
                "outcome": outcome,
                "availability": "unavailable",
                "model": None,
                "reason": "detector_unavailable",
            }
        )
