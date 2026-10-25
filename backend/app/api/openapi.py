"""OpenAPI augmentation for contracts that are designed but not implemented.

FastAPI exposes the active routes normally. Planned operations are injected into
the document with an explicit status extension so consumers can generate types
without mistaking them for callable endpoints.
"""

from collections.abc import Iterable
from typing import Any

from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from pydantic import BaseModel

from app.schemas.accounts import (
    AuthenticationResponse,
    HistoryResponse,
    LoginRequest,
    PermissionResponse,
    RegistrationRequest,
    UserProfile,
)
from app.schemas.catalog import CatalogItem, CatalogResponse
from app.schemas.diagnosis import (
    AnalysisRequest,
    AnalysisResponse,
    CatalogReference,
    ConfidenceObservation,
    DetectorResult,
    InconclusiveResult,
    ModelIdentity,
    PhotoMetadata,
    PreliminaryFinding,
    PreliminaryResult,
    WarningOrLimitation,
)
from app.schemas.errors import (
    ErrorBody,
    ErrorResponse,
    ValidationErrorBody,
    ValidationErrorDetails,
    ValidationErrorResponse,
    ValidationIssue,
)

PLANNED = "planned"


def _response(
    model_name: str, description: str, example: dict[str, Any] | None = None
) -> dict[str, Any]:
    content: dict[str, Any] = {
        "application/json": {"schema": {"$ref": f"#/components/schemas/{model_name}"}}
    }
    if example is not None:
        content["application/json"]["example"] = example
    return {"description": description, "content": content}


def _planned_operation(operation: dict[str, Any]) -> dict[str, Any]:
    """Make the unavailable status unambiguous in every generated operation."""

    operation["x-solanumia-implementation-status"] = PLANNED
    operation["description"] = (
        "**Contrato planificado; no existe un handler registrado.** "
        "La llamada a esta ruta actualmente recibe 404. Los codigos descritos "
        "a continuacion seran aplicables solo cuando la operacion se implemente.\n\n"
        + operation["description"]
    )
    return operation


def _planned_paths(api_prefix: str) -> dict[str, Any]:
    no_scientific_result = {
        "analysis_id": "example-analysis-id",
        "photo": {"original_filename": "leaf-image.jpg", "content_type": "image/jpeg"},
        "model": None,
        "result": {"status": "inconclusive", "limitations": []},
        "warnings": [],
    }
    validation_error = {
        "error": {
            "code": "validation_error",
            "message": "La solicitud no es valida.",
            "details": {
                "issues": [{"loc": ["body", "image"], "msg": "Field required", "type": "missing"}]
            },
        }
    }
    generic_error = {
        "error": {
            "code": "request_error",
            "message": "No se pudo procesar la solicitud.",
            "details": {},
        }
    }

    return {
        f"{api_prefix}/diagnoses": {
            "post": _planned_operation(
                {
                    "tags": ["analysis"],
                    "summary": "Analiza una fotografia de hoja de tomate",
                    "description": (
                        "La entrada usa `multipart/form-data`; `image` es el archivo binario. "
                        "Los demas campos son texto; la imagen no se codifica como JSON. "
                        "Taxonomia, escala de confianza y metricas requieren un artefacto evaluado."
                    ),
                    "requestBody": {
                        "required": True,
                        "content": {
                            "multipart/form-data": {
                                "schema": {
                                    "allOf": [{"$ref": "#/components/schemas/AnalysisRequest"}],
                                    "type": "object",
                                    "required": ["image"],
                                    "properties": {
                                        "image": {
                                            "type": "string",
                                            "format": "binary",
                                            "description": "Archivo de imagen de la hoja.",
                                        }
                                    },
                                },
                                "encoding": {
                                    "image": {"contentType": "image/jpeg, image/png, image/webp"}
                                },
                                "example": {
                                    "image": "<archivo-binario>",
                                    "client_request_id": "client-correlation-id",
                                },
                            }
                        },
                    },
                    "responses": {
                        "200": _response(
                            "AnalysisResponse",
                            "Resultado preliminar o no concluyente, con trazabilidad y limites.",
                            no_scientific_result,
                        ),
                        "400": _response(
                            "ErrorResponse", "Archivo o solicitud no procesable.", generic_error
                        ),
                        "415": _response(
                            "ErrorResponse", "Tipo de archivo no admitido.", generic_error
                        ),
                        "422": _response(
                            "ValidationErrorResponse",
                            "Campos de formulario invalidos.",
                            validation_error,
                        ),
                        "503": _response(
                            "ErrorResponse", "Servicio de analisis no disponible.",
                            {"error": {"code": "analysis_unavailable", "message": (
                                "El análisis de imágenes no está disponible en este momento."
                            ), "details": {}}},
                        ),
                    },
                }
            )
        },
        f"{api_prefix}/catalog": {
            "get": _planned_operation(
                {
                    "tags": ["catalog"],
                    "summary": "Obtiene el catalogo revisado",
                    "description": (
                        "Incluye categorias despues de revisar PlantVillage, Tomato-Village "
                        "y el protocolo academico."
                    ),
                    "responses": {
                        "200": _response(
                            "CatalogResponse",
                            "Catalogo versionado; puede estar vacio antes de su aprobacion.",
                            {"catalog_version": "pending-review", "items": []},
                        ),
                        "503": _response("ErrorResponse", "Catalogo no disponible.", generic_error),
                    },
                }
            )
        },
        f"{api_prefix}/auth/register": {
            "post": _planned_operation(
                {
                    "tags": ["authorization"],
                    "summary": "Registra una cuenta",
                    "description": (
                        "Contrato de registro sujeto a la politica de identidad y privacidad."
                    ),
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/RegistrationRequest"},
                                "example": {
                                    "email": "persona@example.test",
                                    "password": "<password>",
                                },
                            }
                        },
                    },
                    "responses": {
                        "201": _response("UserProfile", "Cuenta creada."),
                        "409": _response(
                            "ErrorResponse", "Identificador ya registrado.", generic_error
                        ),
                        "422": _response(
                            "ValidationErrorResponse", "Solicitud invalida.", validation_error
                        ),
                    },
                }
            )
        },
        f"{api_prefix}/auth/login": {
            "post": _planned_operation(
                {
                    "tags": ["authorization"],
                    "summary": "Inicia una sesion",
                    "description": (
                        "Contrato de acceso sujeto a la politica de autenticacion aprobada."
                    ),
                    "requestBody": {
                        "required": True,
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/LoginRequest"},
                                "example": {
                                    "identifier": "persona@example.test",
                                    "password": "<password>",
                                },
                            }
                        },
                    },
                    "responses": {
                        "200": _response("AuthenticationResponse", "Acceso autenticado."),
                        "401": _response(
                            "ErrorResponse", "Credenciales no validas.", generic_error
                        ),
                        "422": _response(
                            "ValidationErrorResponse", "Solicitud invalida.", validation_error
                        ),
                    },
                }
            )
        },
        f"{api_prefix}/users/me/history": {
            "get": _planned_operation(
                {
                    "tags": ["authorization"],
                    "summary": "Consulta el historial propio",
                    "description": (
                        "Requiere identidad autenticada y una politica de retencion aprobada."
                    ),
                    "responses": {
                        "200": _response("HistoryResponse", "Pagina de historial del titular."),
                        "401": _response(
                            "ErrorResponse", "Autenticacion requerida.", generic_error
                        ),
                        "403": _response("ErrorResponse", "Acceso no autorizado.", generic_error),
                    },
                }
            )
        },
        f"{api_prefix}/admin/permissions/{{subject_id}}": {
            "get": _planned_operation(
                {
                    "tags": ["administration"],
                    "summary": "Consulta permisos administrativos",
                    "description": "Requiere un permiso administrativo aun no definido.",
                    "parameters": [
                        {
                            "name": "subject_id",
                            "in": "path",
                            "required": True,
                            "schema": {"type": "string"},
                            "description": "Identificador del principal consultado.",
                        }
                    ],
                    "responses": {
                        "200": _response("PermissionResponse", "Permisos aprobados del principal."),
                        "401": _response(
                            "ErrorResponse", "Autenticacion requerida.", generic_error
                        ),
                        "403": _response(
                            "ErrorResponse", "Permiso administrativo requerido.", generic_error
                        ),
                        "404": _response(
                            "ErrorResponse", "Principal no encontrado.", generic_error
                        ),
                    },
                }
            )
        },
    }


CONTRACT_MODELS: tuple[type[BaseModel], ...] = (
    AnalysisRequest,
    AnalysisResponse,
    DetectorResult,
    PhotoMetadata,
    ModelIdentity,
    CatalogReference,
    ConfidenceObservation,
    PreliminaryFinding,
    PreliminaryResult,
    InconclusiveResult,
    WarningOrLimitation,
    RegistrationRequest,
    LoginRequest,
    UserProfile,
    AuthenticationResponse,
    HistoryResponse,
    PermissionResponse,
    CatalogItem,
    CatalogResponse,
    ErrorBody,
    ErrorResponse,
    ValidationErrorBody,
    ValidationErrorDetails,
    ValidationIssue,
    ValidationErrorResponse,
)


def _add_models(schema: dict[str, Any], models: Iterable[type[BaseModel]]) -> None:
    components = schema.setdefault("components", {})
    schemas = components.setdefault("schemas", {})
    for model in models:
        generated = model.model_json_schema(ref_template="#/components/schemas/{model}")
        schemas.update(generated.pop("$defs", {}))
        schemas[model.__name__] = generated


def install_openapi_contracts(app: FastAPI, api_prefix: str) -> None:
    """Install a cached OpenAPI builder containing active and planned contracts."""

    def custom_openapi() -> dict[str, Any]:
        if app.openapi_schema:
            return app.openapi_schema

        schema = get_openapi(
            title=app.title,
            version=app.version,
            description=(
                "API de SolanumIA. Las operaciones con "
                "`x-solanumia-implementation-status: planned` son documentacion de contrato "
                "y no rutas activas."
            ),
            routes=app.routes,
        )
        _add_models(schema, CONTRACT_MODELS)
        planned = _planned_paths(api_prefix)
        analysis = planned[f"{api_prefix}/diagnoses"]["post"]
        analysis["x-solanumia-implementation-status"] = "unavailable"
        analysis["description"] = (
            "La ruta está activa únicamente para responder 503; no analiza imágenes. "
            "El contrato multipart y las respuestas 200, 400, 415 y 422 son futuros."
        )
        schema["paths"].update(planned)
        schema["tags"] = [
            {"name": "health", "description": "Operaciones activas de disponibilidad."},
            {"name": "analysis", "description": "Contrato futuro de analisis de imagenes."},
            {"name": "catalog", "description": "Contrato futuro de taxonomia revisada."},
            {"name": "authorization", "description": "Contratos futuros de cuenta y acceso."},
            {"name": "administration", "description": "Contrato futuro de permisos."},
        ]
        schema["x-solanumia-contract-status"] = {
            "active_paths": [f"{api_prefix}/health", f"{api_prefix}/diagnoses"],
            "planned_operations_are_not_registered": True,
        }
        app.openapi_schema = schema
        return schema

    app.openapi = custom_openapi
