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
from app.api.v1 import webhooks as webhooks_v1
from app.core.config import settings
from app.core.docs_theme import render_api_docs, render_favicon
from app.core.telemetry import BetterStackShipper
from app.services.coding import ProfileTTLCache
from app.services.github_webhooks import GitHubEventBuffer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s %(message)s",
)

# ── Tag metadata ──────────────────────────────────────────────────────────────

tags_metadata = [
    {
        "name": "Coding Profiles",
        "description": (
            "Unified profile lookup across **Codeforces**, **LeetCode**, and **CodeChef**."
        ),
    },
    {
        "name": "GitHub Webhooks",
        "description": "Real-time GitHub App webhook ingestion and recent activity feed.",
    },
    {
        "name": "Health",
        "description": "Service liveness check.",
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
    app.state.github_events = GitHubEventBuffer(max_size=settings.github_webhook_max_events)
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
    description=(
        "Normalized coding profile API for **Codeforces**, **LeetCode**, and **CodeChef**."
    ),
    version="0.1.0",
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


@app.get("/logo.png", include_in_schema=False)
@app.get("/favicon.png", include_in_schema=False)
@app.get("/favicon.ico", include_in_schema=False)
async def favicon() -> Response:
    """Serve the CurLi PNG logo and favicon."""
    return render_favicon()


@app.get("/docs", include_in_schema=False)
async def custom_api_docs() -> HTMLResponse:
    """Serve minimalist Scalar API documentation."""
    return render_api_docs(
        openapi_url=app.openapi_url or "/openapi.json",
        title=app.title,
    )


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    """Redirect root URL to API documentation."""
    return RedirectResponse(url="/docs")


# ── API routers ───────────────────────────────────────────────────────────────

app.include_router(coding_v1.router, prefix="/api/v1")
app.include_router(webhooks_v1.router, prefix="/api/v1")
