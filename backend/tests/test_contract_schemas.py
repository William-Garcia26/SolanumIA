import pytest
from pydantic import ValidationError

from app.schemas.catalog import CatalogItem, CatalogResponse
from app.schemas.diagnosis import (
    AnalysisResponse,
    DetectorOutcome,
    DetectorResult,
    InconclusiveResult,
    PhotoMetadata,
    PreliminaryResult,
)


@pytest.mark.parametrize(
    ("outcome", "message"),
    [
        ("TOMATO_LEAF", "Se identificó una hoja de tomate para análisis posterior."),
        ("NOT_TOMATO_LEAF", "La imagen no parece mostrar una hoja de tomate. "
         "Elige otra fotografía."),
        ("INCONCLUSIVE", "No se pudo reconocer la hoja. Toma otra fotografía clara y cercana."),
    ],
)
def test_detector_result_requires_identity_and_has_spanish_message(outcome, message) -> None:
    result = DetectorResult(
        outcome=DetectorOutcome(outcome), model={"model_id": "detector", "model_version": "1"}
    )
    assert result.message == message
    with pytest.raises(ValidationError):
        DetectorResult.model_validate({"outcome": outcome})


def test_detector_rejects_unknown_outcome() -> None:
    with pytest.raises(ValidationError):
        DetectorResult.model_validate({"outcome": "unknown", "model": {}})


def test_analysis_response_supports_an_inconclusive_result_without_a_model() -> None:
    response = AnalysisResponse.model_validate(
        {
            "analysis_id": "analysis-1",
            "photo": {"content_type": "image/jpeg"},
            "model": None,
            "result": {"status": "inconclusive", "limitations": []},
            "warnings": [],
        }
    )

    assert isinstance(response.result, InconclusiveResult)
    assert response.model is None


def test_analysis_response_discriminates_a_preliminary_result() -> None:
    response = AnalysisResponse.model_validate(
        {
            "analysis_id": "analysis-2",
            "photo": {},
            "model": {"model_id": "artifact-id", "model_version": "artifact-version"},
            "result": {
                "status": "preliminary",
                "findings": [{"model_output_label": "source-label"}],
                "limitations": [],
            },
        }
    )

    assert isinstance(response.result, PreliminaryResult)
    assert response.result.findings[0].confidence is None


def test_photo_metadata_rejects_negative_file_size() -> None:
    with pytest.raises(ValidationError):
        PhotoMetadata(size_bytes=-1)


def test_catalog_contract_accepts_all_defined_categories_without_class_labels() -> None:
    catalog = CatalogResponse(
        catalog_version="review-version",
        items=[
            CatalogItem(catalog_id="a", category="disease", display_name="Reviewed entry"),
            CatalogItem(catalog_id="b", category="pest", display_name="Reviewed entry"),
            CatalogItem(
                catalog_id="c",
                category="nutritional_deficiency",
                display_name="Reviewed entry",
            ),
            CatalogItem(catalog_id="d", category="healthy_leaf", display_name="Reviewed entry"),
        ],
    )

    assert [item.category for item in catalog.items] == [
        "disease",
        "pest",
        "nutritional_deficiency",
        "healthy_leaf",
    ]
