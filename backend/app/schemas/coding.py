"""Public API request/response schemas for coding endpoints.

These Pydantic models define the contract between CurLi clients and the
backend. They must not contain any platform-specific field names.
"""

from pydantic import BaseModel, Field, field_validator


class CodingProfileRequest(BaseModel):
    """Request body for profile-preview endpoints."""

    username: str = Field(
        ...,
        description="The user's handle on the target platform.",
        examples=["tourist", "neal_wu"],
        min_length=1,
        max_length=64,
    )

    @field_validator("username", mode="before")
    @classmethod
    def strip_whitespace(cls, v: str) -> str:
        """Trim surrounding whitespace from the handle."""
        if isinstance(v, str):
            v = v.strip()
        return v

    @field_validator("username")
    @classmethod
    def reject_empty(cls, v: str) -> str:
        """Reject a handle that is empty after stripping."""
        if not v:
            raise ValueError("username must not be empty after stripping whitespace.")
        return v


class CodingProfileResponse(BaseModel):
    """Normalized coding profile returned by all platform preview endpoints."""

    platform: str = Field(description="Lowercase platform identifier, e.g. 'codeforces'.")
    username: str = Field(description="The user's handle on the platform.")
    display_name: str | None = Field(None, description="Human-readable display name.")
    avatar_url: str | None = Field(None, description="URL of the user's avatar.")
    rating: int | None = Field(None, description="Current competitive rating.")
    max_rating: int | None = Field(None, description="All-time peak rating.")
    rank: str | None = Field(None, description="Current rank title.")
    max_rank: str | None = Field(None, description="All-time peak rank title.")
    profile_url: str = Field(description="Canonical URL to the user's public profile.")


class ErrorResponse(BaseModel):
    """Standard error body returned on all API errors."""

    error: str = Field(description="Short machine-readable error code.")
    message: str = Field(description="Human-readable description of the error.")
