"""API v1 coding routes.

Routes defined here:
    POST /api/v1/coding/{platform}/preview
"""

import logging
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Path, status

from app.integrations.coding.exceptions import (
    PlatformBadRequest,
    PlatformInvalidResponse,
    PlatformTimeout,
    PlatformUnavailable,
    PlatformUserNotFound,
)
from app.schemas.coding import CodingProfileRequest, CodingProfileResponse, ErrorResponse
from app.services.coding import CodingService, get_coding_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/coding", tags=["Coding Profiles"])

SupportedPlatform = Literal["codeforces", "leetcode", "codechef"]

_RESPONSES = {
    400: {"model": ErrorResponse, "description": "Invalid request or bad handle."},
    404: {"model": ErrorResponse, "description": "User not found on the platform."},
    502: {"model": ErrorResponse, "description": "Upstream platform error."},
    504: {"model": ErrorResponse, "description": "Upstream platform timed out."},
}


async def _fetch_profile_or_raise(
    service: CodingService,
    platform: str,
    username: str,
) -> CodingProfileResponse:
    """Fetch a normalized profile and translate integration errors into HTTPExceptions."""
    try:
        profile = await service.fetch_profile(platform, username)
    except PlatformUserNotFound as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"error": "user_not_found", "message": str(exc)},
        ) from exc
    except PlatformBadRequest as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "bad_request", "message": str(exc)},
        ) from exc
    except PlatformTimeout as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail={"error": "upstream_timeout", "message": str(exc)},
        ) from exc
    except (PlatformUnavailable, PlatformInvalidResponse) as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"error": "upstream_error", "message": str(exc)},
        ) from exc
    except Exception:
        logger.exception(
            "Unexpected error fetching %s profile for username=%r",
            platform,
            username,
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"error": "internal_error", "message": "An unexpected error occurred."},
        ) from None

    return CodingProfileResponse(**profile.model_dump())


@router.post(
    "/{platform}/preview",
    response_model=CodingProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="Preview a coding profile",
    description="""
Fetch a user's **public** profile from a supported competitive programming platform
and return it as a normalized **CurLi CodingProfile**.

### Supported platforms
- `codeforces` — Official Codeforces API (case-sensitive handle, e.g. `Benq`, `tourist`)
- `leetcode` — Public LeetCode GraphQL (e.g. `cpcs`, `neetcode`)
- `codechef` — Public CodeChef profile (e.g. `nachia`, `gennady.korotkevich`)

### What you get back
- Current and peak **rating + rank** (when available)
- **Display name** and **Avatar URL** (when available)
- Canonical **profile URL**
""",
    responses=_RESPONSES,
)
async def preview_coding_profile(
    request: CodingProfileRequest,
    platform: SupportedPlatform = Path(
        description="Target coding platform.",
        examples=["codeforces", "leetcode", "codechef"],
    ),
    service: CodingService = Depends(get_coding_service),
) -> CodingProfileResponse:
    """Preview a user's normalized coding profile on the requested platform."""
    return await _fetch_profile_or_raise(service, platform, request.username)
