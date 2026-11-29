"""CurLi FastAPI application factory."""

import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager

import httpx
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse

from app.api.v1 import coding as coding_v1
from app.core.config import settings
from app.core.docs_theme import render_caffeine_swagger_ui
from app.core.telemetry import BetterStackShipper
from app.services.coding import ProfileTTLCache

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s %(message)s",
)

# ── Tag metadata — kept short so Swagger stays uncluttered ───────────────────

tags_metadata = [
    {
        "name": "Coding Profiles",
        "description": (
            "Unified profile lookup across **Codeforces**, **LeetCode**, and **CodeChef**."
        ),
    },
    {
        "name": "Health",
        "description": "Quick espresso shot — verify the API is awake.",
    },
]

_SWAGGER_UI_PARAMETERS = {
    "deepLinking": True,
    "displayRequestDuration": True,
    "docExpansion": "list",
    "filter": False,
    "syntaxHighlight.theme": "monokai",
    "tryItOutEnabled": True,
    "defaultModelsExpandDepth": -1,
}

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
    summary="Your coding profile, freshly brewed — 100% free-tier REST API.",
    description=(
        "One endpoint, unified JSON across **Codeforces**, **LeetCode**, and **CodeChef** "
        "(GitHub brewing soon). Zero API keys, zero clutter."
    ),
    version="0.1.0",
    license_info={
        "name": "MIT",
        "url": "https://opensource.org/licenses/MIT",
    },
    openapi_tags=tags_metadata,
    docs_url=None,
    redoc_url=None,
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


# ── Docs & Root redirect ──────────────────────────────────────────────────────


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui() -> HTMLResponse:
    """Serve the caffeine-themed, decluttered Swagger UI."""
    return render_caffeine_swagger_ui(
        openapi_url=app.openapi_url or "/openapi.json",
        title=f"☕ {app.title} — Dark Roast",
        swagger_ui_parameters=_SWAGGER_UI_PARAMETERS,
    )


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    """Redirect root URL to Swagger UI API documentation."""
    return RedirectResponse(url="/docs")


# ── API routers ───────────────────────────────────────────────────────────────

app.include_router(coding_v1.router, prefix="/api/v1")
