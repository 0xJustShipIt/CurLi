"""Codeforces HTTP client.

Responsibilities:
- Talking to the Codeforces API
- URL-encoding handles correctly
- Validating HTTP and Codeforces API-level responses
- Translating network / API errors into our internal exceptions
- NOT parsing or mapping the response into CodingProfile (that's the adapter)

The client is designed to be injectable: tests can substitute a
pre-configured httpx.AsyncClient with a MockTransport.

Rate limits:
  Codeforces enforces a per-IP rate limit. This client does not implement
  caching or back-off yet — the structure (single call per request, no
  redundant calls) makes it straightforward to add later.
"""

import logging

import httpx

from app.integrations.coding.codeforces.schemas import CodeforcesUserInfoResponse
from app.integrations.coding.exceptions import (
    PlatformBadRequest,
    PlatformInvalidResponse,
    PlatformTimeout,
    PlatformUnavailable,
    PlatformUserNotFound,
)

logger = logging.getLogger(__name__)

PLATFORM = "Codeforces"
CODEFORCES_STATUS_OK = "OK"
# Codeforces returns this comment when a handle does not exist.
_NOT_FOUND_COMMENTS = ("handles: user with handle", "no such user")


class CodeforcesClient:
    """Async client for the Codeforces public API.

    Args:
        http_client: An ``httpx.AsyncClient`` to use for requests.
            Injectable for testing.
        base_url: Base URL of the Codeforces API.
            Defaults to ``https://codeforces.com/api``.
    """

    def __init__(
        self,
        http_client: httpx.AsyncClient,
        base_url: str = "https://codeforces.com/api",
    ) -> None:
        self._client = http_client
        self._base_url = base_url.rstrip("/")

    async def fetch_user_info(self, handle: str) -> CodeforcesUserInfoResponse:
        """Fetch raw user.info data for a single Codeforces handle.

        Args:
            handle: The Codeforces handle to look up.

        Returns:
            Parsed ``CodeforcesUserInfoResponse``.

        Raises:
            PlatformUserNotFound: The handle does not exist on Codeforces.
            PlatformTimeout: The request timed out.
            PlatformUnavailable: Codeforces returned an HTTP error.
            PlatformInvalidResponse: The response could not be parsed.
        """
        url = f"{self._base_url}/user.info"
        params = {"handles": handle}

        logger.debug("Fetching Codeforces user info for handle=%r", handle)

        try:
            response = await self._client.get(url, params=params)
        except httpx.TimeoutException as exc:
            logger.warning("Codeforces request timed out for handle=%r: %s", handle, exc)
            raise PlatformTimeout(PLATFORM) from exc
        except httpx.RequestError as exc:
            logger.warning("Codeforces request failed for handle=%r: %s", handle, exc)
            raise PlatformUnavailable(PLATFORM, "Network error contacting upstream.") from exc

        if response.status_code == 400:
            # Codeforces returns HTTP 400 when a handle does not exist.
            # Attempt to parse the error body to confirm.
            logger.info("Codeforces returned HTTP 400 for handle=%r — likely not found", handle)
            try:
                error_data = response.json()
                comment = error_data.get("comment", "")
            except Exception:
                comment = ""
            if any(marker in comment.lower() for marker in _NOT_FOUND_COMMENTS) or not comment:
                raise PlatformUserNotFound(PLATFORM, handle)
            raise PlatformBadRequest(PLATFORM, comment)

        if response.status_code != 200:
            logger.warning(
                "Codeforces returned HTTP %s for handle=%r",
                response.status_code,
                handle,
            )
            raise PlatformUnavailable(
                PLATFORM,
                f"Upstream returned HTTP {response.status_code}.",
            )

        try:
            data = response.json()
        except Exception as exc:
            logger.warning("Failed to parse Codeforces JSON for handle=%r: %s", handle, exc)
            raise PlatformInvalidResponse(PLATFORM, "Response body is not valid JSON.") from exc

        try:
            parsed = CodeforcesUserInfoResponse.model_validate(data)
        except Exception as exc:
            logger.warning(
                "Codeforces response schema validation failed for handle=%r: %s", handle, exc
            )
            raise PlatformInvalidResponse(
                PLATFORM, "Response does not match expected schema."
            ) from exc

        if parsed.status != CODEFORCES_STATUS_OK:
            comment = parsed.comment or ""
            logger.info("Codeforces status != OK for handle=%r, comment=%r", handle, comment)
            # Detect "user not found" vs generic error.
            if any(marker in comment.lower() for marker in _NOT_FOUND_COMMENTS):
                raise PlatformUserNotFound(PLATFORM, handle)
            raise PlatformUnavailable(PLATFORM, f"Upstream error: {comment}")

        if not parsed.result:
            raise PlatformInvalidResponse(PLATFORM, "result list is empty.")

        return parsed
