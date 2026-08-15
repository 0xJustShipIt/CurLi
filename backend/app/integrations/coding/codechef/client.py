"""CodeChef HTTP client for public profile fetching.

Responsibilities:
- Fetching public user profile HTML from CodeChef
- Enforcing timeout and connection settings
- Validating HTTP status codes, redirects, and missing profile markers
- Extracting raw profile fields into CodeChefRawProfile
- Isolating HTML parsing details from the rest of the application
"""

import logging
import re

import httpx

from app.integrations.coding.codechef.schemas import CodeChefRawProfile
from app.integrations.coding.exceptions import (
    PlatformTimeout,
    PlatformUnavailable,
    PlatformUserNotFound,
)

logger = logging.getLogger(__name__)

PLATFORM = "CodeChef"

_HOME_URLS = (
    "https://www.codechef.com",
    "http://www.codechef.com",
    "https://codechef.com",
    "http://codechef.com",
)


class CodeChefClient:
    """Async client for fetching CodeChef public profiles.

    Args:
        http_client: An ``httpx.AsyncClient`` to use for requests.
            Injectable for testing.
        base_url: Base URL of CodeChef.
            Defaults to ``https://www.codechef.com``.
    """

    def __init__(
        self,
        http_client: httpx.AsyncClient,
        base_url: str = "https://www.codechef.com",
    ) -> None:
        self._client = http_client
        self._base_url = base_url.rstrip("/")

    async def fetch_user_profile(self, username: str) -> CodeChefRawProfile:
        """Fetch and extract raw profile data for a CodeChef user.

        Args:
            username: The CodeChef handle to look up.

        Returns:
            Extracted ``CodeChefRawProfile``.

        Raises:
            PlatformUserNotFound: The user does not exist on CodeChef.
            PlatformTimeout: The request timed out.
            PlatformUnavailable: CodeChef is unreachable or returned an HTTP error.
            PlatformInvalidResponse: The response cannot be parsed.
        """
        url = f"{self._base_url}/users/{username}"
        headers = {
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }

        logger.debug("Fetching CodeChef profile for username=%r", username)

        try:
            response = await self._client.get(url, headers=headers, follow_redirects=True)
        except httpx.TimeoutException as exc:
            logger.warning("CodeChef request timed out for username=%r: %s", username, exc)
            raise PlatformTimeout(PLATFORM) from exc
        except httpx.RequestError as exc:
            logger.warning("CodeChef request failed for username=%r: %s", username, exc)
            raise PlatformUnavailable(PLATFORM, "Network error contacting upstream.") from exc

        # 404 status indicates user does not exist
        if response.status_code == 404:
            logger.info("CodeChef returned 404 for username=%r", username)
            raise PlatformUserNotFound(PLATFORM, username)

        if response.status_code != 200:
            logger.warning(
                "CodeChef returned HTTP %s for username=%r",
                response.status_code,
                username,
            )
            raise PlatformUnavailable(
                PLATFORM,
                f"Upstream returned HTTP {response.status_code}.",
            )

        # CodeChef redirects nonexistent users to home page
        final_url_clean = str(response.url).rstrip("/")
        if final_url_clean in _HOME_URLS:
            logger.info(
                "CodeChef redirected username=%r to home page — user not found",
                username,
            )
            raise PlatformUserNotFound(PLATFORM, username)

        html = response.text
        return self._extract_raw_profile(username, html)

    def _extract_raw_profile(self, username: str, html: str) -> CodeChefRawProfile:
        """Parse raw HTML into CodeChefRawProfile."""
        # Detect missing user container
        has_h1 = '<h1 class="h2-style">' in html
        has_rating = '<div class="rating-header' in html or '<div class="rating-number">' in html

        if not has_h1 and not has_rating:
            logger.info("Missing profile elements in CodeChef HTML for username=%r", username)
            raise PlatformUserNotFound(PLATFORM, username)

        # Display name
        display_name = None
        name_match = re.search(r'<h1 class="h2-style">([^<]+)</h1>', html)
        if name_match:
            display_name = name_match.group(1).strip() or None

        # Actual username from page if available (e.g. case-corrected or canonical)
        actual_username = username
        user_match = re.search(r"<span class=['\"]m-username--link['\"]>([^<]+)</span>", html)
        if user_match:
            cand = user_match.group(1).strip()
            if cand:
                actual_username = cand

        # Current rating
        rating = None
        rating_match = re.search(r'<div class="rating-number">([^<]+)</div>', html)
        if rating_match:
            val = rating_match.group(1).strip()
            if val.isdigit():
                rating = int(val)

        # Highest rating
        max_rating = None
        highest_match = re.search(
            r"Highest Rating\s*<small>\(Highest Rating\s*(\d+)\)</small>",
            html,
            re.IGNORECASE,
        )
        if not highest_match:
            highest_match = re.search(r"Highest Rating\s*(\d+)", html, re.IGNORECASE)
        if highest_match:
            mval = int(highest_match.group(1).strip())
            if mval > 0:
                max_rating = mval

        # Stars count (e.g. 7★)
        stars = None
        star_match = re.search(r"<span class=['\"]rating['\"][^>]*>(\d+)&#9733;</span>", html)
        if star_match:
            stars = int(star_match.group(1))
        else:
            star_div = re.search(r'<div class="rating-star">(.*?)</div>', html, re.DOTALL)
            if star_div:
                count = star_div.group(1).count("&#9733;")
                if count > 0:
                    stars = count

        # Global rank (e.g. 1, 9; ignore 'Inactive' or 'NA')
        global_rank = None
        rank_match = re.search(
            r'href="/ratings/all"[^>]*>\s*<strong>\s*(\d+)\s*</strong>\s*</a>\s*Global Rank',
            html,
        )
        if not rank_match:
            rank_match = re.search(r"<strong>\s*(\d+)\s*</strong>\s*Global Rank", html)
        if rank_match:
            val = rank_match.group(1).strip()
            if val.isdigit():
                global_rank = int(val)

        # Avatar
        avatar_url = None
        avatar_match = re.search(
            r'<div class="user-details-container"[^>]*>.*?<img[^>]*src="([^"]+)"',
            html,
            re.DOTALL,
        )
        if not avatar_match:
            avatar_match = re.search(
                r'<div class="user-image"[^>]*>.*?<img[^>]*src="([^"]+)"',
                html,
                re.DOTALL,
            )
        if avatar_match:
            cand_url = avatar_match.group(1).strip()
            if cand_url and not cand_url.endswith("ajax-loader.gif"):
                if cand_url.startswith("/"):
                    avatar_url = f"{self._base_url}{cand_url}"
                else:
                    avatar_url = cand_url

        canonical_profile_url = f"{self._base_url}/users/{actual_username}"

        return CodeChefRawProfile(
            username=actual_username,
            display_name=display_name,
            avatar_url=avatar_url,
            rating=rating,
            max_rating=max_rating,
            stars=stars,
            global_rank=global_rank,
            profile_url=canonical_profile_url,
        )
