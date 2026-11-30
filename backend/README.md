<img src="../assets/logo.png" alt="CurLi Logo" width="84" align="right" />

# ⚡ CurLi Backend

<p align="left">
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg" alt="Render Keep-Alive"></a>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Tests-92%20passed-success" alt="Tests Passed">
  <img src="https://img.shields.io/badge/Infra-100%25%20Free--Tier-brightgreen" alt="100% Free-Tier">
</p>

> **Zero DB. Zero paid APIs. Zero `$` hosting bills.** Just clean, async FastAPI turning messy platform responses into one unified `CodingProfile` JSON.

Fetches public competitive programming profiles from **Codeforces**, **LeetCode**, and **CodeChef**, normalizes them into a CurLi-owned schema, caches them in memory, and ships telemetry to Better Stack.

**[📖 Play with Live API Docs](https://backend-hqiz.onrender.com/docs)**

---

## 🧭 Table of Contents

- [Prerequisites](#-prerequisites)
- [Installation](#-installation)
- [Running Locally](#-running-locally)
- [API Reference](#-api-reference)
- [Running Tests](#-running-tests)
- [Configuration](#-configuration)
- [Architecture](#-architecture)
- [Free-Tier Deployment](#-free-tier-deployment)
- [CI](#-ci)
- [Contributing](#-contributing)

---

## 🧰 Prerequisites

| Tool | Version |
|------|---------|
| Python | 3.12+ |
| pip | latest |

No database, no Docker, no API keys, and no paid tools required to hack locally.

---

## 📦 Installation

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

## 🚀 Running Locally

```bash
# From backend/
uvicorn app.main:app --reload
```

Server spins up at **http://localhost:8000** — interactive API docs await at **http://localhost:8000/docs**.

---

## 📡 API Reference

### Endpoints

| Method | URL | What It Does |
|--------|-----|--------------|
| `GET` | `/health` | Heartbeat check — returns `{"status": "ok"}` |
| `GET` | `/docs` | Interactive API docs (Scalar) |
| `POST` | `/api/v1/coding/{platform}/preview` | Fetch a normalized profile |
| `POST` | `/api/v1/webhooks/github` | Ingest signed GitHub App webhooks (`push`, `pull_request`, `issues`, `ping`) |
| `GET` | `/api/v1/webhooks/github/recent` | List recent GitHub events from memory |

Where `{platform}` is one of: `codeforces`, `leetcode`, `codechef`.

### Request Body

```json
{
  "username": "string"
}
```

### Response Schema

Every platform speaks the exact same `CodingProfileResponse` dialect:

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
| `502` | Bad gateway | Upstream platform is down or sent unexpected data |
| `504` | Gateway timeout | Upstream platform took too long |

All errors follow one clean envelope:

```json
{
  "detail": "Human-readable error message"
}
```

> Stack traces never leak to clients. Pinky promise.

### Live Examples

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

## 🧪 Running Tests

```bash
# Run the complete 5-stage verification pipeline:
# Stage 1: Ruff lint & format checks
# Stage 2: LeetCode tests
# Stage 3: Codeforces tests
# Stage 4: CodeChef tests
# Stage 5: Full health & regression suite
python scripts/run_tests.py

# Or run pytest directly
pytest -v
```

All 92 tests run **100% offline** via `httpx.MockTransport` and mocked services — fast and flake-free.

### Optional Live Smoke Tests

> ⚠️ These hit real upstream APIs — do NOT run in CI.

```bash
python scripts/smoke_codeforces.py Benq
python scripts/smoke_leetcode.py cpcs
python scripts/smoke_codechef.py nachia
```

---

## 🧹 Linting

```bash
ruff check .           # Check for lint issues
ruff format --check .  # Verify formatting
ruff format .          # Auto-format everything
```

---

## ⚙️ Configuration

Settings come from environment variables (or a local `.env` file — **never committed**).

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
| `BETTERSTACK_SOURCE_TOKEN` | — | Optional Better Stack token (enables telemetry) |
| `BETTERSTACK_INGESTING_HOST` | `in.logs.betterstack.com` | Better Stack ingestion host |
| `GITHUB_WEBHOOK_SECRET` | — | GitHub App webhook secret (required in `production`) |
| `GITHUB_WEBHOOK_MAX_EVENTS` | `100` | Max recent webhook events held in memory |

> No paid API keys or auth secrets needed — only public endpoints are queried.

---

## 🏗️ Architecture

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

All exceptions are mapped cleanly at the API boundary via `_fetch_profile_or_raise()`.

### Adding a New Platform (Super Clean)

1. Create `app/integrations/coding/<platform>/` with:
   - `schemas.py` — Pydantic models for the raw API response
   - `client.py` — async HTTP client using the shared `httpx.AsyncClient`
   - `adapter.py` — `adapt(raw) → CodingProfile` pure function
   - `platform.py` — wires client + adapter, implements `CodingPlatform`
2. Register in `app/services/coding.py`:
   ```python
   _PLATFORM_REGISTRY: dict[str, type[CodingPlatform]] = {
       "codeforces": CodeforcesPlatform,
       "leetcode": LeetCodePlatform,
       "codechef": CodeChefPlatform,
       "newplatform": NewPlatformPlatform,  # ← drop it here
   }
   ```
3. Add the platform literal to `SupportedPlatform` in `app/api/v1/coding.py`.
4. Add offline tests in `tests/integrations/coding/test_<platform>.py`.

> Zero changes to existing platforms or `CodingProfile` required. Plug & play.

---

## 💸 Free-Tier Deployment

CurLi is engineered from top to bottom to run at **`$0/month` on free-tier infrastructure** — no paid servers, no paid cache clusters, and no paid monitoring plans (unless someone sponsors the project 💜).

| Component | Free-Tier Choice |
|-----------|-----------------|
| **Compute** | [Render](https://render.com) Free Plan (`render.yaml` + `Dockerfile`) |
| **Caching** | Bounded in-process `ProfileTTLCache` (zero Redis cost until multi-instance scaling) |
| **Observability** | [Better Stack](https://betterstack.com) Free Tier (telemetry + 4 uptime monitors) |
| **Keep-Alive & CI** | GitHub Actions free minutes |

### Production Files

- **Dockerfile:** [`backend/Dockerfile`](Dockerfile) — `python:3.12-slim` running `uvicorn` on `$PORT`
- **Blueprint:** [`render.yaml`](../render.yaml) — Render free plan, auto-deploy on push

### Keep-Alive & Cold Starts

Render's free tier spins down after 15 minutes of inactivity. To keep it warm at `$0`:
- **Better Stack** pings `/health` every 3 minutes
- **GitHub Actions** ([`render-keepalive.yml`](../.github/workflows/render-keepalive.yml)) pings `/health` every ~5 minutes as a backup

> **Heads up:** If the instance still naps during a quiet stretch, the first request may take ~30s to wake up. That's free-tier life! ☕

---

## 🤖 CI

GitHub Actions runs on every push and PR to `main`/`master` (for free, of course):

1. Install dependencies (with `pip` caching)
2. `ruff check .` — lint
3. `ruff format --check .` — formatting
4. `pytest -v --tb=short` — full 92-test suite

See [`.github/workflows/backend-ci.yml`](../.github/workflows/backend-ci.yml). Zero secrets required.

---

## 🤝 Contributing

Jump into the [Contributing Guide](../CONTRIBUTING.md) and [Code of Conduct](../CODE_OF_CONDUCT.md) in the repo root.

---

## 📄 License

[MIT](../LICENSE)
