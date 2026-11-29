"""API-level tests for coding profile endpoints.

Endpoints tested:
- POST /api/v1/coding/codeforces/preview
- POST /api/v1/coding/leetcode/preview
- POST /api/v1/coding/codechef/preview
- POST /api/v1/coding/{platform}/preview (validation)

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

CODEFORCES_ENDPOINT = "/api/v1/coding/codeforces/preview"
LEETCODE_ENDPOINT = "/api/v1/coding/leetcode/preview"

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

NEAL_WU_PROFILE = CodingProfile(
    platform="leetcode",
    username="neal_wu",
    display_name="Neal Wu",
    avatar_url="https://assets.leetcode.com/users/neal_wu/avatar.png",
    rating=3686,
    max_rating=3686,
    rank="Guardian",
    max_rank="Guardian",
    profile_url="https://leetcode.com/u/neal_wu",
)

# Patch target: the fetch_profile method on the CodingService class.
# FastAPI's Depends creates a new instance each request, so we patch the class method.
_PATCH_TARGET = "app.services.coding.CodingService.fetch_profile"


# ── Codeforces API Tests ──────────────────────────────────────────────────────


def test_codeforces_preview_success(client: TestClient) -> None:
    """Valid username returns 200 with normalized profile."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=BENQ_PROFILE):
        response = client.post(CODEFORCES_ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "codeforces"
    assert data["username"] == "Benq"
    assert data["rating"] == 3857
    assert data["max_rating"] == 3857
    assert data["rank"] == "legendary grandmaster"
    assert data["profile_url"] == "https://codeforces.com/profile/Benq"


def test_codeforces_preview_whitespace_trimmed(client: TestClient) -> None:
    """Username surrounded by whitespace is trimmed before lookup."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=BENQ_PROFILE) as mock_fetch:
        response = client.post(CODEFORCES_ENDPOINT, json={"username": "  Benq  "})

    assert response.status_code == 200
    mock_fetch.assert_called_once_with("codeforces", "Benq")


def test_codeforces_preview_empty_username_rejected(client: TestClient) -> None:
    """Empty string username returns 422 Unprocessable Entity."""
    response = client.post(CODEFORCES_ENDPOINT, json={"username": ""})
    assert response.status_code == 422


def test_codeforces_preview_whitespace_only_rejected(client: TestClient) -> None:
    """Whitespace-only username is trimmed to empty and rejected."""
    response = client.post(CODEFORCES_ENDPOINT, json={"username": "   "})
    assert response.status_code == 422


def test_codeforces_preview_too_long_username_rejected(client: TestClient) -> None:
    """Username exceeding max length returns 422."""
    response = client.post(CODEFORCES_ENDPOINT, json={"username": "a" * 65})
    assert response.status_code == 422


def test_codeforces_preview_missing_username_rejected(client: TestClient) -> None:
    """Missing username field returns 422."""
    response = client.post(CODEFORCES_ENDPOINT, json={})
    assert response.status_code == 422


def test_codeforces_preview_user_not_found(client: TestClient) -> None:
    """PlatformUserNotFound maps to HTTP 404."""
    exc = PlatformUserNotFound("Codeforces", "nobody_xyz_abc")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODEFORCES_ENDPOINT, json={"username": "nobody_xyz_abc"})

    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["error"] == "user_not_found"


def test_codeforces_preview_platform_unavailable(client: TestClient) -> None:
    """PlatformUnavailable maps to HTTP 502."""
    exc = PlatformUnavailable("Codeforces")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODEFORCES_ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 502
    assert response.json()["detail"]["error"] == "upstream_error"


def test_codeforces_preview_platform_timeout(client: TestClient) -> None:
    """PlatformTimeout maps to HTTP 504."""
    exc = PlatformTimeout("Codeforces")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODEFORCES_ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 504
    assert response.json()["detail"]["error"] == "upstream_timeout"


def test_codeforces_preview_invalid_response(client: TestClient) -> None:
    """PlatformInvalidResponse maps to HTTP 502."""
    exc = PlatformInvalidResponse("Codeforces", "bad schema")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODEFORCES_ENDPOINT, json={"username": "Benq"})

    assert response.status_code == 502


# ── LeetCode API Tests ────────────────────────────────────────────────────────


def test_leetcode_preview_success(client: TestClient) -> None:
    """Valid username returns 200 with normalized profile."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=NEAL_WU_PROFILE):
        response = client.post(LEETCODE_ENDPOINT, json={"username": "neal_wu"})

    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "leetcode"
    assert data["username"] == "neal_wu"
    assert data["display_name"] == "Neal Wu"
    assert data["rating"] == 3686
    assert data["max_rating"] == 3686
    assert data["rank"] == "Guardian"
    assert data["max_rank"] == "Guardian"
    assert data["profile_url"] == "https://leetcode.com/u/neal_wu"


def test_leetcode_preview_whitespace_trimmed(client: TestClient) -> None:
    """Username surrounded by whitespace is trimmed before lookup."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=NEAL_WU_PROFILE) as mock_fetch:
        response = client.post(LEETCODE_ENDPOINT, json={"username": "  neal_wu  "})

    assert response.status_code == 200
    mock_fetch.assert_called_once_with("leetcode", "neal_wu")


def test_leetcode_preview_empty_username_rejected(client: TestClient) -> None:
    """Empty string username returns 422 Unprocessable Entity."""
    response = client.post(LEETCODE_ENDPOINT, json={"username": ""})
    assert response.status_code == 422


def test_leetcode_preview_whitespace_only_rejected(client: TestClient) -> None:
    """Whitespace-only username is trimmed to empty and rejected."""
    response = client.post(LEETCODE_ENDPOINT, json={"username": "   "})
    assert response.status_code == 422


def test_leetcode_preview_too_long_username_rejected(client: TestClient) -> None:
    """Username exceeding max length returns 422."""
    response = client.post(LEETCODE_ENDPOINT, json={"username": "a" * 65})
    assert response.status_code == 422


def test_leetcode_preview_missing_username_rejected(client: TestClient) -> None:
    """Missing username field returns 422."""
    response = client.post(LEETCODE_ENDPOINT, json={})
    assert response.status_code == 422


def test_leetcode_preview_user_not_found(client: TestClient) -> None:
    """PlatformUserNotFound maps to HTTP 404."""
    exc = PlatformUserNotFound("LeetCode", "nobody_xyz_abc")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(LEETCODE_ENDPOINT, json={"username": "nobody_xyz_abc"})

    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["error"] == "user_not_found"


def test_leetcode_preview_platform_unavailable(client: TestClient) -> None:
    """PlatformUnavailable maps to HTTP 502."""
    exc = PlatformUnavailable("LeetCode")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(LEETCODE_ENDPOINT, json={"username": "neal_wu"})

    assert response.status_code == 502
    assert response.json()["detail"]["error"] == "upstream_error"


def test_leetcode_preview_platform_timeout(client: TestClient) -> None:
    """PlatformTimeout maps to HTTP 504."""
    exc = PlatformTimeout("LeetCode")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(LEETCODE_ENDPOINT, json={"username": "neal_wu"})

    assert response.status_code == 504
    assert response.json()["detail"]["error"] == "upstream_timeout"


def test_leetcode_preview_invalid_response(client: TestClient) -> None:
    """PlatformInvalidResponse maps to HTTP 502."""
    exc = PlatformInvalidResponse("LeetCode", "bad schema")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(LEETCODE_ENDPOINT, json={"username": "neal_wu"})

    assert response.status_code == 502


# ── CodeChef API Tests ────────────────────────────────────────────────────────

CODECHEF_ENDPOINT = "/api/v1/coding/codechef/preview"

NACHIA_PROFILE = CodingProfile(
    platform="codechef",
    username="nachia",
    display_name="nachia",
    avatar_url=None,
    rating=3087,
    max_rating=3087,
    rank="1",
    max_rank=None,
    profile_url="https://www.codechef.com/users/nachia",
)


def test_codechef_preview_success(client: TestClient) -> None:
    """Valid username returns 200 with normalized profile."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=NACHIA_PROFILE):
        response = client.post(CODECHEF_ENDPOINT, json={"username": "nachia"})

    assert response.status_code == 200
    data = response.json()
    assert data["platform"] == "codechef"
    assert data["username"] == "nachia"
    assert data["display_name"] == "nachia"
    assert data["rating"] == 3087
    assert data["max_rating"] == 3087
    assert data["rank"] == "1"
    assert data["max_rank"] is None
    assert data["profile_url"] == "https://www.codechef.com/users/nachia"


def test_codechef_preview_whitespace_trimmed(client: TestClient) -> None:
    """Username surrounded by whitespace is trimmed before lookup."""
    with patch(_PATCH_TARGET, new_callable=AsyncMock, return_value=NACHIA_PROFILE) as mock_fetch:
        response = client.post(CODECHEF_ENDPOINT, json={"username": "  nachia  "})

    assert response.status_code == 200
    mock_fetch.assert_called_once_with("codechef", "nachia")


def test_codechef_preview_empty_username_rejected(client: TestClient) -> None:
    """Empty string username returns 422 Unprocessable Entity."""
    response = client.post(CODECHEF_ENDPOINT, json={"username": ""})
    assert response.status_code == 422


def test_codechef_preview_whitespace_only_rejected(client: TestClient) -> None:
    """Whitespace-only username is trimmed to empty and rejected."""
    response = client.post(CODECHEF_ENDPOINT, json={"username": "   "})
    assert response.status_code == 422


def test_codechef_preview_too_long_username_rejected(client: TestClient) -> None:
    """Username exceeding max length returns 422."""
    response = client.post(CODECHEF_ENDPOINT, json={"username": "a" * 65})
    assert response.status_code == 422


def test_codechef_preview_missing_username_rejected(client: TestClient) -> None:
    """Missing username field returns 422."""
    response = client.post(CODECHEF_ENDPOINT, json={})
    assert response.status_code == 422


def test_codechef_preview_user_not_found(client: TestClient) -> None:
    """PlatformUserNotFound maps to HTTP 404."""
    exc = PlatformUserNotFound("CodeChef", "nobody_xyz_abc")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODECHEF_ENDPOINT, json={"username": "nobody_xyz_abc"})

    assert response.status_code == 404
    detail = response.json()["detail"]
    assert detail["error"] == "user_not_found"


def test_codechef_preview_platform_unavailable(client: TestClient) -> None:
    """PlatformUnavailable maps to HTTP 502."""
    exc = PlatformUnavailable("CodeChef")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODECHEF_ENDPOINT, json={"username": "nachia"})

    assert response.status_code == 502
    assert response.json()["detail"]["error"] == "upstream_error"


def test_codechef_preview_platform_timeout(client: TestClient) -> None:
    """PlatformTimeout maps to HTTP 504."""
    exc = PlatformTimeout("CodeChef")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODECHEF_ENDPOINT, json={"username": "nachia"})

    assert response.status_code == 504
    assert response.json()["detail"]["error"] == "upstream_timeout"


def test_codechef_preview_invalid_response(client: TestClient) -> None:
    """PlatformInvalidResponse maps to HTTP 502."""
    exc = PlatformInvalidResponse("CodeChef", "bad schema")
    with patch(_PATCH_TARGET, new_callable=AsyncMock, side_effect=exc):
        response = client.post(CODECHEF_ENDPOINT, json={"username": "nachia"})

    assert response.status_code == 502


def test_unsupported_platform_rejected(client: TestClient) -> None:
    """Unsupported platform path parameter returns 422."""
    response = client.post("/api/v1/coding/unknown_platform/preview", json={"username": "alice"})
    assert response.status_code == 422
