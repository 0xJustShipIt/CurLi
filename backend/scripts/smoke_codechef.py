"""Optional live smoke test against the real CodeChef public profile.

This script is NOT run in CI. Execute it manually to verify a live round-trip:

    python scripts/smoke_codechef.py nachia

Exit code 0 = success, 1 = failure.
"""

import asyncio
import sys


async def smoke(username: str) -> None:
    import httpx

    from app.core.config import settings
    from app.integrations.coding.codechef import adapter
    from app.integrations.coding.codechef.client import CodeChefClient

    print(f"[smoke] Fetching CodeChef profile for: {username!r}")
    print(f"[smoke] Base URL: {settings.codechef_base_url}")

    async with httpx.AsyncClient(
        headers={"User-Agent": settings.http_user_agent},
        timeout=settings.http_timeout_seconds,
    ) as http:
        client = CodeChefClient(http_client=http, base_url=settings.codechef_base_url)
        raw = await client.fetch_user_profile(username)

    profile = adapter.adapt(raw)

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
    username = sys.argv[1] if len(sys.argv) > 1 else "nachia"
    try:
        asyncio.run(smoke(username))
    except Exception as exc:
        print(f"[smoke] ERROR - FAILED: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
