"""LeetCode HTTP client for GraphQL API.

Responsibilities:
- Executing public GraphQL queries against LeetCode
- Validating HTTP status codes and GraphQL error envelopes
- Translating network / GraphQL errors into CurLi internal exceptions
- Isolating GraphQL-specific logic from the rest of the application
"""

import logging

import httpx

from app.integrations.coding.exceptions import (
    PlatformInvalidResponse,
    PlatformTimeout,
    PlatformUnavailable,
    PlatformUserNotFound,
)
from app.integrations.coding.leetcode.schemas import (
    LeetCodeData,
    LeetCodeGraphQLResponse,
)

logger = logging.getLogger(__name__)

PLATFORM = "LeetCode"

LEETCODE_USER_PROFILE_QUERY = """
query getUserProfileAndContest($username: String!) {
  matchedUser(username: $username) {
    username
    profile {
      realName
      userAvatar
      ranking
      countryName
    }
    submitStats {
      acSubmissionNum {
        difficulty
        count
        submissions
      }
    }
  }
  userContestRanking(username: $username) {
    attendedContestsCount
    rating
    globalRanking
    totalParticipants
    topPercentage
    badge {
      name
    }
  }
  userContestRankingHistory(username: $username) {
    attended
    rating
    ranking
  }
}
"""

_NOT_FOUND_MESSAGES = ("does not exist", "not found")


class LeetCodeClient:
    """Async client for the public LeetCode GraphQL API.

    Args:
        http_client: An ``httpx.AsyncClient`` to use for requests.
            Injectable for testing.
        graphql_url: URL of the LeetCode GraphQL endpoint.
            Defaults to ``https://leetcode.com/graphql``.
    """

    def __init__(
        self,
        http_client: httpx.AsyncClient,
        graphql_url: str = "https://leetcode.com/graphql",
    ) -> None:
        self._client = http_client
        self._graphql_url = graphql_url

    async def fetch_user_data(self, username: str) -> LeetCodeData:
        """Fetch user profile, submission stats, and contest ranking data.

        Args:
            username: The LeetCode username / handle.

        Returns:
            Validated ``LeetCodeData`` containing user info.

        Raises:
            PlatformUserNotFound: The user does not exist on LeetCode.
            PlatformTimeout: The request timed out.
            PlatformUnavailable: LeetCode returned an HTTP error or GraphQL error.
            PlatformInvalidResponse: The response could not be parsed.
        """
        payload = {
            "query": LEETCODE_USER_PROFILE_QUERY,
            "variables": {"username": username},
        }

        headers = {
            "Referer": f"https://leetcode.com/{username}/",
        }

        logger.debug("Fetching LeetCode user data for username=%r", username)

        try:
            response = await self._client.post(self._graphql_url, json=payload, headers=headers)
        except httpx.TimeoutException as exc:
            logger.warning("LeetCode request timed out for username=%r: %s", username, exc)
            raise PlatformTimeout(PLATFORM) from exc
        except httpx.RequestError as exc:
            logger.warning("LeetCode request failed for username=%r: %s", username, exc)
            raise PlatformUnavailable(PLATFORM, "Network error contacting upstream.") from exc

        if response.status_code != 200:
            logger.warning(
                "LeetCode returned HTTP %s for username=%r",
                response.status_code,
                username,
            )
            raise PlatformUnavailable(
                PLATFORM,
                f"Upstream returned HTTP {response.status_code}.",
            )

        try:
            data = response.json()
        except Exception as exc:
            logger.warning("Failed to parse LeetCode JSON for username=%r: %s", username, exc)
            raise PlatformInvalidResponse(PLATFORM, "Response body is not valid JSON.") from exc

        try:
            parsed = LeetCodeGraphQLResponse.model_validate(data)
        except Exception as exc:
            logger.warning(
                "LeetCode response schema validation failed for username=%r: %s",
                username,
                exc,
            )
            raise PlatformInvalidResponse(
                PLATFORM, "Response does not match expected schema."
            ) from exc

        # Check GraphQL error messages
        if parsed.errors:
            error_msgs = " ".join(err.message for err in parsed.errors)
            logger.info(
                "LeetCode returned GraphQL errors for username=%r: %s",
                username,
                error_msgs,
            )
            if any(marker in error_msgs.lower() for marker in _NOT_FOUND_MESSAGES):
                raise PlatformUserNotFound(PLATFORM, username)
            if parsed.data is None or parsed.data.matchedUser is None:
                raise PlatformUnavailable(PLATFORM, f"Upstream error: {error_msgs}")

        if parsed.data is None or parsed.data.matchedUser is None:
            raise PlatformUserNotFound(PLATFORM, username)

        return parsed.data
