"""Pydantic schemas for the raw LeetCode GraphQL API response.

These models reflect the LeetCode GraphQL wire format.
They are used only inside the LeetCode integration layer and
must not leak into the public API or the normalized CodingProfile.
"""

from pydantic import BaseModel, Field


class LeetCodeUserProfile(BaseModel):
    """User profile data returned by LeetCode matchedUser.profile."""

    realName: str | None = None
    userAvatar: str | None = None
    ranking: int | None = None
    countryName: str | None = None


class LeetCodeSubmissionCount(BaseModel):
    """AC submission count per difficulty level."""

    difficulty: str
    count: int
    submissions: int | None = None


class LeetCodeSubmitStats(BaseModel):
    """Submission statistics under matchedUser.submitStats."""

    acSubmissionNum: list[LeetCodeSubmissionCount] = Field(default_factory=list)


class LeetCodeMatchedUser(BaseModel):
    """User object returned by LeetCode matchedUser query."""

    username: str
    profile: LeetCodeUserProfile | None = None
    submitStats: LeetCodeSubmitStats | None = None


class LeetCodeBadge(BaseModel):
    """Contest badge object."""

    name: str | None = None


class LeetCodeContestRanking(BaseModel):
    """Contest ranking info under userContestRanking."""

    attendedContestsCount: int | None = None
    rating: float | None = None
    globalRanking: int | None = None
    totalParticipants: int | None = None
    topPercentage: float | None = None
    badge: LeetCodeBadge | None = None


class LeetCodeContestHistoryItem(BaseModel):
    """Single contest entry in userContestRankingHistory."""

    attended: bool | None = None
    rating: float | None = None
    ranking: int | None = None


class LeetCodeData(BaseModel):
    """Payload data in GraphQL response."""

    matchedUser: LeetCodeMatchedUser | None = None
    userContestRanking: LeetCodeContestRanking | None = None
    userContestRankingHistory: list[LeetCodeContestHistoryItem] | None = None


class LeetCodeGraphQLError(BaseModel):
    """Single error entry in GraphQL errors array."""

    message: str
    path: list[str | int] | None = None


class LeetCodeGraphQLResponse(BaseModel):
    """Top-level LeetCode GraphQL response envelope."""

    data: LeetCodeData | None = None
    errors: list[LeetCodeGraphQLError] | None = None
