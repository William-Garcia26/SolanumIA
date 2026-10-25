"""Small, explicit pHash implementation used only by the B3C pilot.

This module deliberately has no dataset traversal: callers must provide the
individual image paths they have already selected for a bounded sample.
"""

from __future__ import annotations

from functools import lru_cache
from math import cos, pi, sqrt
from pathlib import Path

from PIL import Image, ImageOps

IMAGE_SIZE = 32
LOW_FREQUENCY_SIZE = 8


@lru_cache(maxsize=1)
def _dct_basis() -> tuple[tuple[float, ...], ...]:
    """Return the first eight rows of an orthonormal DCT-II basis."""
    return tuple(
        tuple(
            sqrt(1 / IMAGE_SIZE) if frequency == 0 else sqrt(2 / IMAGE_SIZE)
            * cos(pi * (2 * position + 1) * frequency / (2 * IMAGE_SIZE))
            for position in range(IMAGE_SIZE)
        )
        for frequency in range(LOW_FREQUENCY_SIZE)
    )


def perceptual_hash(path: Path) -> int:
    """Return a 64-bit pHash using documented, dependency-free DCT-II steps."""
    with Image.open(path) as opened:
        image = ImageOps.exif_transpose(opened).convert("L")
        image = image.resize((IMAGE_SIZE, IMAGE_SIZE), Image.Resampling.LANCZOS)
        pixels = list(image.getdata())
    rows = tuple(
        tuple(float(pixels[row * IMAGE_SIZE + column]) for column in range(IMAGE_SIZE))
        for row in range(IMAGE_SIZE)
    )
    basis = _dct_basis()
    coefficients = [
        sum(
            basis[vertical][row]
            * basis[horizontal][column]
            * rows[row][column]
            for row in range(IMAGE_SIZE)
            for column in range(IMAGE_SIZE)
        )
        for vertical in range(LOW_FREQUENCY_SIZE)
        for horizontal in range(LOW_FREQUENCY_SIZE)
    ]
    median = sorted(coefficients)[len(coefficients) // 2]
    value = 0
    for coefficient in coefficients:
        value = (value << 1) | int(coefficient > median)
    return value


def hamming_distance(first: int, second: int) -> int:
    """Return distance for two 64-bit pHash values."""
    return (first ^ second).bit_count()
