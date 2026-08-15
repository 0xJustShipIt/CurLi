"""Public API request/response schemas for coding endpoints.

These Pydantic models define the contract between CurLi clients and the
backend. They must not contain any platform-specific field names.
"""

from pydantic import BaseModel, Field, field_validator


class CodingProfileRequest(BaseModel):
    """Request body for profile-preview endpoints."""

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"username": "nachia"},
                {"username": "cpcs"},
                {"username": "Benq"},
                {"username": "tourist"},
            ]
        }
    }

    username: str = Field(
        ...,
        description=(
            "The user's handle on the target platform. "
            "Surrounding whitespace is stripped automatically."
        ),
        examples=["nachia", "cpcs", "Benq", "tourist"],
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
    """Normalized coding profile — same shape for every platform.

    CurLi maps every platform's unique field names into this common schema.
    Your frontend only ever needs to handle one model.
    """

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "platform": "codeforces",
                    "username": "Benq",
                    "display_name": "Benjamin Qi",
                    "avatar_url": "https://userpic.codeforces.org/312472/avatar/5716ac69aea8159a.jpg",
                    "rating": 3857,
                    "max_rating": 3857,
                    "rank": "legendary grandmaster",
                    "max_rank": "legendary grandmaster",
                    "profile_url": "https://codeforces.com/profile/Benq",
                }
            ]
        }
    }

    platform: str = Field(
        description="Lowercase platform identifier.",
        examples=["codeforces", "codechef", "leetcode"],
    )
    username: str = Field(
        description="The user's handle on the platform.",
        examples=["Benq"],
    )
    display_name: str | None = Field(
        None,
        description="Human-readable full name when publicly available.",
        examples=["Benjamin Qi"],
    )
    avatar_url: str | None = Field(
        None,
        description="URL to the user's profile picture.",
    )
    rating: int | None = Field(
        None,
        description="Current competitive rating (platform-specific scale).",
        examples=[3857],
    )
    max_rating: int | None = Field(
        None,
        description="All-time peak rating.",
        examples=[3857],
    )
    rank: str | None = Field(
        None,
        description="Current rank title assigned by the platform.",
        examples=["legendary grandmaster", "grandmaster", "master"],
    )
    max_rank: str | None = Field(
        None,
        description="All-time peak rank title.",
        examples=["legendary grandmaster"],
    )
    profile_url: str = Field(
        description="Canonical URL to the user's public profile page.",
        examples=["https://codeforces.com/profile/Benq"],
    )


class ErrorResponse(BaseModel):
    """Standard error response body.

    All CurLi API errors return this shape — never raw stack traces.
    """

    model_config = {
        "json_schema_extra": {
            "examples": [
                {"error": "user_not_found", "message": "User 'xyz' not found on Codeforces."},
                {"error": "upstream_error", "message": "Codeforces is currently unavailable."},
                {"error": "upstream_timeout", "message": "Request to Codeforces timed out."},
            ]
        }
    }

    error: str = Field(
        description="Short machine-readable error code.",
        examples=["user_not_found", "upstream_error", "upstream_timeout", "bad_request"],
    )
    message: str = Field(
        description="Human-readable explanation of what went wrong.",
        examples=["User 'xyz' not found on Codeforces."],
    )
