from io import BytesIO

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.core.config import get_settings
from app.main import create_app
from app.ml.ports import InferencePrediction


def image_bytes(fmt="PNG", mode="RGB", size=(32, 32)):
    stream = BytesIO()
    with Image.new(mode, size) as image:
        image.save(stream, format=fmt)
    return stream.getvalue()


@pytest.mark.parametrize(
    "name,mime,fmt,mode",
    [
        ("photo.jpg", "image/jpeg", "JPEG", "RGB"),
        ("photo.jpg", "image/jpeg", "JPEG", "L"),
        ("photo.png", "image/png", "PNG", "RGB"),
        ("photo.png", "image/png", "PNG", "RGBA"),
        ("photo.webp", "image/webp", "WEBP", "RGBA"),
    ],
)
def test_valid_images_fail_closed(name, mime, fmt, mode, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses",
        files={"image": (name, image_bytes(fmt, mode), mime)},
        data={"client_request_id": "camera-123"},
    )
    assert response.status_code == 503
    assert response.json()["error"]["code"] == "analysis_unavailable"
    assert list(tmp_path.iterdir()) == []


def test_valid_image_returns_experimental_probabilities_without_persistence(tmp_path, monkeypatch):
    from app.api.v1.routes import diagnoses

    class StubInference:
        def predict(self, _data):
            return tuple(
                InferencePrediction(
                    "source",
                    "Pottassium Deficiency" if index == 0 else f"label-{index}",
                    0.5 if index == 0 else 0.5 / 17,
                )
                for index in range(18)
            )

    diagnoses.get_inference_service.cache_clear()
    monkeypatch.setattr(diagnoses, "get_inference_service", lambda: StubInference())
    monkeypatch.chdir(tmp_path)
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses", files={"image": ("leaf.png", image_bytes(), "image/png")}
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["model"]["classification"] == "EXPERIMENTAL_NO_VALIDADO"
    assert len(payload["result"]["probabilities"]) == 18
    assert payload["result"]["findings"][0]["confidence"]["scale"] == "softmax_probability"
    assert {"experimental_not_validated", "low_confidence", "insufficient_class_evidence"} <= {
        item["code"] for item in payload["warnings"]
    }
    assert list(tmp_path.iterdir()) == []


def test_oriented_dimensions_are_reported_after_validation(monkeypatch):
    from app.api.v1.routes import diagnoses

    class StubInference:
        def predict(self, _data):
            return tuple(
                InferencePrediction("source", f"label-{index}", 1 / 18) for index in range(18)
            )

    exif = Image.Exif()
    exif[274] = 6  # Camera orientation: rotate 90 degrees clockwise.
    stream = BytesIO()
    Image.new("RGB", (40, 80), "green").save(stream, format="JPEG", exif=exif)
    monkeypatch.setattr(diagnoses, "get_inference_service", lambda: StubInference())
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses", files={"image": ("camera.jpg", stream.getvalue(), "image/jpeg")}
    )
    assert response.status_code == 200
    assert response.json()["photo"]["width_px"] == 80
    assert response.json()["photo"]["height_px"] == 40


@pytest.mark.parametrize(
    "name,mime,data,status",
    [
        ("x.png", "image/png", b"", 400),
        ("x.png", "text/plain", image_bytes(), 415),
        ("x.jpg", "image/png", image_bytes(), 415),
        ("x.png", "image/png", b"not an image", 400),
        ("x.png", "image/png", image_bytes()[:40], 400),
        ("x.png", "image/png", image_bytes("JPEG"), 415),
        ("x.png", "image/png", image_bytes(size=(31, 32)), 400),
        ("x.jpg", "image/jpeg", image_bytes(), 415),
    ],
)
def test_invalid_images(name, mime, data, status):
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses", files={"image": (name, data, mime)}
    )
    assert response.status_code == status
    assert set(response.json()["error"]) == {"code", "message", "details"}


def test_too_large(monkeypatch):
    monkeypatch.setattr(get_settings(), "image_max_bytes", 10)
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses", files={"image": ("x.png", image_bytes(), "image/png")}
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "file_too_large"


def test_missing_file():
    response = TestClient(create_app()).post("/api/v1/diagnoses")
    assert response.status_code == 422
    assert response.json()["error"]["details"]["issues"][0]["loc"] == ["body", "image"]


def test_dimensions_too_large():
    data = image_bytes(size=(20001, 32))
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses", files={"image": ("x.png", data, "image/png")}
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "dimensions_too_large"


def test_configured_pixel_limit_rejects_before_inference(monkeypatch):
    monkeypatch.setattr(get_settings(), "image_max_pixels", 1_000)
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses", files={"image": ("x.png", image_bytes(size=(32, 32)), "image/png")}
    )
    assert response.status_code == 400
    assert response.json()["error"]["code"] == "dimensions_too_large"


def test_unexpected_error_is_controlled(monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError("private path or secret")

    monkeypatch.setattr("app.api.v1.routes.diagnoses.validate_image", fail)
    response = TestClient(create_app(), raise_server_exceptions=False).post(
        "/api/v1/diagnoses", files={"image": ("x.png", image_bytes(), "image/png")}
    )
    assert response.status_code == 500
    assert response.json()["error"]["code"] == "internal_error"
    assert "private" not in response.text


def test_image_max_bytes_from_environment(monkeypatch):
    from app.core.config import Settings

    monkeypatch.setenv("IMAGE_MAX_BYTES", "64")
    assert Settings(_env_file=None).image_max_bytes == 64


def test_shared_validator_contract():
    from solanumia_image_validation import validate_image as shared_validate
    from solanumia_ml.detector import validate_image as detector_validate

    assert shared_validate is detector_validate
    with shared_validate(image_bytes(mode="RGBA")) as decoded:
        assert decoded.mode == "RGB"


def test_stream_limit_without_content_length(monkeypatch):
    import asyncio

    import starlette.formparsers as formparsers

    from app.core.upload_limit import MULTIPART_OVERHEAD_BYTES

    opened = []
    original_spool = formparsers.SpooledTemporaryFile

    def track_spool(*args, **kwargs):
        file = original_spool(*args, **kwargs)
        opened.append(file)
        return file

    monkeypatch.setattr(formparsers, "SpooledTemporaryFile", track_spool)
    settings = get_settings()
    monkeypatch.setattr(settings, "image_max_bytes", 128)
    app = create_app()
    chunks = [
        b'--boundary\r\nContent-Disposition: form-data; name="image"; '
        b'filename="x.png"\r\nContent-Type: image/png\r\n\r\n' + b"x" * 1024,
        b"y" * MULTIPART_OVERHEAD_BYTES,
    ]
    messages = []

    async def receive():
        return {"type": "http.request", "body": chunks.pop(0), "more_body": True}

    async def send(message):
        messages.append(message)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        "path": "/api/v1/diagnoses",
        "raw_path": b"/api/v1/diagnoses",
        "query_string": b"",
        "headers": [(b"content-type", b"multipart/form-data; boundary=boundary")],
        "client": ("test", 1),
        "server": ("test", 80),
    }
    asyncio.run(app(scope, receive, send))
    assert messages[0]["status"] == 413
    assert b"request_too_large" in messages[1]["body"]
    assert opened and all(file.closed for file in opened)


def test_body_limit_does_not_affect_other_routes(monkeypatch):
    monkeypatch.setattr(get_settings(), "image_max_bytes", 1)
    response = TestClient(create_app()).post("/api/v1/health", content=b"x" * 70000)
    assert response.status_code == 405


def test_whole_body_limit(monkeypatch):
    from app.core.upload_limit import MULTIPART_OVERHEAD_BYTES

    monkeypatch.setattr(get_settings(), "image_max_bytes", 128)
    response = TestClient(create_app()).post(
        "/api/v1/diagnoses",
        files={"image": ("x.png", b"x" * (MULTIPART_OVERHEAD_BYTES + 129), "image/png")},
    )
    assert response.status_code == 413
    assert response.json()["error"]["code"] == "request_too_large"


def test_isolated_lightweight_import_without_tensorflow():
    import subprocess
    import sys
    import sysconfig
    from pathlib import Path

    root = Path(__file__).resolve().parents[2]
    paths = [str(root / "ml/lightweight/src"), str(root / "ml/src"), sysconfig.get_path("purelib")]
    code = (
        "import sys; "
        f"sys.path.extend({paths!r}); "
        "import solanumia_image_validation as light, solanumia_ml.detector as detector; "
        "assert light.validate_image is detector.validate_image; "
        "assert light.__name__ != detector.__package__; "
        "assert 'tensorflow' not in sys.modules"
    )
    subprocess.run([sys.executable, "-I", "-S", "-c", code], check=True)
