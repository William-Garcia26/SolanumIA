from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.schemas.health import HealthResponse
from app.services.health import get_health_status

router = APIRouter()
SettingsDependency = Annotated[Settings, Depends(get_settings)]


@router.get("/health", response_model=HealthResponse, summary="Comprueba disponibilidad de la API")
def health(settings: SettingsDependency) -> HealthResponse:
    """Health is intentionally independent from database and model availability."""
    return get_health_status(settings)
