"""Coding service — orchestrates platform adapters.

This layer sits between the API routes and the platform integrations.
It is the correct place to add:
- cross-platform logic (e.g. merging profiles)
- caching / rate-limit awareness
- platform registry lookup by name

For this milestone it simply delegates to the Codeforces adapter.
"""

import logging
import time
from collections import OrderedDict

import httpx
from fastapi import Request

from app.integrations.coding.base import CodingPlatform
from app.integrations.coding.codechef.platform import CodeChefPlatform
from app.integrations.coding.codeforces.platform import CodeforcesPlatform
from app.integrations.coding.leetcode.platform import LeetCodePlatform
from app.integrations.coding.models import CodingProfile

logger = logging.getLogger(__name__)

# Registry: platform name → platform implementation factory.
# Add new platforms here when integrating GitHub, etc.
_PLATFORM_REGISTRY: dict[str, type[CodingPlatform]] = {
    "codeforces": CodeforcesPlatform,  # type: ignore[type-abstract]
    "leetcode": LeetCodePlatform,  # type: ignore[type-abstract]
    "codechef": CodeChefPlatform,  # type: ignore[type-abstract]
}


class ProfileTTLCache:
    """Bounded in-memory TTL cache for normalized CodingProfile objects."""

    def __init__(self, ttl_seconds: float = 300.0, max_size: int = 512) -> None:
        self._ttl_seconds = ttl_seconds
        self._max_size = max_size
        self._entries: OrderedDict[tuple[str, str], tuple[float, CodingProfile]] = OrderedDict()

    def get(self, platform_name: str, username: str) -> CodingProfile | None:
        """Return a cached profile if present and not expired, otherwise None."""
        if self._ttl_seconds <= 0 or self._max_size <= 0:
            return None

        key = (platform_name, username)
        entry = self._entries.get(key)
        if entry is None:
            return None

        expires_at, profile = entry
        if time.monotonic() >= expires_at:
            del self._entries[key]
            return None

        self._entries.move_to_end(key)
        return profile

    def set(self, platform_name: str, username: str, profile: CodingProfile) -> None:
        """Store a profile in the cache, evicting the oldest entry if full."""
        if self._ttl_seconds <= 0 or self._max_size <= 0:
            return

        key = (platform_name, username)
        expires_at = time.monotonic() + self._ttl_seconds
        self._entries[key] = (expires_at, profile)
        self._entries.move_to_end(key)

        while len(self._entries) > self._max_size:
            self._entries.popitem(last=False)


class CodingService:
    """Service that routes profile requests to the correct platform adapter."""

    def __init__(
        self,
        http_client: httpx.AsyncClient | None = None,
        cache: ProfileTTLCache | None = None,
    ) -> None:
        self._http_client = http_client
        self._cache = cache

    def get_platform(self, platform_name: str) -> CodingPlatform:
        """Return a platform implementation by name.

        Raises:
            KeyError: if the platform name is not registered.
        """
        cls = _PLATFORM_REGISTRY[platform_name]
        return cls(http_client=self._http_client)  # type: ignore[call-arg, return-value]

    async def fetch_profile(self, platform_name: str, username: str) -> CodingProfile:
        """Fetch a normalized coding profile for *username* on *platform_name*.

        Raises:
            KeyError: platform is not registered.
            Any exception from the platform implementation.
        """
        if self._cache is not None:
            cached = self._cache.get(platform_name, username)
            if cached is not None:
                logger.debug("Cache hit: platform=%r username=%r", platform_name, username)
                return cached

        logger.info("Fetching profile: platform=%r username=%r", platform_name, username)
        platform = self.get_platform(platform_name)
        profile = await platform.get_profile(username)

        if self._cache is not None:
            self._cache.set(platform_name, username, profile)

        return profile


def get_coding_service(request: Request) -> CodingService:
    """FastAPI dependency factory for CodingService."""
    http_client: httpx.AsyncClient | None = getattr(request.app.state, "http_client", None)
    cache: ProfileTTLCache | None = getattr(request.app.state, "profile_cache", None)
    return CodingService(http_client=http_client, cache=cache)
