from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.openapi import install_openapi_contracts
from app.api.router import api_router
from app.core.config import get_settings
from app.core.errors import AppError, app_error_handler
from app.core.upload_limit import DiagnosisBodyLimit
from app.schemas.errors import ValidationErrorDetails, ValidationErrorResponse, ValidationIssue


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.add_middleware(DiagnosisBodyLimit, settings=settings)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Accept", "Authorization", "Content-Type", "X-Request-ID"],
    )
    app.add_exception_handler(AppError, app_error_handler)

    @app.exception_handler(RequestValidationError)
    async def validation_error_handler(_, exc: RequestValidationError) -> JSONResponse:
        issues = [
            ValidationIssue(
                loc=issue.get("loc", []),
                msg=issue.get("msg", "Invalid value"),
                type=issue.get("type", "validation_error"),
            )
            for issue in exc.errors()
        ]
        response = ValidationErrorResponse(
            error={
                "code": "validation_error",
                "message": "La solicitud no es valida.",
                "details": ValidationErrorDetails(issues=issues).model_dump(by_alias=True),
            }
        )
        return JSONResponse(
            status_code=422,
            content=response.model_dump(mode="json", by_alias=True),
        )

    @app.exception_handler(Exception)
    async def unexpected_error_handler(_, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "internal_error",
                    "message": "No se pudo procesar la solicitud.",
                    "details": {},
                }
            },
        )

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    install_openapi_contracts(app, settings.api_v1_prefix)
    return app


app = create_app()
