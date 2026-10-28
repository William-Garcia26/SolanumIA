import hashlib
from functools import lru_cache
from pathlib import PurePath
from typing import Annotated
from uuid import uuid4

from fastapi import APIRouter, File, Form, UploadFile
from solanumia_image_validation import SUPPORTED_FORMATS, ImageValidationError, validate_image

from app.core.config import get_settings
from app.core.errors import AppError
from app.ml.experimental_inference import (
    EXPERIMENTAL_CLASSIFICATION,
    INSUFFICIENT_EVIDENCE_LABELS,
    MODEL_ID,
    MODEL_VERSION,
    ExperimentalInferenceError,
    ExperimentalKerasInferenceService,
)
from app.schemas.diagnosis import (
    AnalysisResponse,
    ClassProbability,
    ConfidenceObservation,
    ModelIdentity,
    PreliminaryFinding,
    PreliminaryResult,
    WarningOrLimitation,
)
from app.schemas.errors import ErrorResponse, ValidationErrorResponse

router = APIRouter()

# Both client declarations are checked against the decoded file signature; a
# filename or MIME value alone never establishes the format.
_UPLOAD_FORMATS = {
    ".jpg": ("image/jpeg", "JPEG"),
    ".jpeg": ("image/jpeg", "JPEG"),
    ".png": ("image/png", "PNG"),
    ".webp": ("image/webp", "WEBP"),
}


def _matches_declared_format(data: bytes, image_format: str) -> bool:
    """Check inexpensive magic bytes in addition to Pillow's full decode."""
    if image_format == "JPEG":
        return data.startswith(b"\xff\xd8\xff")
    if image_format == "PNG":
        return data.startswith(b"\x89PNG\r\n\x1a\n")
    return len(data) >= 12 and data.startswith(b"RIFF") and data[8:12] == b"WEBP"


def _has_supported_image_signature(data: bytes) -> bool:
    """Distinguish a forged supported format from unrecognizable corrupt bytes."""
    return any(
        _matches_declared_format(data, image_format) for _, image_format in _UPLOAD_FORMATS.values()
    )


@lru_cache
def get_inference_service() -> ExperimentalKerasInferenceService:
    """Build lazily so the normal API process never imports TensorFlow."""
    settings = get_settings()
    if settings.experimental_model_path is None:
        raise ExperimentalInferenceError("El modelo experimental local no está configurado.")
    return ExperimentalKerasInferenceService(
        settings.experimental_model_path, settings.experimental_model_sha256
    )


@router.post(
    "/diagnoses",
    tags=["analysis"],
    summary="Realiza inferencia experimental local sobre una fotografía",
    openapi_extra={"x-solanumia-implementation-status": "experimental_local_only"},
    response_model=AnalysisResponse,
    responses={
        400: {"model": ErrorResponse, "description": "Imagen inválida."},
        413: {"model": ErrorResponse, "description": "Archivo demasiado grande."},
        415: {"model": ErrorResponse, "description": "Formato incompatible."},
        422: {"model": ValidationErrorResponse, "description": "Solicitud incompleta."},
        503: {"model": ErrorResponse, "description": "Análisis no disponible."},
        500: {"model": ErrorResponse, "description": "Error interno."},
    },
)
async def experimental_analysis(
    image: Annotated[UploadFile, File(description="Fotografía JPEG, PNG o WebP.")],
    client_request_id: Annotated[str | None, Form()] = None,
) -> AnalysisResponse:
    """Validate a transient upload and run only the configured local artifact."""
    del client_request_id
    try:
        max_bytes = get_settings().image_max_bytes
        data = await image.read(max_bytes + 1)
        if len(data) > max_bytes:
            raise AppError("file_too_large", "La imagen supera el tamaño permitido.", 413)
        if not data:
            raise AppError("invalid_image", "La imagen está vacía o no es válida.", 400)
        suffix, declared = (
            PurePath(image.filename or "").suffix.lower(),
            (image.content_type or "").lower(),
        )
        declared_format = _UPLOAD_FORMATS.get(suffix)
        if declared_format is None or declared != declared_format[0]:
            raise AppError(
                "unsupported_format", "La extensión o el tipo de imagen no es válido.", 415
            )
        # Reject a mismatched declaration before a full image decode. Pillow still
        # verifies the complete stream in the shared validator below.
        if not _matches_declared_format(
            data, declared_format[1]
        ) and _has_supported_image_signature(data):
            raise AppError(
                "unsupported_format", "El contenido no coincide con el tipo declarado.", 415
            )
        try:
            decoded = validate_image(
                data,
                max_bytes=max_bytes,
                supported_formats=SUPPORTED_FORMATS,
                max_dimension=get_settings().image_max_dimension,
                max_pixels=get_settings().image_max_pixels,
            )
            width_px, height_px = decoded.size
            decoded.close()
        except ImageValidationError as exc:
            raise AppError(
                exc.code,
                "La imagen no es válida o no cumple los límites.",
                415 if exc.code == "unsupported_format" else 400,
            ) from exc
        try:
            predictions = get_inference_service().predict(data)
        except ExperimentalInferenceError as exc:
            raise AppError("analysis_unavailable", str(exc), 503) from exc

        best = max(predictions, key=lambda item: item.confidence)
        limitations = [
            WarningOrLimitation(
                code="experimental_not_validated",
                message=(
                    "Resultado experimental preliminar; no constituye un diagnóstico agronómico "
                    "ni está validado para campo."
                ),
            )
        ]
        if best.confidence < get_settings().experimental_low_confidence_threshold:
            limitations.append(
                WarningOrLimitation(
                    code="low_confidence",
                    message=(
                        "La confianza es baja; el resultado no debe usarse para tomar decisiones."
                    ),
                )
            )
        if best.original_label in INSUFFICIENT_EVIDENCE_LABELS:
            limitations.append(
                WarningOrLimitation(
                    code="insufficient_class_evidence",
                    message=(
                        "Esta clase no cuenta con evidencia interna suficiente; el resultado es "
                        "especialmente incierto."
                    ),
                )
            )
        return AnalysisResponse(
            analysis_id=str(uuid4()),
            photo={
                "original_filename": image.filename,
                "content_type": declared,
                "size_bytes": len(data),
                "width_px": width_px,
                "height_px": height_px,
                "sha256": hashlib.sha256(data).hexdigest(),
            },
            model=ModelIdentity(
                model_id=MODEL_ID,
                model_version=MODEL_VERSION,
                classification=EXPERIMENTAL_CLASSIFICATION,
            ),
            result=PreliminaryResult(
                findings=[
                    PreliminaryFinding(
                        source_id=best.source_id,
                        model_output_label=best.original_label,
                        confidence=ConfidenceObservation(
                            value=best.confidence, scale="softmax_probability"
                        ),
                    )
                ],
                limitations=limitations,
                probabilities=[
                    ClassProbability(
                        source_id=item.source_id,
                        original_label=item.original_label,
                        probability=item.confidence,
                    )
                    for item in predictions
                ],
            ),
            warnings=limitations,
        )
    finally:
        await image.close()
