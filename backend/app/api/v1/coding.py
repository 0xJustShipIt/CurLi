"""API v1 coding routes.

Routes defined here:
    POST /api/v1/coding/codeforces/preview
"""

import logging

from fastapi import APIRouter, Depends, HTTPException, status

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

_RESPONSES = {
    400: {"model": ErrorResponse, "description": "Invalid request or bad handle."},
    404: {"model": ErrorResponse, "description": "User not found on the platform."},
    502: {"model": ErrorResponse, "description": "Upstream platform error."},
    504: {"model": ErrorResponse, "description": "Upstream platform timed out."},
}


@router.post(
    "/codeforces/preview",
    response_model=CodingProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="🏆 Preview a Codeforces profile",
    description="""
Fetch a Codeforces user's **public** profile via the official Codeforces API
and return it as a normalized **CurLi CodingProfile**.

### What you get back
- Current and peak **rating + rank**
- **Display name** (first + last name when available, falls back to handle)
- **Avatar URL**
- Direct link to the **Codeforces profile**

### Notes
- No authentication required — Codeforces profiles are public
- The handle lookup is **case-sensitive** (use the exact handle from the URL)
- Example handles to try: `Benq`, `tourist`, `neal_wu`, `Um_nik`
""",
    responses=_RESPONSES,
)
async def preview_codeforces_profile(
    request: CodingProfileRequest,
    service: CodingService = Depends(get_coding_service),
) -> CodingProfileResponse:
    """Preview a Codeforces user's normalized coding profile."""
    try:
        profile = await service.fetch_profile("codeforces", request.username)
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
            "Unexpected error fetching Codeforces profile for username=%r",
            request.username,
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"error": "internal_error", "message": "An unexpected error occurred."},
        ) from None

    return CodingProfileResponse(**profile.model_dump())


@router.post(
    "/leetcode/preview",
    response_model=CodingProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="⚡ Preview a LeetCode profile",
    description="""
Fetch a LeetCode user's **public** profile via LeetCode's public GraphQL interface
and return it as a normalized **CurLi CodingProfile**.

### What you get back
- Current and peak **contest rating + badge rank** (when user has contest participation)
- **Display name** (real name when set in public profile)
- **Avatar URL**
- Direct link to the **LeetCode profile**

### Notes
- No authentication required — reads public profile data only
- Example usernames to try: `cpcs`, `neetcode`, `neal_wu`, `lee215`, `tourist`
""",
    responses=_RESPONSES,
)
async def preview_leetcode_profile(
    request: CodingProfileRequest,
    service: CodingService = Depends(get_coding_service),
) -> CodingProfileResponse:
    """Preview a LeetCode user's normalized coding profile."""
    try:
        profile = await service.fetch_profile("leetcode", request.username)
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
            "Unexpected error fetching LeetCode profile for username=%r",
            request.username,
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"error": "internal_error", "message": "An unexpected error occurred."},
        ) from None

    return CodingProfileResponse(**profile.model_dump())


@router.post(
    "/codechef/preview",
    response_model=CodingProfileResponse,
    status_code=status.HTTP_200_OK,
    summary="🍳 Preview a CodeChef profile",
    description="""
Fetch a CodeChef user's **public** profile via CodeChef and return it as a normalized
**CurLi CodingProfile**.

### What you get back
- Current and peak **rating + star rank** (e.g. `7 Star`, `4 Star`)
- **Display name**
- **Avatar URL** (when available)
- Direct link to the **CodeChef profile**

### Notes
- No authentication required — reads public profile data only
- Example usernames to try: `nachia`, `gennady.korotkevich`, `tourist`, `cpcs`
""",
    responses=_RESPONSES,
)
async def preview_codechef_profile(
    request: CodingProfileRequest,
    service: CodingService = Depends(get_coding_service),
) -> CodingProfileResponse:
    """Preview a CodeChef user's normalized coding profile."""
    try:
        profile = await service.fetch_profile("codechef", request.username)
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
            "Unexpected error fetching CodeChef profile for username=%r",
            request.username,
        )
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail={"error": "internal_error", "message": "An unexpected error occurred."},
        ) from None

    return CodingProfileResponse(**profile.model_dump())
