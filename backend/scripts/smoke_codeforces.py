"""Optional live smoke test against the real Codeforces API.

This script is NOT run in CI. Execute it manually to verify a live round-trip:

    python scripts/smoke_codeforces.py tourist

Exit code 0 = success, 1 = failure.
"""

import asyncio
import sys


async def smoke(handle: str) -> None:

    import httpx

    from app.core.config import settings
    from app.integrations.coding.codeforces import adapter
    from app.integrations.coding.codeforces.client import CodeforcesClient

    print(f"[smoke] Fetching Codeforces profile for: {handle!r}")
    print(f"[smoke] Base URL: {settings.codeforces_base_url}")

    async with httpx.AsyncClient(
        headers={"User-Agent": settings.http_user_agent},
        timeout=settings.http_timeout_seconds,
    ) as http:
        client = CodeforcesClient(http_client=http, base_url=settings.codeforces_base_url)
        response = await client.fetch_user_info(handle)

    user = response.result[0]
    profile = adapter.adapt(user)

    print("\n[smoke] Normalized CodingProfile:")
    print(f"  platform    : {profile.platform}")
    print(f"  username    : {profile.username}")
    print(f"  display_name: {profile.display_name}")
    print(f"  avatar_url  : {profile.avatar_url}")
    print(f"  rating      : {profile.rating}")
    print(f"  max_rating  : {profile.max_rating}")
    print(f"  rank        : {profile.rank}")
    print(f"  max_rank    : {profile.max_rank}")
    print(f"  profile_url : {profile.profile_url}")
    print("\n[smoke] OK - Success")


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scripts/smoke_codeforces.py <codeforces_handle>")
        sys.exit(1)

    handle = sys.argv[1]
    try:
        asyncio.run(smoke(handle))
    except Exception as exc:
        print(f"[smoke] ERROR - FAILED: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
