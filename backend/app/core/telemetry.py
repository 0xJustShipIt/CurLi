"""Lightweight, non-blocking Better Stack HTTP log & deploy telemetry."""

import asyncio
import logging
from datetime import UTC, datetime
from typing import Any

import httpx

logger = logging.getLogger(__name__)


class BetterStackShipper:
    """Ships structured JSON events to Better Stack via the shared httpx.AsyncClient.

    When ``source_token`` is ``None`` or empty, shipping is a no-op so local
    development and offline tests never make external calls.
    """

    def __init__(
        self,
        http_client: httpx.AsyncClient,
        source_token: str | None,
        ingesting_host: str = "in.logs.betterstack.com",
        env: str = "development",
        git_commit: str | None = None,
    ) -> None:
        self._client = http_client
        self._token = (source_token or "").strip() or None
        host = ingesting_host.strip().removeprefix("https://").removeprefix("http://").rstrip("/")
        self._url = f"https://{host}"
        self._env = env
        self._git_commit = git_commit
        self._tasks: set[asyncio.Task[None]] = set()

    @property
    def enabled(self) -> bool:
        """Return True when a Better Stack source token is configured."""
        return self._token is not None

    def emit(self, message: str, level: str = "INFO", **fields: Any) -> None:
        """Schedule a non-blocking event upload to Better Stack."""
        if not self._token:
            return

        payload: dict[str, Any] = {
            "dt": datetime.now(UTC).isoformat(),
            "level": level,
            "message": message,
            "env": self._env,
            **({"commit": self._git_commit} if self._git_commit else {}),
            **fields,
        }

        try:
            task = asyncio.create_task(self._send(payload))
        except RuntimeError:
            return

        self._tasks.add(task)
        task.add_done_callback(self._tasks.discard)

    async def _send(self, payload: dict[str, Any]) -> None:
        """POST a single event payload to Better Stack, swallowing transport errors."""
        try:
            response = await self._client.post(
                self._url,
                json=payload,
                headers={
                    "Authorization": f"Bearer {self._token}",
                    "Content-Type": "application/json",
                },
                timeout=3.0,
            )
            if response.status_code >= 400:
                logger.debug("Better Stack rejected log event: HTTP %s", response.status_code)
        except Exception as exc:
            logger.debug("Failed to ship log event to Better Stack: %s", exc)

    async def flush(self) -> None:
        """Await any in-flight log tasks during application shutdown."""
        if self._tasks:
            await asyncio.gather(*list(self._tasks), return_exceptions=True)
