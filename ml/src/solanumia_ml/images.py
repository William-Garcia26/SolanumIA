import hashlib
from pathlib import Path

IMAGE_SUFFIXES = frozenset(
    {".bmp", ".gif", ".jpeg", ".jpg", ".png", ".tif", ".tiff", ".webp"}
)


def is_image_candidate(path: Path) -> bool:
    """Return whether a file has a supported image filename extension."""
    return path.is_file() and path.suffix.casefold() in IMAGE_SUFFIXES


def verify_image_readable(path: Path) -> None:
    """Validate decodeability with Pillow, without transforming the image."""
    from PIL import Image

    with Image.open(path) as image:
        image.verify()


def inspect_image(path: Path) -> tuple[str, int, int, str]:
    """Read immutable image metadata and validate that the complete file decodes."""
    from PIL import Image

    with Image.open(path) as image:
        image.load()
        if image.format is None:
            raise ValueError(f"Image format could not be determined: {path}")
        return image.format, image.width, image.height, image.mode


def sha256_file(path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Calculate a byte-level SHA-256 digest without loading the whole file."""
    digest = hashlib.sha256()
    with path.open("rb") as image_file:
        for chunk in iter(lambda: image_file.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def average_hash(path: Path, size: int = 8) -> str:
    """Return a deterministic perceptual fingerprint for later near-duplicate review.

    It is an aid for candidate discovery, not evidence that two photographs are
    duplicates. Final thresholding and review belong to the inspected protocol.
    """
    from PIL import Image

    if size <= 0:
        raise ValueError("Hash size must be positive")
    with Image.open(path) as image:
        pixels = image.convert("L").resize((size, size)).tobytes()
    mean = sum(pixels) / len(pixels)
    bits = "".join("1" if pixel >= mean else "0" for pixel in pixels)
    hex_width = (size * size + 3) // 4
    return f"ahash-{size}x{size}-" + format(int(bits, 2), f"0{hex_width}x")
