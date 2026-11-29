"""CurLi FastAPI application factory."""

import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse

from app.api.v1 import coding as coding_v1
from app.core.config import settings
from app.core.telemetry import BetterStackShipper
from app.services.coding import ProfileTTLCache

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s %(message)s",
)

# ── Tag metadata — shown as sections in /docs and /redoc ─────────────────────

tags_metadata = [
    {
        "name": "Coding Profiles",
        "description": (
            "Fetch and normalize public coding profiles from competitive programming platforms. "
            "\n\n"
            "All responses use the **same normalized schema** regardless of platform — "
            "so your frontend never needs to handle platform-specific field names."
        ),
    },
    {
        "name": "Health",
        "description": "Service liveness check. Use this to verify the backend is running.",
    },
]

# ── Lifespan ──────────────────────────────────────────────────────────────────


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Manage shared application resources (HTTP connection pool, cache & telemetry)."""
    app.state.profile_cache = ProfileTTLCache(
        ttl_seconds=settings.profile_cache_ttl_seconds,
        max_size=settings.profile_cache_max_size,
    )
    async with httpx.AsyncClient(
        headers={"User-Agent": settings.http_user_agent},
        timeout=settings.http_timeout_seconds,
    ) as http_client:
        app.state.http_client = http_client
        telemetry = BetterStackShipper(
            http_client=http_client,
            source_token=settings.betterstack_source_token,
            ingesting_host=settings.betterstack_ingesting_host,
            env=settings.curli_env,
            git_commit=settings.render_git_commit,
        )
        app.state.telemetry = telemetry
        telemetry.emit("CurLi backend started", event="deploy_boot")
        try:
            yield
        finally:
            await telemetry.flush()


# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
    lifespan=lifespan,
    title="CurLi API",
    summary="Your coding profile, at a glance.",
    description="""
## What is CurLi?

**CurLi** aggregates public competitive programming profiles into a single, clean API.
Instead of scraping multiple sites, you call one endpoint and get back a normalized profile.

---

## How it works

```
Your request  →  CurLi API  →  Platform API (e.g. Codeforces)
                     ↓
             Normalized CodingProfile
                     ↓
              Your app / frontend
```

---

## Platforms supported

| Platform | Status | Endpoint |
|---|---|---|
| **Codeforces** | ✅ Live | `POST /api/v1/coding/codeforces/preview` |
| **LeetCode** | ✅ Live | `POST /api/v1/coding/leetcode/preview` |
| **CodeChef** | ✅ Live | `POST /api/v1/coding/codechef/preview` |
| GitHub | 🔜 Coming soon | — |

---

## Quick start
- **Codeforces**: Try **POST /api/v1/coding/codeforces/preview** (`Benq`, `tourist`).
- **LeetCode**: Try **POST /api/v1/coding/leetcode/preview** (`cpcs`, `neetcode`).
- **CodeChef**: Try **POST /api/v1/coding/codechef/preview** (`nachia`, `gennady.korotkevich`).

---

## Error codes

| HTTP | Meaning |
|---|---|
| `400` | Invalid input or the platform rejected the request |
| `404` | User not found on the platform |
| `422` | Request validation failed (missing/empty username) |
| `502` | Upstream platform returned an unusable response |
| `504` | Upstream platform timed out |

All errors return a consistent body:
```json
{
  "error": "user_not_found",
  "message": "User 'xyz' not found on Codeforces."
}
```
""",
    version="0.1.0",
    contact={
        "name": "CurLi on GitHub",
        "url": "https://github.com/0xJustShipIt/CurLi",
    },
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
    openapi_tags=tags_metadata,
    docs_url="/docs",
    redoc_url=None,
    swagger_ui_parameters={
        "deepLinking": True,
        "displayRequestDuration": True,
        "filter": True,
        "syntaxHighlight.theme": "monokai",
        "tryItOutEnabled": True,
        "defaultModelsExpandDepth": 2,
        "defaultModelExpandDepth": 2,
    },
)

# ── Middleware ────────────────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allow_origins,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def track_requests(
    request: Request,
    call_next: Callable[[Request], Awaitable[Response]],
) -> Response:
    """Emit structured API call telemetry to Better Stack when configured."""
    start = time.perf_counter()
    response = await call_next(request)
    duration_ms = round((time.perf_counter() - start) * 1000, 2)

    telemetry: BetterStackShipper | None = getattr(request.app.state, "telemetry", None)
    if telemetry is not None and telemetry.enabled:
        path = request.url.path
        parts = path.strip("/").split("/")
        platform = parts[3] if len(parts) == 5 and parts[:3] == ["api", "v1", "coding"] else None
        level = "ERROR" if response.status_code >= 500 else "INFO"
        telemetry.emit(
            f"{request.method} {path} -> {response.status_code} ({duration_ms}ms)",
            level=level,
            event="api_request",
            method=request.method,
            path=path,
            status_code=response.status_code,
            duration_ms=duration_ms,
            **({"platform": platform} if platform else {}),
        )

    return response


# ── Health ────────────────────────────────────────────────────────────────────


@app.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    response_description="Service is running normally.",
)
async def health() -> dict[str, str]:
    """Returns `{"status": "ok"}` when the service is up.

    Use this endpoint to verify the backend is running before making
    profile requests. Ideal for uptime monitors and load balancer probes.
    """
    return {"status": "ok"}


# ── Root redirect ─────────────────────────────────────────────────────────────


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    """Redirect root URL to Swagger UI API documentation."""
    return RedirectResponse(url="/docs")


# ── API routers ───────────────────────────────────────────────────────────────

app.include_router(coding_v1.router, prefix="/api/v1")
