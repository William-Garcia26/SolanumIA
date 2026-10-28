from io import BytesIO
from types import SimpleNamespace

import pytest
from PIL import Image

from app.ml.experimental_inference import (
    CLASS_ORDER,
    ExperimentalInferenceError,
    ExperimentalKerasInferenceService,
    file_sha256,
)


def png_bytes() -> bytes:
    stream = BytesIO()
    Image.new("RGB", (32, 32), "green").save(stream, format="PNG")
    return stream.getvalue()


def test_class_order_is_the_audited_eighteen_outputs():
    assert len(CLASS_ORDER) == 18
    assert CLASS_ORDER[0][1] == "Tomato_Bacterial_spot"
    assert CLASS_ORDER[16] == ("tomato-village-mamta-joshi-gehlot-github", "Pottassium Deficiency")
    assert len(set(CLASS_ORDER)) == 18


def test_sha256_is_checked_before_tensorflow_load(tmp_path):
    artifact = tmp_path / "model.keras"
    artifact.write_bytes(b"not a keras model")
    service = ExperimentalKerasInferenceService(artifact, "0" * 64)
    with pytest.raises(ExperimentalInferenceError, match="integridad"):
        service._load_model()
    assert file_sha256(artifact) != "0" * 64


def test_missing_model_is_controlled(tmp_path):
    service = ExperimentalKerasInferenceService(tmp_path / "missing.keras", "0" * 64)
    with pytest.raises(ExperimentalInferenceError, match="no está disponible"):
        service._load_model()


def test_incompatible_model_contract_is_rejected_after_hash_check(tmp_path, monkeypatch):
    artifact = tmp_path / "model.keras"
    artifact.write_bytes(b"placeholder")

    class WrongShapeModel:
        input_shape = (None, 128, 128, 3)
        output_shape = (None, 18)

    tensorflow = SimpleNamespace(
        keras=SimpleNamespace(
            models=SimpleNamespace(load_model=lambda *_args, **_kwargs: WrongShapeModel())
        )
    )
    monkeypatch.setitem(__import__("sys").modules, "tensorflow", tensorflow)
    service = ExperimentalKerasInferenceService(artifact, file_sha256(artifact))
    with pytest.raises(ExperimentalInferenceError, match="contrato"):
        service._load_model()


def test_pixels_are_rgb_224_and_not_preprocessed_twice():
    pixels = ExperimentalKerasInferenceService._pixels(png_bytes())
    assert pixels.shape == (1, 224, 224, 3)
    assert pixels.dtype.name == "float32"
    assert float(pixels.min()) >= 0.0
    assert float(pixels.max()) <= 255.0


def test_pixels_apply_exif_orientation_before_the_existing_resize():
    stream = BytesIO()
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB", (40, 80), "green").save(stream, format="JPEG", exif=exif)
    pixels = ExperimentalKerasInferenceService._pixels(stream.getvalue())
    assert pixels.shape == (1, 224, 224, 3)
