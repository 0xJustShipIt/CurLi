"""Coding service — orchestrates platform adapters.

This layer sits between the API routes and the platform integrations.
It is the correct place to add:
- cross-platform logic (e.g. merging profiles)
- caching / rate-limit awareness
- platform registry lookup by name

For this milestone it simply delegates to the Codeforces adapter.
"""

import logging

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


class CodingService:
    """Service that routes profile requests to the correct platform adapter."""

    def get_platform(self, platform_name: str) -> CodingPlatform:
        """Return a platform implementation by name.

        Raises:
            KeyError: if the platform name is not registered.
        """
        cls = _PLATFORM_REGISTRY[platform_name]
        return cls()  # type: ignore[return-value]

    async def fetch_profile(self, platform_name: str, username: str) -> CodingProfile:
        """Fetch a normalized coding profile for *username* on *platform_name*.

        Raises:
            KeyError: platform is not registered.
            Any exception from the platform implementation.
        """
        logger.info("Fetching profile: platform=%r username=%r", platform_name, username)
        platform = self.get_platform(platform_name)
        return await platform.get_profile(username)


def get_coding_service() -> CodingService:
    """FastAPI dependency factory for CodingService."""
    return CodingService()
