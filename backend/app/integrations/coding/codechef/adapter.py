"""CodeChef → CodingProfile adapter.

This module is a pure translation layer: it takes a CodeChefRawProfile
(from CodeChefClient) and maps it into a normalized CodingProfile.

Rules:
- No network calls. No side effects.
- Missing or unrated fields map to None (never 0).
- Rank is mapped to CodeChef star tier (e.g. "7 Star").
"""

from app.integrations.coding.codechef.schemas import CodeChefRawProfile
from app.integrations.coding.models import CodingProfile

PLATFORM = "codechef"


def adapt(raw: CodeChefRawProfile) -> CodingProfile:
    """Translate raw CodeChef profile data into a normalized CodingProfile.

    Args:
        raw: Validated CodeChef raw profile from CodeChefClient.

    Returns:
        A normalized CodingProfile with available fields.
    """
    # Display name cleanup
    display_name = None
    if raw.display_name:
        cleaned = raw.display_name.strip()
        if cleaned:
            display_name = cleaned

    # Rank is the star tier (e.g. "7 Star", "4 Star") or None if unrated
    rank = f"{raw.stars} Star" if raw.stars is not None else None

    # Peak star tier is not tracked on CodeChef public profile page
    max_rank = None

    return CodingProfile(
        platform=PLATFORM,
        username=raw.username,
        display_name=display_name,
        avatar_url=raw.avatar_url,
        rating=raw.rating,
        max_rating=raw.max_rating,
        rank=rank,
        max_rank=max_rank,
        profile_url=raw.profile_url,
    )
