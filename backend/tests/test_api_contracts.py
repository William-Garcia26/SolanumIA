import asyncio
import json

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.testclient import TestClient

from app.main import create_app


def test_planned_operations_and_unavailable_analysis_are_documented() -> None:
    app = create_app()
    client = TestClient(app)

    schema = client.get("/openapi.json").json()
    analysis_operation = schema["paths"]["/api/v1/diagnoses"]["post"]

    assert schema["x-solanumia-contract-status"] == {
        "active_paths": ["/api/v1/health", "/api/v1/diagnoses"],
        "planned_operations_are_not_registered": True,
    }
    assert analysis_operation["x-solanumia-implementation-status"] == "unavailable"
    assert "multipart/form-data" in analysis_operation["requestBody"]["content"]
    assert analysis_operation["requestBody"]["content"]["multipart/form-data"]["schema"][
        "required"
    ] == ["image"]
    assert "AnalysisResponse" in schema["components"]["schemas"]
    assert "CatalogResponse" in schema["components"]["schemas"]
    assert "ValidationErrorResponse" in schema["components"]["schemas"]
    assert "ValidationErrorBody" in schema["components"]["schemas"]
    planned_operations = {
        "/api/v1/catalog": "get",
        "/api/v1/auth/register": "post",
        "/api/v1/auth/login": "post",
        "/api/v1/users/me/history": "get",
        "/api/v1/admin/permissions/{subject_id}": "get",
    }
    assert all(
        schema["paths"][path][method]["x-solanumia-implementation-status"] == "planned"
        for path, method in planned_operations.items()
    )
    response = client.post("/api/v1/diagnoses", files={"image": ("leaf.jpg", b"image")})
    assert response.status_code == 503
    assert response.json() == {
        "error": {
            "code": "analysis_unavailable",
            "message": "El análisis de imágenes no está disponible en este momento.",
            "details": {},
        }
    }
    assert client.post("/api/v1/diagnoses").status_code == 503


def test_validation_error_handler_uses_the_documented_envelope() -> None:
    app = create_app()
    handler = app.exception_handlers[RequestValidationError]
    request = Request({"type": "http", "method": "GET", "path": "/test", "headers": []})
    validation_error = RequestValidationError(
        [{"type": "missing", "loc": ("query", "required_value"), "msg": "Field required"}]
    )

    response = asyncio.run(handler(request, validation_error))

    assert response.status_code == 422
    assert json.loads(response.body) == {
        "error": {
            "code": "validation_error",
            "message": "La solicitud no es valida.",
            "details": {
                "issues": [
                    {
                        "loc": ["query", "required_value"],
                        "msg": "Field required",
                        "type": "missing",
                    }
                ]
            },
        }
    }
