"""CurLi FastAPI application factory."""

import logging

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.v1 import coding as coding_v1

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)-8s %(name)s %(message)s",
)

app = FastAPI(
    title="CurLi API",
    summary="Your coding profile, at a glance.",
    description=(
        "CurLi aggregates public coding profiles from platforms like Codeforces "
        "into a single normalized schema. "
        "\n\n"
        "**This is v0.1 — Codeforces integration only.**"
        "\n\n"
        'Try `POST /api/v1/coding/codeforces/preview` with `{"username": "Benq"}` '
        "to see a live normalized profile."
    ),
    version="0.1.0",
    contact={
        "name": "CurLi",
        "url": "https://github.com/0xJustShipIt/CurLi",
    },
    license_info={
        "name": "MIT",
    },
    docs_url="/docs",
    redoc_url="/redoc",
)

# ── Health ────────────────────────────────────────────────────────────────────


@app.get(
    "/health",
    tags=["Health"],
    summary="Health check",
    response_description="Service is healthy.",
)
async def health() -> dict[str, str]:
    """Returns ``{\"status\": \"ok\"}`` when the service is running."""
    return {"status": "ok"}


# ── Root redirect ─────────────────────────────────────────────────────────────


@app.get("/", include_in_schema=False)
async def root() -> RedirectResponse:
    """Redirect root URL to ReDoc API documentation."""
    return RedirectResponse(url="/redoc")


# ── API routers ───────────────────────────────────────────────────────────────

app.include_router(coding_v1.router, prefix="/api/v1")
