from pathlib import PurePath
from typing import Annotated

from fastapi import APIRouter, File, Form, UploadFile
from solanumia_image_validation import ImageValidationError, validate_image

from app.core.config import get_settings
from app.core.errors import AppError
from app.schemas.errors import ErrorResponse, ValidationErrorResponse

router = APIRouter()


@router.post(
    "/diagnoses",
    tags=["analysis"],
    summary="Valida una fotografía para análisis futuro",
    openapi_extra={"x-solanumia-implementation-status": "validation_only"},
    responses={
        400: {"model": ErrorResponse, "description": "Imagen inválida."},
        413: {"model": ErrorResponse, "description": "Archivo demasiado grande."},
        415: {"model": ErrorResponse, "description": "Formato, extensión o MIME incompatibles."},
        422: {"model": ValidationErrorResponse, "description": "Solicitud incompleta."},
        503: {"model": ErrorResponse, "description": "Análisis no disponible."},
        500: {"model": ErrorResponse, "description": "Error interno."},
    },
)
async def unavailable_analysis(
    image: Annotated[UploadFile, File(description="Fotografía JPEG o PNG.")],
    client_request_id: Annotated[str | None, Form()] = None,
) -> None:
    """Validate transient input; no detector or classifier is available."""
    del client_request_id
    try:
        max_bytes = get_settings().image_max_bytes
        data = await image.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise AppError("file_too_large", "La imagen supera el tamaño permitido.", 413)
        if not data:
            raise AppError("invalid_image", "La imagen está vacía o no es válida.", 400)
        suffix = PurePath(image.filename or "").suffix.lower()
        declared = (image.content_type or "").lower()
        allowed = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png"}
        if suffix not in allowed or declared != allowed[suffix]:
            raise AppError(
                "unsupported_format", "La extensión o el tipo de imagen no es válido.", 415
            )
        try:
            decoded = validate_image(
                data, max_bytes=max_bytes, supported_formats=frozenset({"JPEG", "PNG"})
            )
            decoded.close()
        except ImageValidationError as exc:
            status = 415 if exc.code == "unsupported_format" else 400
            raise AppError(
                exc.code, "La imagen no es válida o no cumple los límites.", status
            ) from exc
        # The signature is checked independently of the declared type and filename.
        if (declared == "image/jpeg" and not data.startswith(b"\xff\xd8\xff")) or (
            declared == "image/png" and not data.startswith(b"\x89PNG\r\n\x1a\n")
        ):
            raise AppError(
                "unsupported_format", "El contenido no coincide con el tipo declarado.", 415
            )
        raise AppError(
            "analysis_unavailable",
            "El análisis de imágenes no está disponible en este momento.",
            503,
        )
    finally:
        await image.close()
