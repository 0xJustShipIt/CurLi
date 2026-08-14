# CurLi Backend

> **Your coding profile, at a glance.**

FastAPI service that fetches public Codeforces profiles via the official API, normalizes them into a CurLi-owned schema, and exposes a versioned REST API.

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
| `GET /redoc` | ReDoc API documentation (primary demo interface) |
| `GET /docs` | Swagger UI |
| `POST /api/v1/coding/codeforces/preview` | Fetch a normalized Codeforces profile |

### Health check

```bash
curl https://backend-hqiz.onrender.com/health
# {"status":"ok"}
```

### Try fetching a profile:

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

---

## Running Tests

```bash
# From backend/
pytest -v
```

Tests are fully offline — no real network calls are made.

### Optional live smoke test

```bash
# Hits the real Codeforces API — do NOT run in CI
python scripts/smoke_codeforces.py Benq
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
| `HTTP_TIMEOUT_SECONDS` | `10.0` | HTTP client timeout |
| `HTTP_USER_AGENT` | `CurLi/0.1 ...` | User-Agent sent to upstream APIs |

No Codeforces API key is required — the Codeforces `user.info` endpoint is public.

---

## Architecture

```
API route  (app/api/v1/coding.py)
  │
  ▼
CodingService  (app/services/coding.py)
  │  ← platform registry: add new platforms here
  ▼
CodingPlatform Protocol  (app/integrations/coding/base.py)
  │
  ▼
CodeforcesPlatform  (app/integrations/coding/codeforces/platform.py)
  │
  ├─ CodeforcesClient  (…/codeforces/client.py)
  │    └─ httpx.AsyncClient → Codeforces API
  │
  └─ CodeforcesAdapter  (…/codeforces/adapter.py)
       └─ CodeforcesUser → CodingProfile (app/integrations/coding/models.py)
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

An optional `Dockerfile` can be added when a deployment target is chosen.

> **Important:** Codeforces enforces per-IP API rate limits. The current implementation
> makes one API call per request. Add an in-process TTL cache or Redis before deploying
> to a high-traffic environment.

### Render Keep-Alive Workflow

The Render free-tier service automatically goes idle after 15 minutes of inactivity. To mitigate this, a GitHub Actions workflow (`render-keepalive.yml`) is configured to periodically ping the `/health` endpoint approximately every 3 minutes.

**Notes and Limitations:**
- To enable this, add a repository variable `CURLI_BACKEND_URL` in GitHub Settings -> Secrets and variables -> Actions -> Variables with your Render URL (e.g., `https://backend-hqiz.onrender.com`).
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
