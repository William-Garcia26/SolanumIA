import warnings
from io import BytesIO

from PIL import Image, ImageOps, UnidentifiedImageError


class ImageValidationError(ValueError):
    """A technical image validation failure; it says nothing about species."""

    def __init__(self, code: str):
        self.code = code
        super().__init__(code)


MAX_IMAGE_BYTES = 10 * 1024 * 1024
MAX_IMAGE_PIXELS = 20_000_000
MIN_IMAGE_DIMENSION = 32
SUPPORTED_FORMATS = frozenset({"JPEG", "PNG", "WEBP"})


def validate_image(
    image_bytes: bytes,
    *,
    max_bytes: int = MAX_IMAGE_BYTES,
    supported_formats: frozenset[str] = SUPPORTED_FORMATS,
    max_dimension: int = 20_000,
    max_pixels: int = MAX_IMAGE_PIXELS,
) -> Image.Image:
    """Verify and fully decode a bounded image, returning oriented RGB pixels.

    The returned image is independent of the upload buffer. EXIF orientation is
    applied after the complete decode and before callers resize it.
    """
    if len(image_bytes) > max_bytes:
        raise ImageValidationError("file_too_large")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(BytesIO(image_bytes)) as image:
                if image.format not in supported_formats:
                    raise ImageValidationError("unsupported_format")
                if min(image.size) < MIN_IMAGE_DIMENSION:
                    raise ImageValidationError("dimensions_too_small")
                if max(image.size) > max_dimension or image.width * image.height > max_pixels:
                    raise ImageValidationError("dimensions_too_large")
                image.verify()
            with Image.open(BytesIO(image_bytes)) as image:
                image.load()
                return ImageOps.exif_transpose(image).convert("RGB")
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

