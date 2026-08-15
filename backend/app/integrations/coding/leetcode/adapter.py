"""LeetCode → CodingProfile adapter.

This module is a pure translation layer: it takes raw LeetCodeData
(from LeetCodeClient) and maps it into a normalized CodingProfile.

Rules:
- No network calls. No side effects.
- Missing or unrated fields map to None (never 0).
- Peak rating computed from attended contest history when available.
"""

from app.integrations.coding.leetcode.schemas import LeetCodeData
from app.integrations.coding.models import CodingProfile

PLATFORM = "leetcode"


def adapt(data: LeetCodeData) -> CodingProfile:
    """Translate raw LeetCodeData into a normalized CodingProfile.

    Args:
        data: Validated LeetCode data object containing matchedUser and contest info.

    Returns:
        A CodingProfile with all available fields populated.
    """
    if data.matchedUser is None:
        raise ValueError("matchedUser cannot be None when adapting LeetCode data.")

    user = data.matchedUser
    profile = user.profile
    contest = data.userContestRanking
    history = data.userContestRankingHistory or []

    # Display name
    display_name = None
    if profile and profile.realName:
        cleaned = profile.realName.strip()
        if cleaned:
            display_name = cleaned

    # Avatar
    avatar_url = profile.userAvatar if profile and profile.userAvatar else None

    # Rating (current contest rating)
    rating = None
    if contest and contest.rating is not None:
        rating = round(contest.rating)

    # Max rating (peak contest rating from history)
    max_rating = None
    attended_ratings = [
        item.rating for item in history if item.attended and item.rating is not None
    ]
    if attended_ratings:
        max_rating = round(max(attended_ratings))
    elif rating is not None:
        max_rating = rating

    # Rank title (e.g. "Guardian", "Knight" contest badge)
    rank = None
    max_rank = None
    if contest and contest.badge and contest.badge.name:
        rank = contest.badge.name.strip()
        max_rank = rank

    return CodingProfile(
        platform=PLATFORM,
        username=user.username,
        display_name=display_name,
        avatar_url=avatar_url,
        rating=rating,
        max_rating=max_rating,
        rank=rank,
        max_rank=max_rank,
        profile_url=f"https://leetcode.com/u/{user.username}",
    )
