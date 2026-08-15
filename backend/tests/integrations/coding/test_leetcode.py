"""Unit tests for the LeetCode adapter and client.

All tests are offline — no real network calls are made.
"""

import json

import httpx
import pytest

from app.integrations.coding.exceptions import (
    PlatformInvalidResponse,
    PlatformTimeout,
    PlatformUnavailable,
    PlatformUserNotFound,
)
from app.integrations.coding.leetcode import adapter
from app.integrations.coding.leetcode.client import LeetCodeClient
from app.integrations.coding.leetcode.schemas import (
    LeetCodeBadge,
    LeetCodeContestHistoryItem,
    LeetCodeContestRanking,
    LeetCodeData,
    LeetCodeMatchedUser,
    LeetCodeSubmissionCount,
    LeetCodeSubmitStats,
    LeetCodeUserProfile,
)

# ── Fixture data ──────────────────────────────────────────────────────────────

FULL_DATA = LeetCodeData(
    matchedUser=LeetCodeMatchedUser(
        username="neal_wu",
        profile=LeetCodeUserProfile(
            realName="Neal Wu",
            userAvatar="https://assets.leetcode.com/users/neal_wu/avatar.png",
            ranking=619391,
            countryName="United States",
        ),
        submitStats=LeetCodeSubmitStats(
            acSubmissionNum=[
                LeetCodeSubmissionCount(difficulty="All", count=253, submissions=440),
                LeetCodeSubmissionCount(difficulty="Easy", count=60, submissions=76),
                LeetCodeSubmissionCount(difficulty="Medium", count=141, submissions=236),
                LeetCodeSubmissionCount(difficulty="Hard", count=52, submissions=128),
            ]
        ),
    ),
    userContestRanking=LeetCodeContestRanking(
        attendedContestsCount=51,
        rating=3686.191,
        globalRanking=2,
        totalParticipants=878139,
        topPercentage=0.01,
        badge=LeetCodeBadge(name="Guardian"),
    ),
    userContestRankingHistory=[
        LeetCodeContestHistoryItem(attended=True, rating=3500.0, ranking=10),
        LeetCodeContestHistoryItem(attended=True, rating=3686.191, ranking=2),
        LeetCodeContestHistoryItem(attended=False, rating=None, ranking=None),
    ],
)

UNRATED_DATA = LeetCodeData(
    matchedUser=LeetCodeMatchedUser(
        username="neetcode",
        profile=LeetCodeUserProfile(
            realName=None,
            userAvatar="https://assets.leetcode.com/users/default_avatar.jpg",
            ranking=805121,
            countryName=None,
        ),
        submitStats=LeetCodeSubmitStats(
            acSubmissionNum=[
                LeetCodeSubmissionCount(difficulty="All", count=205, submissions=349),
            ]
        ),
    ),
    userContestRanking=None,
    userContestRankingHistory=None,
)


# ── Adapter unit tests ────────────────────────────────────────────────────────


class TestLeetCodeAdapter:
    def test_complete_profile(self) -> None:
        profile = adapter.adapt(FULL_DATA)
        assert profile.platform == "leetcode"
        assert profile.username == "neal_wu"
        assert profile.display_name == "Neal Wu"
        assert profile.avatar_url == "https://assets.leetcode.com/users/neal_wu/avatar.png"
        assert profile.rating == 3686
        assert profile.max_rating == 3686
        assert profile.rank == "Guardian"
        assert profile.max_rank == "Guardian"
        assert profile.profile_url == "https://leetcode.com/u/neal_wu"

    def test_unrated_user_has_nulls_not_zero(self) -> None:
        profile = adapter.adapt(UNRATED_DATA)
        assert profile.platform == "leetcode"
        assert profile.username == "neetcode"
        assert profile.display_name is None
        assert profile.rating is None
        assert profile.max_rating is None
        assert profile.rank is None
        assert profile.max_rank is None
        assert profile.profile_url == "https://leetcode.com/u/neetcode"

    def test_whitespace_in_real_name_stripped(self) -> None:
        data = LeetCodeData(
            matchedUser=LeetCodeMatchedUser(
                username="alice",
                profile=LeetCodeUserProfile(realName="  Alice Bob  "),
            )
        )
        profile = adapter.adapt(data)
        assert profile.display_name == "Alice Bob"

    def test_empty_real_name_becomes_none(self) -> None:
        data = LeetCodeData(
            matchedUser=LeetCodeMatchedUser(
                username="alice",
                profile=LeetCodeUserProfile(realName="   "),
            )
        )
        profile = adapter.adapt(data)
        assert profile.display_name is None

    def test_max_rating_computed_from_history(self) -> None:
        data = LeetCodeData(
            matchedUser=LeetCodeMatchedUser(username="coder"),
            userContestRanking=LeetCodeContestRanking(rating=2100.0),
            userContestRankingHistory=[
                LeetCodeContestHistoryItem(attended=True, rating=2250.4),
                LeetCodeContestHistoryItem(attended=True, rating=2100.0),
            ],
        )
        profile = adapter.adapt(data)
        assert profile.rating == 2100
        assert profile.max_rating == 2250

    def test_matched_user_none_raises_value_error(self) -> None:
        data = LeetCodeData(matchedUser=None)
        with pytest.raises(ValueError, match="matchedUser cannot be None"):
            adapter.adapt(data)


# ── Client unit tests (mocked HTTP) ──────────────────────────────────────────


def _make_client(transport: httpx.MockTransport) -> LeetCodeClient:
    http = httpx.AsyncClient(transport=transport)
    return LeetCodeClient(http_client=http, graphql_url="https://leetcode.com/graphql")


def _graphql_ok_response(data: dict) -> httpx.Response:
    body = json.dumps({"data": data})
    return httpx.Response(200, text=body, headers={"content-type": "application/json"})


def _graphql_error_response(message: str, data: dict | None = None) -> httpx.Response:
    body = json.dumps(
        {
            "errors": [{"message": message, "path": ["matchedUser"]}],
            "data": data,
        }
    )
    return httpx.Response(200, text=body, headers={"content-type": "application/json"})


class TestLeetCodeClient:
    @pytest.mark.asyncio
    async def test_successful_fetch(self) -> None:
        payload = {
            "matchedUser": {
                "username": "neal_wu",
                "profile": {
                    "realName": "Neal Wu",
                    "userAvatar": "https://assets.leetcode.com/users/neal_wu/avatar.png",
                    "ranking": 619391,
                    "countryName": "United States",
                },
                "submitStats": {
                    "acSubmissionNum": [{"difficulty": "All", "count": 253, "submissions": 440}]
                },
            },
            "userContestRanking": {
                "attendedContestsCount": 51,
                "rating": 3686.191,
                "globalRanking": 2,
                "totalParticipants": 878139,
                "topPercentage": 0.01,
                "badge": {"name": "Guardian"},
            },
            "userContestRankingHistory": [],
        }
        transport = httpx.MockTransport(lambda req: _graphql_ok_response(payload))
        client = _make_client(transport)
        result = await client.fetch_user_data("neal_wu")
        assert result.matchedUser is not None
        assert result.matchedUser.username == "neal_wu"
        assert result.userContestRanking is not None
        assert result.userContestRanking.badge is not None
        assert result.userContestRanking.badge.name == "Guardian"

    @pytest.mark.asyncio
    async def test_user_not_found_from_errors(self) -> None:
        """GraphQL error 'That user does not exist.' -> PlatformUserNotFound."""
        transport = httpx.MockTransport(
            lambda req: _graphql_error_response(
                "That user does not exist.",
                data={"matchedUser": None, "userContestRanking": None},
            )
        )
        client = _make_client(transport)
        with pytest.raises(PlatformUserNotFound):
            await client.fetch_user_data("nobody_123")

    @pytest.mark.asyncio
    async def test_user_not_found_from_null_matched_user(self) -> None:
        """Response with null matchedUser and no error message -> PlatformUserNotFound."""
        payload = {"matchedUser": None, "userContestRanking": None}
        transport = httpx.MockTransport(lambda req: _graphql_ok_response(payload))
        client = _make_client(transport)
        with pytest.raises(PlatformUserNotFound):
            await client.fetch_user_data("nobody_123")

    @pytest.mark.asyncio
    async def test_upstream_graphql_error(self) -> None:
        """Generic GraphQL error -> PlatformUnavailable."""
        transport = httpx.MockTransport(
            lambda req: _graphql_error_response(
                "Internal server error",
                data=None,
            )
        )
        client = _make_client(transport)
        with pytest.raises(PlatformUnavailable):
            await client.fetch_user_data("someuser")

    @pytest.mark.asyncio
    async def test_http_error_raises_unavailable(self) -> None:
        """HTTP 500/502/503 -> PlatformUnavailable."""
        transport = httpx.MockTransport(lambda req: httpx.Response(503, text="Service Unavailable"))
        client = _make_client(transport)
        with pytest.raises(PlatformUnavailable):
            await client.fetch_user_data("neal_wu")

    @pytest.mark.asyncio
    async def test_timeout_raises_platform_timeout(self) -> None:
        """httpx.TimeoutException -> PlatformTimeout."""

        def timeout_handler(req: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("timed out", request=req)

        transport = httpx.MockTransport(timeout_handler)
        client = _make_client(transport)
        with pytest.raises(PlatformTimeout):
            await client.fetch_user_data("neal_wu")

    @pytest.mark.asyncio
    async def test_invalid_json_raises_invalid_response(self) -> None:
        """Non-JSON response -> PlatformInvalidResponse."""
        transport = httpx.MockTransport(
            lambda req: httpx.Response(200, text="<html>502 Gateway</html>")
        )
        client = _make_client(transport)
        with pytest.raises(PlatformInvalidResponse):
            await client.fetch_user_data("neal_wu")
