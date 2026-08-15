"""Unit tests for the CodeChef adapter and client.

All tests are offline — no real network calls are made.
"""

import httpx
import pytest

from app.integrations.coding.codechef import adapter
from app.integrations.coding.codechef.client import CodeChefClient
from app.integrations.coding.codechef.schemas import CodeChefRawProfile
from app.integrations.coding.exceptions import (
    PlatformTimeout,
    PlatformUnavailable,
    PlatformUserNotFound,
)

# ── Fixture HTML & Objects ───────────────────────────────────────────────────

NACHIA_RAW = CodeChefRawProfile(
    username="nachia",
    display_name="nachia",
    avatar_url=None,
    rating=3087,
    max_rating=3087,
    stars=7,
    profile_url="https://www.codechef.com/users/nachia",
)

UNRATED_RAW = CodeChefRawProfile(
    username="admin",
    display_name="Admin",
    avatar_url=None,
    rating=None,
    max_rating=None,
    stars=None,
    profile_url="https://www.codechef.com/users/admin",
)

SAMPLE_HTML = """
<!DOCTYPE html>
<html>
<head><title>nachia | CodeChef User Profile</title></head>
<body>
<div class="user-details-container">
    <header class="user-details-header">
        <h1 class="h2-style">nachia</h1>
    </header>
    <section class="user-details">
        <span class='m-username--link'>nachia</span>
    </section>
</div>
<div class="rating-header text-center">
    <div class="rating-number">3087</div>
    <div>(Div 1)</div>
    <div class="rating-star">
        <span>&#9733;</span><span>&#9733;</span><span>&#9733;</span>
        <span>&#9733;</span><span>&#9733;</span><span>&#9733;</span><span>&#9733;</span>
    </div>
    <small>(Highest Rating 3087)</small>
</div>
</body>
</html>
"""

UNRATED_HTML = """
<!DOCTYPE html>
<html>
<body>
<div class="user-details-container">
    <header class="user-details-header">
        <h1 class="h2-style">Admin</h1>
    </header>
</div>
<div class="rating-header text-center">
    <div class="rating-number">NA</div>
</div>
</body>
</html>
"""


# ── Adapter unit tests ────────────────────────────────────────────────────────


class TestCodeChefAdapter:
    def test_complete_profile(self) -> None:
        profile = adapter.adapt(NACHIA_RAW)
        assert profile.platform == "codechef"
        assert profile.username == "nachia"
        assert profile.display_name == "nachia"
        assert profile.rating == 3087
        assert profile.max_rating == 3087
        assert profile.rank == "7 Star"
        assert profile.max_rank == "7 Star"
        assert profile.profile_url == "https://www.codechef.com/users/nachia"

    def test_unrated_user_has_nulls_not_zero(self) -> None:
        profile = adapter.adapt(UNRATED_RAW)
        assert profile.platform == "codechef"
        assert profile.username == "admin"
        assert profile.rating is None
        assert profile.max_rating is None
        assert profile.rank is None
        assert profile.max_rank is None
        assert profile.profile_url == "https://www.codechef.com/users/admin"

    def test_whitespace_in_display_name_stripped(self) -> None:
        raw = CodeChefRawProfile(
            username="alice",
            display_name="  Alice Smith  ",
            profile_url="https://www.codechef.com/users/alice",
        )
        profile = adapter.adapt(raw)
        assert profile.display_name == "Alice Smith"

    def test_star_rank_tiers(self) -> None:
        # Test 1 Star to 7 Star rating mapping
        cases = [
            (1200, "1 Star"),
            (1450, "2 Star"),
            (1650, "3 Star"),
            (1850, "4 Star"),
            (2050, "5 Star"),
            (2250, "6 Star"),
            (2600, "7 Star"),
        ]
        for rating, expected_rank in cases:
            raw = CodeChefRawProfile(
                username="u",
                rating=rating,
                max_rating=rating,
                profile_url="https://www.codechef.com/users/u",
            )
            profile = adapter.adapt(raw)
            assert profile.rank == expected_rank
            assert profile.max_rank == expected_rank


# ── Client unit tests (mocked HTTP) ──────────────────────────────────────────


def _make_client(transport: httpx.MockTransport) -> CodeChefClient:
    http = httpx.AsyncClient(transport=transport)
    return CodeChefClient(http_client=http, base_url="https://www.codechef.com")


class TestCodeChefClient:
    @pytest.mark.asyncio
    async def test_successful_fetch(self) -> None:
        transport = httpx.MockTransport(lambda req: httpx.Response(200, text=SAMPLE_HTML))
        client = _make_client(transport)
        raw = await client.fetch_user_profile("nachia")
        assert raw.username == "nachia"
        assert raw.display_name == "nachia"
        assert raw.rating == 3087
        assert raw.max_rating == 3087
        assert raw.stars == 7

    @pytest.mark.asyncio
    async def test_unrated_fetch(self) -> None:
        transport = httpx.MockTransport(lambda req: httpx.Response(200, text=UNRATED_HTML))
        client = _make_client(transport)
        raw = await client.fetch_user_profile("admin")
        assert raw.username == "admin"
        assert raw.display_name == "Admin"
        assert raw.rating is None
        assert raw.max_rating is None
        assert raw.stars is None

    @pytest.mark.asyncio
    async def test_404_raises_user_not_found(self) -> None:
        transport = httpx.MockTransport(lambda req: httpx.Response(404, text="Not Found"))
        client = _make_client(transport)
        with pytest.raises(PlatformUserNotFound):
            await client.fetch_user_profile("nobody_123")

    @pytest.mark.asyncio
    async def test_redirect_to_home_raises_user_not_found(self) -> None:
        """CodeChef 302 to home page indicates user does not exist."""

        def handler(req: httpx.Request) -> httpx.Response:
            # Emulate redirected response where final URL is home page
            return httpx.Response(
                200,
                text="<html><body>Welcome to CodeChef</body></html>",
                request=httpx.Request("GET", "https://www.codechef.com/"),
            )

        transport = httpx.MockTransport(handler)
        client = _make_client(transport)
        with pytest.raises(PlatformUserNotFound):
            await client.fetch_user_profile("nobody_123")

    @pytest.mark.asyncio
    async def test_missing_profile_elements_raises_user_not_found(self) -> None:
        transport = httpx.MockTransport(
            lambda req: httpx.Response(200, text="<html><body>No profile here</body></html>")
        )
        client = _make_client(transport)
        with pytest.raises(PlatformUserNotFound):
            await client.fetch_user_profile("nobody_123")

    @pytest.mark.asyncio
    async def test_http_error_raises_unavailable(self) -> None:
        transport = httpx.MockTransport(lambda req: httpx.Response(503, text="Service Unavailable"))
        client = _make_client(transport)
        with pytest.raises(PlatformUnavailable):
            await client.fetch_user_profile("nachia")

    @pytest.mark.asyncio
    async def test_timeout_raises_platform_timeout(self) -> None:
        def timeout_handler(req: httpx.Request) -> httpx.Response:
            raise httpx.ReadTimeout("timed out", request=req)

        transport = httpx.MockTransport(timeout_handler)
        client = _make_client(transport)
        with pytest.raises(PlatformTimeout):
            await client.fetch_user_profile("nachia")
