"""Unit tests for BetterStackShipper and request telemetry middleware."""

import json

import httpx
import pytest

from app.core.telemetry import BetterStackShipper


class TestBetterStackShipper:
    @pytest.mark.asyncio
    async def test_disabled_when_token_missing(self) -> None:
        called = False

        def handler(request: httpx.Request) -> httpx.Response:
            nonlocal called
            called = True
            return httpx.Response(202)

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            shipper = BetterStackShipper(http_client=http, source_token=None)
            assert shipper.enabled is False
            shipper.emit("hello", event="test")
            await shipper.flush()

        assert called is False

    @pytest.mark.asyncio
    async def test_emits_structured_payload_with_bearer_token(self) -> None:
        captured: list[tuple[str, str, dict[str, object]]] = []

        def handler(request: httpx.Request) -> httpx.Response:
            body = json.loads(request.content.decode("utf-8"))
            captured.append((str(request.url), request.headers.get("Authorization", ""), body))
            return httpx.Response(202)

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            shipper = BetterStackShipper(
                http_client=http,
                source_token="bs_test_token",
                ingesting_host="https://s123.eu-nbg-2.betterstackdata.com/",
                env="production",
                git_commit="abc1234",
            )
            assert shipper.enabled is True
            shipper.emit(
                "POST /api/v1/coding/codeforces/preview -> 200",
                event="api_request",
                platform="codeforces",
                status_code=200,
            )
            await shipper.flush()

        assert len(captured) == 1
        url, auth, body = captured[0]
        assert url == "https://s123.eu-nbg-2.betterstackdata.com"
        assert auth == "Bearer bs_test_token"
        assert body["env"] == "production"
        assert body["commit"] == "abc1234"
        assert body["event"] == "api_request"
        assert body["platform"] == "codeforces"
        assert body["status_code"] == 200
        assert "dt" in body

    @pytest.mark.asyncio
    async def test_swallows_upstream_errors_gracefully(self) -> None:
        def handler(request: httpx.Request) -> httpx.Response:
            raise httpx.ConnectError("network down")

        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as http:
            shipper = BetterStackShipper(http_client=http, source_token="bs_test_token")
            shipper.emit("should not raise")
            await shipper.flush()
