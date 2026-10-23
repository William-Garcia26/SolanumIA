"""Planned account, access-history, and administrative permission contracts.

No authentication mechanism or credentials are implemented in this phase.
"""

from datetime import datetime

from pydantic import BaseModel, Field, SecretStr


class RegistrationRequest(BaseModel):
    email: str = Field(description="Email address supplied for a future account.")
    password: SecretStr = Field(
        description="Credential accepted only over a future secure endpoint."
    )


class LoginRequest(BaseModel):
    identifier: str = Field(description="Future account identifier, such as the registered email.")
    password: SecretStr = Field(
        description="Credential accepted only over a future secure endpoint."
    )


class UserProfile(BaseModel):
    user_id: str = Field(description="Stable account identifier.")
    email: str = Field(description="Account email address.")


class AuthenticationResponse(BaseModel):
    """Authentication result shape; token/session policy remains undecided."""

    user: UserProfile
    access_token: str | None = Field(
        default=None,
        description="Future access credential, if the approved authentication policy uses one.",
    )
    token_type: str | None = Field(
        default=None,
        description="Credential scheme, if an access token is issued.",
    )


class HistoryEntry(BaseModel):
    analysis_id: str
    created_at: datetime
    status: str = Field(
        description="Persisted analysis status; values are not fixed in this phase."
    )


class HistoryResponse(BaseModel):
    items: list[HistoryEntry]
    next_cursor: str | None = Field(default=None)


class PermissionResponse(BaseModel):
    subject_id: str = Field(description="Account or principal whose permissions are described.")
    permissions: list[str] = Field(
        description=(
            "Approved permission identifiers; the final authorization policy defines values."
        )
    )
