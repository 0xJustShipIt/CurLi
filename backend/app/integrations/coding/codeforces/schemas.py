"""Pydantic schemas for the raw Codeforces API response.

These models reflect the Codeforces wire format exactly.
They are used only inside the Codeforces integration layer and
must not leak into the public API or the normalized CodingProfile.

Reference: https://codeforces.com/apiHelp/objects#User
"""

from pydantic import BaseModel


class CodeforcesUser(BaseModel):
    """Subset of the Codeforces User object we care about."""

    handle: str
    firstName: str | None = None
    lastName: str | None = None
    avatar: str | None = None
    rating: int | None = None
    maxRating: int | None = None
    rank: str | None = None
    maxRank: str | None = None


class CodeforcesUserInfoResponse(BaseModel):
    """Top-level Codeforces API response for user.info."""

    status: str
    result: list[CodeforcesUser] | None = None
    comment: str | None = None
    """comment is set by Codeforces when status != 'OK'."""
