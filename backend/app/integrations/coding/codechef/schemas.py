"""Pydantic schemas for the raw CodeChef profile data.

These models reflect the data extracted from CodeChef before normalization.
They are used only inside the CodeChef integration layer and
must not leak into the public API or the normalized CodingProfile.
"""

from pydantic import BaseModel


class CodeChefRawProfile(BaseModel):
    """Raw profile data extracted from CodeChef."""

    username: str
    display_name: str | None = None
    avatar_url: str | None = None
    rating: int | None = None
    max_rating: int | None = None
    stars: int | None = None
    global_rank: int | None = None
    profile_url: str
