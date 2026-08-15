"""CodeChef → CodingProfile adapter.

This module is a pure translation layer: it takes a CodeChefRawProfile
(from CodeChefClient) and maps it into a normalized CodingProfile.

Rules:
- No network calls. No side effects.
- Missing or unrated fields map to None (never 0).
- Rank mapped to CodeChef star titles (e.g. '7 Star').
"""

from app.integrations.coding.codechef.schemas import CodeChefRawProfile
from app.integrations.coding.models import CodingProfile

PLATFORM = "codechef"


def _rating_to_star_rank(rating: int | None) -> str | None:
    """Calculate CodeChef star tier from rating."""
    if rating is None or rating <= 0:
        return None
    if rating >= 2500:
        return "7 Star"
    if rating >= 2200:
        return "6 Star"
    if rating >= 2000:
        return "5 Star"
    if rating >= 1800:
        return "4 Star"
    if rating >= 1600:
        return "3 Star"
    if rating >= 1400:
        return "2 Star"
    return "1 Star"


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

    # Current star rank
    rank = None
    if raw.stars and raw.stars > 0:
        rank = f"{raw.stars} Star"
    elif raw.rating:
        rank = _rating_to_star_rank(raw.rating)

    # Max star rank
    max_rank = None
    if raw.max_rating:
        max_rank = _rating_to_star_rank(raw.max_rating)
    elif rank:
        max_rank = rank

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
