"""Shared error envelopes exposed at the HTTP boundary."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ErrorBody(BaseModel):
    """A safe, stable description of an API error."""

    code: str = Field(description="Machine-readable application error code.")
    message: str = Field(description="Human-readable error summary in Spanish.")
    details: dict[str, Any] = Field(
        default_factory=dict,
        description="Context safe to expose to the client; never includes secrets.",
    )


class ErrorResponse(BaseModel):
    error: ErrorBody


class ValidationIssue(BaseModel):
    """One validation issue, normalized from FastAPI/Pydantic validation output."""

    model_config = ConfigDict(populate_by_name=True)

    location: list[str | int] = Field(
        alias="loc", description="Location of the invalid value in the request."
    )
    message: str = Field(alias="msg", description="Validation message.")
    error_type: str = Field(alias="type", description="Pydantic validation error type.")


class ValidationErrorDetails(BaseModel):
    issues: list[ValidationIssue]


class ValidationErrorBody(BaseModel):
    code: Literal["validation_error"] = "validation_error"
    message: str = Field(description="Human-readable validation error summary in Spanish.")
    details: ValidationErrorDetails


class ValidationErrorResponse(BaseModel):
    """The only response shape used for HTTP 422 validation failures."""

    error: ValidationErrorBody
