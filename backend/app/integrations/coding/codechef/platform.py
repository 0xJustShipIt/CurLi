"""CodeChef platform implementation satisfying the CodingPlatform protocol."""

import httpx

from app.core.config import settings
from app.integrations.coding.codechef import adapter
from app.integrations.coding.codechef.client import CodeChefClient
from app.integrations.coding.models import CodingProfile


class CodeChefPlatform:
    """Assembles CodeChefClient + adapter into a CodingPlatform implementation.

    A new instance can be constructed with a custom httpx.AsyncClient for
    testing or for sharing a single client across requests.
    """

    def __init__(self, http_client: httpx.AsyncClient | None = None) -> None:
        if http_client is None:
            http_client = httpx.AsyncClient(
                headers={"User-Agent": settings.http_user_agent},
                timeout=settings.http_timeout_seconds,
            )
        self._client = CodeChefClient(
            http_client=http_client,
            base_url=settings.codechef_base_url,
        )

    async def get_profile(self, username: str) -> CodingProfile:
        """Fetch and return the normalized CodeChef profile for *username*."""
        raw = await self._client.fetch_user_profile(username)
        return adapter.adapt(raw)
