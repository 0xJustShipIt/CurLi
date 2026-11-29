# CurLi Backend
<p align="left">
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg" alt="Render Keep-Alive"></a>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Codeforces-Live-1F8ACB?logo=codeforces&logoColor=white" alt="Codeforces">
  <img src="https://img.shields.io/badge/LeetCode-Live-FFA116?logo=leetcode&logoColor=white" alt="LeetCode">
  <img src="https://img.shields.io/badge/CodeChef-Live-5B4638?logo=codechef&logoColor=white" alt="CodeChef">
  <img src="https://img.shields.io/badge/Tests-82%20passed-success" alt="Tests Passed">
</p>

> **Your coding profile, at a glance.**

FastAPI service that fetches public competitive programming profiles (Codeforces, LeetCode), normalizes them into a CurLi-owned schema, and exposes a versioned REST API.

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

The server starts on **http://localhost:8000**.

### Swagger UI Documentation

The interactive API documentation is available at:
**[https://backend-hqiz.onrender.com/docs](https://backend-hqiz.onrender.com/docs)**

---

## Endpoints

| URL | Description |
|-----|-------------|
| `GET /health` | Health check |
| `GET /docs` | Swagger UI |
| `POST /api/v1/coding/codeforces/preview` | Fetch a normalized Codeforces profile |
| `POST /api/v1/coding/leetcode/preview` | Fetch a normalized LeetCode profile |
| `POST /api/v1/coding/codechef/preview` | Fetch a normalized CodeChef profile |

### Health check

```bash
curl https://backend-hqiz.onrender.com/health
# {"status":"ok"}
```

### Try fetching a Codeforces profile:

```bash
curl -X POST https://backend-hqiz.onrender.com/api/v1/coding/codeforces/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "Benq"}'
```

Example response:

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

### Try fetching a LeetCode profile:

```bash
curl -X POST https://backend-hqiz.onrender.com/api/v1/coding/leetcode/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "cpcs"}'
```

Example response:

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

### Try fetching a CodeChef profile:

```bash
curl -X POST https://backend-hqiz.onrender.com/api/v1/coding/codechef/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "nachia"}'
```

Example response:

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

---

## Running Tests

```bash
# Run the complete multi-stage test pipeline:
# Stage 1: Ruff lint & format check
# Stage 2: LeetCode tests
# Stage 3: Codeforces tests
# Stage 4: CodeChef tests
# Stage 5: Full regression suite
python scripts/run_tests.py

# Or run pytest directly
pytest -v
```

Tests are fully offline — no real network calls are made.

### Optional live smoke tests

```bash
# Hits the real Codeforces API — do NOT run in CI
python scripts/smoke_codeforces.py Benq

# Hits the real LeetCode GraphQL API — do NOT run in CI
python scripts/smoke_leetcode.py cpcs

# Hits the real CodeChef public profile — do NOT run in CI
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

The service reads settings from environment variables (or a `.env` file, **never committed**).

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
| `BETTERSTACK_SOURCE_TOKEN` | `None` | Optional Better Stack source token (enables log & deploy shipping) |
| `BETTERSTACK_INGESTING_HOST` | `in.logs.betterstack.com` | Better Stack log ingestion host |

No API keys or authentication credentials are required — public endpoints are used.

---

## Architecture

```
API route  (app/api/v1/coding.py)
  │
  ▼
CodingService  (app/services/coding.py)
  │  ← platform registry: ["codeforces", "leetcode", "codechef", ...]
  ▼
CodingPlatform Protocol  (app/integrations/coding/base.py)
  │
  ├── CodeforcesPlatform  (…/codeforces/platform.py)
  │     ├─ CodeforcesClient  (…/codeforces/client.py) → httpx.AsyncClient
  │     └─ CodeforcesAdapter (…/codeforces/adapter.py) → CodingProfile
  │
  ├── LeetCodePlatform    (…/leetcode/platform.py)
  │     ├─ LeetCodeClient    (…/leetcode/client.py) → httpx.AsyncClient (GraphQL)
  │     └─ LeetCodeAdapter   (…/leetcode/adapter.py) → CodingProfile
  │
  └── CodeChefPlatform    (…/codechef/platform.py)
        ├─ CodeChefClient    (…/codechef/client.py) → httpx.AsyncClient (HTML)
        └─ CodeChefAdapter   (…/codechef/adapter.py) → CodingProfile
```

### Error hierarchy

| Exception | HTTP status |
|-----------|-------------|
| `PlatformUserNotFound` | 404 |
| `PlatformBadRequest` | 400 |
| `PlatformTimeout` | 504 |
| `PlatformUnavailable` | 502 |
| `PlatformInvalidResponse` | 502 |

All exceptions are translated at the API boundary. Stack traces never reach clients.

---

## How to Add a New Platform (e.g. CodeChef)

1. Create `app/integrations/coding/codechef/`
2. Add `schemas.py` — Pydantic models for the raw CodeChef API response
3. Add `client.py` — `CodeChefClient` using `httpx.AsyncClient`
4. Add `adapter.py` — pure function `adapt(raw) -> CodingProfile`
5. Add `platform.py` — `CodeChefPlatform` wiring client + adapter
6. Register in `app/services/coding.py`:

```python
_PLATFORM_REGISTRY: dict[str, type[CodingPlatform]] = {
    "codeforces": CodeforcesPlatform,
    "codechef": CodeChefPlatform,  # ← add this line
}
```

7. Add a new route in `app/api/v1/coding.py` if needed (or make the existing route platform-agnostic).

No changes to the existing Codeforces adapter or the normalized `CodingProfile` model are required.

---

## Deployment Notes

**This service requires a Python-capable host.** GitHub Pages is static hosting and cannot run FastAPI.

When you're ready for a public deployment, suitable options include:

- **[Render](https://render.com)** — free tier, supports Python web services
- **[Railway](https://railway.app)** — simple deploy from GitHub
- **[Fly.io](https://fly.io)** — container-based, great for FastAPI
- **Google Cloud Run / AWS App Runner** — serverless containers

Containerized deployment is configured via [`backend/Dockerfile`](Dockerfile) and [`render.yaml`](../render.yaml).

> **Note:** An in-process bounded TTL cache (`PROFILE_CACHE_TTL_SECONDS`) is enabled by default to
> reduce upstream API calls (e.g., Codeforces per-IP rate limits). For multi-instance deployments,
> back this with Redis.

### Render Keep-Alive Workflow

The Render free-tier service automatically goes idle after 15 minutes of inactivity. To mitigate this, a GitHub Actions workflow (`render-keepalive.yml`) is configured to periodically ping the `/health` endpoint approximately every 3 minutes.

**Notes and Limitations:**
- Scheduled GitHub Actions executions are not guaranteed to happen at the exact minute.
- This workflow is intended as an MVP/free-tier convenience, not a production availability or guaranteed uptime strategy. First requests after a period of prolonged inactivity might still take ~30s to respond as the instance wakes up.

---

## CI

GitHub Actions runs on every push and pull request to `main`/`master`:

1. Install dependencies
2. `ruff check` — lint
3. `ruff format --check` — formatting
4. `pytest` — full test suite

See [`.github/workflows/backend-ci.yml`](../.github/workflows/backend-ci.yml).

No secrets are required in CI.
