"""Provider-independent coding profile model.

This model is the canonical representation of a user's coding profile
within CurLi. It must not reference any platform-specific field names.
"""

from pydantic import BaseModel


class CodingProfile(BaseModel):
    """Normalized coding profile, independent of any upstream platform."""

    platform: str
    """Lowercase platform identifier, e.g. 'codeforces'."""

    username: str
    """The user's handle/username on the platform."""

    display_name: str | None = None
    """Human-readable display name when available."""

    avatar_url: str | None = None
    """URL of the user's avatar image."""

    rating: int | None = None
    """Current competitive rating."""

    max_rating: int | None = None
    """All-time peak rating."""

    rank: str | None = None
    """Current rank title (e.g. 'grandmaster')."""

    max_rank: str | None = None
    """All-time peak rank title."""

    profile_url: str
    """Canonical URL to the user's public profile on the platform."""
