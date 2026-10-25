import warnings
from dataclasses import dataclass
from enum import StrEnum
from io import BytesIO

from PIL import Image, UnidentifiedImageError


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


class ImageValidationError(ValueError):
    """A technical image validation failure; it says nothing about species."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
MIN_IMAGE_DIMENSION = 32
SUPPORTED_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})


def validate_image(image_bytes: bytes) -> Image.Image:
    """Verify and fully decode a bounded image, returning an independent RGB image."""
    if len(image_bytes) > MAX_IMAGE_BYTES:
        raise ImageValidationError("file_too_large")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(image_bytes)) as image:
                if image.format not in SUPPORTED_FORMATS:
                    raise ImageValidationError("unsupported_format")
                if min(image.size) < MIN_IMAGE_DIMENSION:
                    raise ImageValidationError("dimensions_too_small")
                if image.width * image.height > MAX_IMAGE_PIXELS:
                    raise ImageValidationError("dimensions_too_large")
                image.verify()
            with Image.open(BytesIO(image_bytes)) as image:
                image.load()
                return image.convert("RGB")
    except ImageValidationError:
        raise
    except (
        UnidentifiedImageError,
        OSError,
        ValueError,
        SyntaxError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
    ) as error:
        raise ImageValidationError("invalid_image") from error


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
