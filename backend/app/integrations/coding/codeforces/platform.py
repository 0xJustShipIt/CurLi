"""Codeforces platform implementation satisfying the CodingPlatform protocol."""

import httpx

from app.core.config import settings
from app.integrations.coding.codeforces import adapter
from app.integrations.coding.codeforces.client import CodeforcesClient
from app.integrations.coding.models import CodingProfile


class CodeforcesPlatform:
    """Assembles CodeforcesClient + adapter into a CodingPlatform implementation.

    A new instance can be constructed with a custom httpx.AsyncClient for
    testing or for sharing a single client across requests.
    """

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        if http_client is None:
            http_client = httpx.AsyncClient(
                headers={"User-Agent": settings.http_user_agent},
                timeout=settings.http_timeout_seconds,
            )
        self._client = CodeforcesClient(
            http_client=http_client,
            base_url=settings.codeforces_base_url,
        )

    async def get_profile(self, username: str) -> CodingProfile:
        """Fetch and return the normalized Codeforces profile for *username*."""
        response = await self._client.fetch_user_info(username)
        user = response.result[0]  # always at least one when status==OK
        return adapter.adapt(user)
