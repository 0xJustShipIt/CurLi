"""Protocol that every coding-platform integration must satisfy.

To add a new platform (e.g. CodeChef, LeetCode):
1. Create app/integrations/coding/<platform>/
2. Implement a class that satisfies CodingPlatform
3. Register it in app/services/coding.py

No changes to existing adapters or the API layer are required.
"""

from typing import Protocol, runtime_checkable

from app.integrations.coding.models import CodingProfile


@runtime_checkable
class CodingPlatform(Protocol):
    """Async protocol for fetching a normalized coding profile.

    Implementors are responsible for:
    - Making upstream HTTP calls
    - Translating upstream data into CodingProfile
    - Raising the appropriate exception from
      app.integrations.coding.exceptions on failure
    """

    async def get_profile(self, username: str) -> CodingProfile:
        """Fetch and return the normalized profile for *username*.

        Raises:
            PlatformUserNotFound: user does not exist on this platform.
            PlatformUnavailable: upstream is unreachable or returned HTTP error.
            PlatformTimeout: upstream did not respond in time.
            PlatformInvalidResponse: upstream response cannot be parsed.
            PlatformBadRequest: username is rejected by the upstream.
        """
        ...
