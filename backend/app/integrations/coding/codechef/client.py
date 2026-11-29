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
from html.parser import HTMLParser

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


class _CodeChefHTMLParser(HTMLParser):
    """Structured HTML parser for CodeChef public user profile pages."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.has_h1 = False
        self.has_rating = False
        self.display_name: str | None = None
        self.actual_username: str | None = None
        self.rating: int | None = None
        self.max_rating: int | None = None
        self.stars: int | None = None
        self.global_rank: int | None = None
        self.avatar_src: str | None = None

        self._stack: list[tuple[str, set[str]]] = []
        self._captures: list[tuple[str, int, list[str]]] = []
        self._in_rating_ranks = False
        self._ranks_depth = 0
        self._last_strong_digits: int | None = None

    def _has_ancestor_class(self, class_name: str) -> bool:
        return any(class_name in classes for _, classes in self._stack)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        classes = set((attr_map.get("class") or "").split())
        self._stack.append((tag, classes))

        if tag == "h1" and "h2-style" in classes:
            self.has_h1 = True
            self._start_capture("display_name")
        elif tag == "span" and "m-username--link" in classes:
            self._start_capture("username")
        elif tag == "div" and ("rating-header" in classes or "rating-number" in classes):
            self.has_rating = True
            if "rating-number" in classes:
                self._start_capture("rating")
            elif "rating-header" in classes:
                self._start_capture("rating_header")
        elif tag == "div" and "rating-star" in classes:
            self._start_capture("rating_star")
        elif tag == "span" and "rating" in classes and self.stars is None:
            self._start_capture("rating_span")
        elif tag == "div" and "rating-ranks" in classes:
            self._in_rating_ranks = True
            self._ranks_depth = len(self._stack)
        elif tag == "strong" and self._in_rating_ranks:
            self._start_capture("rank_strong")
        elif tag == "img" and self.avatar_src is None:
            if self._has_ancestor_class("user-details-container") or self._has_ancestor_class(
                "user-image"
            ):
                src = (attr_map.get("src") or "").strip()
                if src and not src.endswith("ajax-loader.gif"):
                    self.avatar_src = src

    def handle_endtag(self, tag: str) -> None:
        while self._captures and self._captures[-1][1] == len(self._stack):
            target, _, buf = self._captures.pop()
            self._finish_capture(target, "".join(buf).strip())

        if self._in_rating_ranks and len(self._stack) == self._ranks_depth:
            self._in_rating_ranks = False

        if self._stack:
            self._stack.pop()

    def handle_data(self, data: str) -> None:
        for _, _, buf in self._captures:
            buf.append(data)
        if self._in_rating_ranks and "Global Rank" in data and self._last_strong_digits is not None:
            if self.global_rank is None:
                self.global_rank = self._last_strong_digits
            self._last_strong_digits = None

    def _start_capture(self, target: str) -> None:
        self._captures.append((target, len(self._stack), []))

    def _finish_capture(self, target: str, text: str) -> None:
        if target == "display_name" and text:
            self.display_name = text
        elif target == "username" and text:
            self.actual_username = text
        elif target == "rating" and text.isdigit():
            self.rating = int(text)
        elif target == "rating_header":
            match = re.search(
                r"Highest Rating\s*\(?(?:Highest Rating\s*)?(\d+)\)?",
                text,
                re.IGNORECASE,
            )
            if match:
                val = int(match.group(1))
                if val > 0:
                    self.max_rating = val
        elif target == "rating_span":
            match = re.match(r"(\d+)\s*★", text)
            if match:
                self.stars = int(match.group(1))
        elif target == "rating_star":
            count = text.count("★")
            if count > 0:
                self.stars = count
        elif target == "rank_strong":
            self._last_strong_digits = int(text) if text.isdigit() else None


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
        """Parse raw HTML into CodeChefRawProfile using a structured HTML parser."""
        parser = _CodeChefHTMLParser()
        parser.feed(html)
        parser.close()

        if not parser.has_h1 and not parser.has_rating:
            logger.info("Missing profile elements in CodeChef HTML for username=%r", username)
            raise PlatformUserNotFound(PLATFORM, username)

        actual_username = parser.actual_username or username

        avatar_url = parser.avatar_src
        if avatar_url and avatar_url.startswith("/"):
            avatar_url = f"{self._base_url}{avatar_url}"

        # Fallback for Highest Rating if it appears outside .rating-header
        max_rating = parser.max_rating
        if max_rating is None:
            highest_match = re.search(
                r"Highest Rating\s*\(?(?:Highest Rating\s*)?(\d+)\)?",
                html,
                re.IGNORECASE,
            )
            if highest_match:
                mval = int(highest_match.group(1))
                if mval > 0:
                    max_rating = mval

        canonical_profile_url = f"{self._base_url}/users/{actual_username}"

        return CodeChefRawProfile(
            username=actual_username,
            display_name=parser.display_name,
            avatar_url=avatar_url,
            rating=parser.rating,
            max_rating=max_rating,
            stars=parser.stars,
            global_rank=parser.global_rank,
            profile_url=canonical_profile_url,
        )
