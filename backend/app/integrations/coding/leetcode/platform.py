"""LeetCode platform implementation satisfying the CodingPlatform protocol."""

import httpx

from app.core.config import settings
from app.integrations.coding.leetcode import adapter
from app.integrations.coding.leetcode.client import LeetCodeClient
from app.integrations.coding.models import CodingProfile


class LeetCodePlatform:
    """Assembles LeetCodeClient + adapter into a CodingPlatform implementation.

    A new instance can be constructed with a custom httpx.AsyncClient for
    testing or for sharing a single client across requests.
    """

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        if http_client is None:
            http_client = httpx.AsyncClient(
                headers={"User-Agent": settings.http_user_agent},
                timeout=settings.http_timeout_seconds,
            )
        self._client = LeetCodeClient(
            http_client=http_client,
            graphql_url=settings.leetcode_graphql_url,
        )

    async def get_profile(self, username: str) -> CodingProfile:
        """Fetch and return the normalized LeetCode profile for *username*."""
        data = await self._client.fetch_user_data(username)
        return adapter.adapt(data)
