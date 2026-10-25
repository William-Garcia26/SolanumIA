from dataclasses import dataclass
from enum import StrEnum

from solanumia_image_validation import (
    MAX_IMAGE_BYTES,
    MAX_IMAGE_PIXELS,
    MIN_IMAGE_DIMENSION,
    SUPPORTED_FORMATS,
    ImageValidationError,
    validate_image,
)

__all__ = [
    "MAX_IMAGE_BYTES",
    "MAX_IMAGE_PIXELS",
    "MIN_IMAGE_DIMENSION",
    "SUPPORTED_FORMATS",
    "DetectorAvailability",
    "DetectorOutcome",
    "DetectorResult",
    "ImageValidationError",
    "ModelIdentity",
    "UnavailableTomatoLeafDetector",
    "validate_image",
]


class DetectorOutcome(StrEnum):
    TOMATO_LEAF = "TOMATO_LEAF"
    NOT_TOMATO_LEAF = "NOT_TOMATO_LEAF"
    INCONCLUSIVE = "INCONCLUSIVE"


class DetectorAvailability(StrEnum):
    AVAILABLE = "available"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class ModelIdentity:
    model_id: str
    model_version: str


@dataclass(frozen=True)
class DetectorResult:
    outcome: DetectorOutcome
    availability: DetectorAvailability
    model: ModelIdentity | None
    reason: str
    processing: tuple[str, ...]


class UnavailableTomatoLeafDetector:
    """Fail closed; no artifact loading or species inference is implemented."""

    def detect(self, image_bytes: bytes) -> DetectorResult:
        try:
            image = validate_image(image_bytes)
        except ImageValidationError as error:
            return DetectorResult(
                DetectorOutcome.INCONCLUSIVE,
                DetectorAvailability.UNAVAILABLE,
                None,
                error.code,
                ("image_validation_failed",),
            )
        image.close()
        return DetectorResult(
            DetectorOutcome.INCONCLUSIVE,
            DetectorAvailability.UNAVAILABLE,
            None,
            "detector_unavailable",
            ("image_validated", "rgb_converted"),
        )
