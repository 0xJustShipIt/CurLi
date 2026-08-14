"""Codeforces → CodingProfile adapter.

This module is a pure translation layer: it takes a CodeforcesUser (raw
upstream data already parsed by the client) and maps it to a CodingProfile.

Rules:
- No network calls. No side effects.
- All optional Codeforces fields are handled safely.
- Display-name fallback order: firstName+lastName → firstName → lastName → handle.
"""

from app.integrations.coding.codeforces.schemas import CodeforcesUser
from app.integrations.coding.models import CodingProfile

PLATFORM = "codeforces"


def _build_display_name(user: CodeforcesUser) -> str | None:
    """Return a human-readable display name using Codeforces optional fields."""
    first = (user.firstName or "").strip()
    last = (user.lastName or "").strip()

    if first and last:
        return f"{first} {last}"
    if first:
        return first
    if last:
        return last
    return None


def adapt(user: CodeforcesUser) -> CodingProfile:
    """Translate a raw CodeforcesUser into a normalized CodingProfile.

    Args:
        user: Validated Codeforces user object (from CodeforcesClient).

    Returns:
        A CodingProfile with all available fields populated.
    """
    return CodingProfile(
        platform=PLATFORM,
        username=user.handle,
        display_name=_build_display_name(user),
        avatar_url=user.avatar,
        rating=user.rating,
        max_rating=user.maxRating,
        rank=user.rank,
        max_rank=user.maxRank,
        profile_url=f"https://codeforces.com/profile/{user.handle}",
    )
