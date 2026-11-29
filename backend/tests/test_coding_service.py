"""Unit tests for CodingService caching and ProfileTTLCache."""

import time
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.integrations.coding.models import CodingProfile
from app.services.coding import CodingService, ProfileTTLCache


def _sample_profile(username: str = "Benq") -> CodingProfile:
    return CodingProfile(
        platform="codeforces",
        username=username,
        profile_url=f"https://codeforces.com/profile/{username}",
    )


class TestProfileTTLCache:
    def test_set_and_get_hit(self) -> None:
        cache = ProfileTTLCache(ttl_seconds=60.0, max_size=10)
        profile = _sample_profile("Benq")
        cache.set("codeforces", "Benq", profile)
        assert cache.get("codeforces", "Benq") == profile

    def test_expired_entry_returns_none(self, monkeypatch: pytest.MonkeyPatch) -> None:
        now = 1000.0
        monkeypatch.setattr(time, "monotonic", lambda: now)

        cache = ProfileTTLCache(ttl_seconds=10.0, max_size=10)
        cache.set("codeforces", "Benq", _sample_profile("Benq"))

        now = 1011.0
        assert cache.get("codeforces", "Benq") is None

    def test_max_size_evicts_oldest(self) -> None:
        cache = ProfileTTLCache(ttl_seconds=60.0, max_size=2)
        cache.set("codeforces", "u1", _sample_profile("u1"))
        cache.set("codeforces", "u2", _sample_profile("u2"))
        cache.set("codeforces", "u3", _sample_profile("u3"))

        assert cache.get("codeforces", "u1") is None
        assert cache.get("codeforces", "u2") is not None
        assert cache.get("codeforces", "u3") is not None

    def test_zero_ttl_disables_cache(self) -> None:
        cache = ProfileTTLCache(ttl_seconds=0.0, max_size=10)
        cache.set("codeforces", "Benq", _sample_profile("Benq"))
        assert cache.get("codeforces", "Benq") is None


class TestCodingServiceCache:
    @pytest.mark.asyncio
    async def test_fetch_profile_uses_cache_on_second_call(self) -> None:
        cache = ProfileTTLCache(ttl_seconds=60.0, max_size=10)
        service = CodingService(cache=cache)

        mock_platform = MagicMock()
        mock_platform.get_profile = AsyncMock(return_value=_sample_profile("Benq"))
        service.get_platform = MagicMock(return_value=mock_platform)  # type: ignore[method-assign]

        first = await service.fetch_profile("codeforces", "Benq")
        second = await service.fetch_profile("codeforces", "Benq")

        assert first == second
        mock_platform.get_profile.assert_awaited_once_with("Benq")
