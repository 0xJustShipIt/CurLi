# CurLi Backend

<p align="left">
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg" alt="Render Keep-Alive"></a>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Tests-82%20passed-success" alt="Tests Passed">
</p>

FastAPI service that fetches public competitive programming profiles from **Codeforces**, **LeetCode**, and **CodeChef**, normalizes them into a unified schema, and exposes a versioned REST API.

**[📖 Live API Docs (Swagger UI)](https://backend-hqiz.onrender.com/docs)**

---

## Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Running Locally](#running-locally)
- [API Reference](#api-reference)
- [Running Tests](#running-tests)
- [Configuration](#configuration)
- [Architecture](#architecture)
- [Deployment](#deployment)
- [CI](#ci)
- [Contributing](#contributing)

---

## Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.12+ |
| pip | latest |

No database, no Docker, no external secrets required for local development.

---

## Installation

```bash
# From the repository root
cd backend

# Create a virtual environment (recommended)
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# Install the package with dev dependencies
pip install -e ".[dev]"
```

---

## Running Locally

```bash
# From backend/
uvicorn app.main:app --reload
```

The server starts on **http://localhost:8000**. Interactive docs at **http://localhost:8000/docs**.

---

## API Reference

### Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| `GET` | `/health` | Health check — returns `{"status": "ok"}` |
| `GET` | `/docs` | Swagger UI documentation |
| `POST` | `/api/v1/coding/{platform}/preview` | Fetch a normalized profile |

Where `{platform}` is one of: `codeforces`, `leetcode`, `codechef`.

### Request Body

```json
{
  "username": "string"
}
```

### Response Schema

All platforms return the same normalized `CodingProfileResponse`:

```json
{
  "platform": "codeforces",
  "username": "Benq",
  "display_name": "Benjamin Qi",
  "avatar_url": "https://...",
  "rating": 3857,
  "max_rating": 3857,
  "rank": "legendary grandmaster",
  "max_rank": "legendary grandmaster",
  "profile_url": "https://codeforces.com/profile/Benq"
}
```

### Error Responses

| Status | Meaning | When |
|--------|---------|------|
| `400` | Bad request | Invalid username format |
| `404` | Not found | Username doesn't exist on the platform |
| `422` | Validation error | Missing or malformed request body |
| `502` | Bad gateway | Platform unavailable or returned invalid data |
| `504` | Gateway timeout | Platform didn't respond in time |

All errors follow a consistent format:

```json
{
  "detail": "Human-readable error message"
}
```

> Stack traces never reach clients.

### Examples

<details>
<summary>🟦 Codeforces</summary>

```bash
curl -X POST https://backend-hqiz.onrender.com/api/v1/coding/codeforces/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "Benq"}'
```

```json
{
  "platform": "codeforces",
  "username": "Benq",
  "display_name": "Benjamin Qi",
  "avatar_url": "https://userpic.codeforces.org/312472/avatar/5716ac69aea8159a.jpg",
  "rating": 3857,
  "max_rating": 3857,
  "rank": "legendary grandmaster",
  "max_rank": "legendary grandmaster",
  "profile_url": "https://codeforces.com/profile/Benq"
}
```

</details>

<details>
<summary>🟧 LeetCode</summary>

```bash
curl -X POST https://backend-hqiz.onrender.com/api/v1/coding/leetcode/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "cpcs"}'
```

```json
{
  "platform": "leetcode",
  "username": "cpcs",
  "display_name": "Peng Cao",
  "avatar_url": "https://assets.leetcode.com/users/avatars/avatar_1673539266.png",
  "rating": 2450,
  "max_rating": 2481,
  "rank": "Guardian",
  "max_rank": "Guardian",
  "profile_url": "https://leetcode.com/u/cpcs"
}
```

</details>

<details>
<summary>⭐ CodeChef</summary>

```bash
curl -X POST https://backend-hqiz.onrender.com/api/v1/coding/codechef/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "nachia"}'
```

```json
{
  "platform": "codechef",
  "username": "nachia",
  "display_name": "nachia",
  "avatar_url": null,
  "rating": 3087,
  "max_rating": 3087,
  "rank": "7 Star",
  "max_rank": null,
  "profile_url": "https://www.codechef.com/users/nachia"
}
```

</details>

---

## Running Tests

```bash
# Run the complete 5-stage test pipeline:
# Stage 1: Ruff lint check
# Stage 2: Ruff format check
# Stage 3-5: Platform-specific tests (LeetCode, Codeforces, CodeChef)
# Stage 6: Full regression suite
python scripts/run_tests.py

# Or run pytest directly
pytest -v
```

All 82 tests run **fully offline** — no real network calls are made.

### Optional Live Smoke Tests

> ⚠️ These hit real APIs — do NOT run in CI.

```bash
python scripts/smoke_codeforces.py Benq
python scripts/smoke_leetcode.py cpcs
python scripts/smoke_codechef.py nachia
```

---

## Linting

```bash
# Check for lint errors
ruff check .

# Check formatting
ruff format --check .

# Auto-fix formatting
ruff format .
```

---

## Configuration

The service reads settings from environment variables (or a `.env` file — **never committed**).

| Variable | Default | Description |
|----------|---------|-------------|
| `CURLI_ENV` | `development` | Environment name |
| `CODEFORCES_BASE_URL` | `https://codeforces.com/api` | Codeforces API base URL |
| `LEETCODE_GRAPHQL_URL` | `https://leetcode.com/graphql` | LeetCode GraphQL endpoint |
| `CODECHEF_BASE_URL` | `https://www.codechef.com` | CodeChef base URL |
| `HTTP_TIMEOUT_SECONDS` | `10.0` | HTTP client timeout |
| `HTTP_USER_AGENT` | `CurLi/0.1 ...` | User-Agent sent to upstream APIs |
| `CORS_ALLOW_ORIGINS` | `["*"]` | Allowed CORS origins (JSON list) |
| `PROFILE_CACHE_TTL_SECONDS` | `300.0` | In-memory profile cache TTL (`0` disables) |
| `PROFILE_CACHE_MAX_SIZE` | `512` | Max cached profiles in memory |
| `BETTERSTACK_SOURCE_TOKEN` | — | Better Stack source token (enables telemetry) |
| `BETTERSTACK_INGESTING_HOST` | `in.logs.betterstack.com` | Better Stack log ingestion host |

> No API keys or authentication credentials are required — only public endpoints are used.

---

## Architecture

```
API route  (app/api/v1/coding.py)
  │
  ▼
CodingService  (app/services/coding.py)
  │  ← platform registry + ProfileTTLCache
  ▼
CodingPlatform Protocol  (app/integrations/coding/base.py)
  │
  ├── CodeforcesPlatform  (…/codeforces/platform.py)
  │     ├─ CodeforcesClient  → httpx.AsyncClient (REST API)
  │     └─ CodeforcesAdapter → CodingProfile
  │
  ├── LeetCodePlatform    (…/leetcode/platform.py)
  │     ├─ LeetCodeClient    → httpx.AsyncClient (GraphQL)
  │     └─ LeetCodeAdapter   → CodingProfile
  │
  └── CodeChefPlatform    (…/codechef/platform.py)
        ├─ CodeChefClient    → httpx.AsyncClient (HTML)
        └─ CodeChefAdapter   → CodingProfile
```

### Error Hierarchy

| Exception | HTTP Status |
|-----------|-------------|
| `PlatformBadRequest` | 400 |
| `PlatformUserNotFound` | 404 |
| `PlatformUnavailable` | 502 |
| `PlatformInvalidResponse` | 502 |
| `PlatformTimeout` | 504 |

All exceptions are translated at the API boundary via the `_fetch_profile_or_raise()` helper.

### Adding a New Platform

1. Create `app/integrations/coding/<platform>/` with:
   - `schemas.py` — Pydantic models for the raw API response
   - `client.py` — HTTP client using `httpx.AsyncClient`
   - `adapter.py` — `adapt(raw) → CodingProfile` pure function
   - `platform.py` — wires client + adapter, implements `CodingPlatform`
2. Register in `app/services/coding.py`:
   ```python
   _PLATFORM_REGISTRY: dict[str, type[CodingPlatform]] = {
       "codeforces": CodeforcesPlatform,
       "leetcode": LeetCodePlatform,
       "codechef": CodeChefPlatform,
       "newplatform": NewPlatformPlatform,  # ← add here
   }
   ```
3. Add the platform name to `SupportedPlatform` in `app/api/v1/coding.py`.
4. Write tests in `tests/integrations/coding/test_<platform>.py`.

> No changes to existing adapters or the `CodingProfile` model are required.

---

## Deployment

### Production (Render)

The service is deployed on [Render](https://render.com) using Docker:

- **Dockerfile:** [`backend/Dockerfile`](Dockerfile) — `python:3.12-slim` running `uvicorn` on `$PORT`
- **Blueprint:** [`render.yaml`](../render.yaml) — free plan, auto-deploy on push

### Render Keep-Alive

Render's free tier spins down after 15 min of inactivity. A GitHub Actions cron (`.github/workflows/render-keepalive.yml`) pings `/health` every ~3 min to keep the service warm.

> **Note:** First requests after prolonged inactivity may still take ~30s as the instance cold-starts.

### Caching Note

> An in-process bounded TTL cache (`PROFILE_CACHE_TTL_SECONDS`) reduces upstream API calls. For multi-instance deployments, back this with Redis.

---

## CI

GitHub Actions runs on every push and PR to `main`/`master`:

1. Install dependencies
2. `ruff check` — lint
3. `ruff format --check` — formatting
4. `pytest` — full test suite

See [`.github/workflows/backend-ci.yml`](../.github/workflows/backend-ci.yml). No secrets required.

---

## Contributing

See the [Contributing Guide](../CONTRIBUTING.md) and [Code of Conduct](../CODE_OF_CONDUCT.md) in the repo root.

---

## License

[MIT](../LICENSE)
