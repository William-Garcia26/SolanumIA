from fastapi import APIRouter

from app.core.errors import AppError

router = APIRouter()


@router.post("/diagnoses", tags=["analysis"])
def unavailable_analysis() -> None:
    """Fail closed until the detector and classifier are integrated and approved."""
    raise AppError(
        code="analysis_unavailable",
        message="El análisis de imágenes no está disponible en este momento.",
        status_code=503,
    )
