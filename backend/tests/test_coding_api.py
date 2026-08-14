"""API-level tests for POST /api/v1/coding/codeforces/preview.

All tests use FastAPI's TestClient with a mocked CodingService so that
no real network calls are made.
"""

from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from app.integrations.coding.exceptions import (
    PlatformInvalidResponse,
    PlatformTimeout,
    PlatformUnavailable,
    PlatformUserNotFound,
)
from app.integrations.coding.models import CodingProfile

ENDPOINT = "/api/v1/coding/codeforces/preview"

BENQ_PROFILE = CodingProfile(
    platform="codeforces",
    username="Benq",
    display_name="Benjamin Qi",
    avatar_url="https://userpic.codeforces.org/312472/avatar/5716ac69aea8159a.jpg",
    rating=3857,
    max_rating=3857,
    rank="legendary grandmaster",
    max_rank="legendary grandmaster",
    profile_url="https://codeforces.com/profile/Benq",
)

# Patch target: the fetch_profile method on the CodingService class.
# FastAPI's Depends creates a new instance each request, so we patch the class method.
_PATCH_TARGET = "app.services.coding.CodingService.fetch_profile"


# ── Successful path ───────────────────────────────────────────────────────────


def test_preview_success(client: TestClient) -> None:
    """Valid username returns 200 with normalized profile."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=BENQ_PROFILE):
        response = client.post(ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "codeforces"
    assert data["username"] == "Benq"
    assert data["rating"] == 3857
    assert data["max_rating"] == 3857
    assert data["rank"] == "legendary grandmaster"
    assert data["profile_url"] == "https://codeforces.com/profile/Benq"


def test_preview_whitespace_trimmed(client: TestClient) -> None:
    """Username surrounded by whitespace is trimmed before lookup."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=BENQ_PROFILE) as mock_fetch:
        response = client.post(ENDPOINT, json={"username": "  Benq  "})

    assert response.status_code == 200
    # The service was called with the trimmed handle.
    mock_fetch.assert_called_once_with("codeforces", "Benq")


# ── Input validation ──────────────────────────────────────────────────────────


def test_preview_empty_username_rejected(client: TestClient) -> None:
    """Empty string username returns 422 Unprocessable Entity."""
    response = client.post(ENDPOINT, json={"username": ""})
    assert response.status_code == 422


def test_preview_whitespace_only_rejected(client: TestClient) -> None:
    """Whitespace-only username is trimmed to empty and rejected."""
    response = client.post(ENDPOINT, json={"username": "   "})
    assert response.status_code == 422


def test_preview_too_long_username_rejected(client: TestClient) -> None:
    """Username exceeding max length returns 422."""
    response = client.post(ENDPOINT, json={"username": "a" * 65})
    assert response.status_code == 422


def test_preview_missing_username_rejected(client: TestClient) -> None:
    """Missing username field returns 422."""
    response = client.post(ENDPOINT, json={})
    assert response.status_code == 422


# ── Error mapping ─────────────────────────────────────────────────────────────


def test_preview_user_not_found(client: TestClient) -> None:
    """PlatformUserNotFound maps to HTTP 404."""
    exc = PlatformUserNotFound("Codeforces", "nobody_xyz_abc")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(ENDPOINT, json={"username": "nobody_xyz_abc"})

    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["error"] == "user_not_found"


def test_preview_platform_unavailable(client: TestClient) -> None:
    """PlatformUnavailable maps to HTTP 502."""
    exc = PlatformUnavailable("Codeforces")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 502
    assert response.json()["detail"]["error"] == "upstream_error"


def test_preview_platform_timeout(client: TestClient) -> None:
    """PlatformTimeout maps to HTTP 504."""
    exc = PlatformTimeout("Codeforces")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 504
    assert response.json()["detail"]["error"] == "upstream_timeout"


def test_preview_invalid_response(client: TestClient) -> None:
    """PlatformInvalidResponse maps to HTTP 502."""
    exc = PlatformInvalidResponse("Codeforces", "bad schema")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 502
