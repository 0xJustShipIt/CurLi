"""CurLi FastAPI application factory."""

import logging

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.api.v1 import coding as coding_v1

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

# ── App ───────────────────────────────────────────────────────────────────────

app = FastAPI(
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
    """Redirect root URL to ReDoc API documentation."""
    return RedirectResponse(url="/docs")


# ── API routers ───────────────────────────────────────────────────────────────

app.include_router(coding_v1.router, prefix="/api/v1")
