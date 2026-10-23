from app.core.config import Settings
from app.schemas.health import HealthResponse


def get_health_status(_: Settings) -> HealthResponse:
    return HealthResponse(version="v1")
