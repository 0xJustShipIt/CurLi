"""Optional live smoke test against the real LeetCode GraphQL API.

This script is NOT run in CI. Execute it manually to verify a live round-trip:

    python scripts/smoke_leetcode.py nocodedivye

Exit code 0 = success, 1 = failure.
"""

import asyncio
import sys


async def smoke(username: str) -> None:
    import httpx

    from app.core.config import settings
    from app.integrations.coding.leetcode import adapter
    from app.integrations.coding.leetcode.client import LeetCodeClient

    print(f"[smoke] Fetching LeetCode profile for: {username!r}")
    print(f"[smoke] GraphQL URL: {settings.leetcode_graphql_url}")

    async with httpx.AsyncClient(
        headers={"User-Agent": settings.http_user_agent},
        timeout=settings.http_timeout_seconds,
    ) as http:
        client = LeetCodeClient(http_client=http, graphql_url=settings.leetcode_graphql_url)
        data = await client.fetch_user_data(username)

    profile = adapter.adapt(data)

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
    username = sys.argv[1] if len(sys.argv) > 1 else "cpcs"
    try:
        asyncio.run(smoke(username))
    except Exception as exc:
        print(f"[smoke] ERROR - FAILED: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
