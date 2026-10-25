from pathlib import Path

from PIL import Image

from solanumia_ml.phash_pilot import hamming_distance, perceptual_hash


def test_phash_is_reproducible_and_uses_64_bits(tmp_path: Path) -> None:
    path = tmp_path / "flat.png"
    Image.new("L", (40, 40), color=127).save(path)
    first = perceptual_hash(path)
    assert first == perceptual_hash(path)
    assert 0 <= first < 2**64
    assert hamming_distance(first, first) == 0
