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
        # This route never returns a successful analysis in the current phase.
        schema["paths"][f"{api_prefix}/diagnoses"]["post"]["responses"].pop("200", None)
        schema["paths"].update(planned)
        schema["tags"] = [
            {"name": "health", "description": "Operaciones activas de disponibilidad."},
            {
                "name": "analysis",
                "description": "Validacion de imagen; analisis aun no disponible.",
            },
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
