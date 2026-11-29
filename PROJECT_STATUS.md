# CurLi — Project Status & Architecture Notes

> Snapshot of the repository structure, completed work, remaining items, and future improvements.

---

## 1. File Structure

```text
CurLi/
├── .github/
│   ├── dependabot.yml                  # Automated Python & GitHub Actions dependency updates
│   └── workflows/
│       ├── backend-ci.yml              # CI: ruff check, ruff format --check, pytest (Python 3.12)
│       └── render-keepalive.yml        # Cron ping every ~5 min to keep Render free tier awake
├── PROJECT_STATUS.md                   # Project status & architecture notes
├── README.md                           # Root project overview & quick start
├── render.yaml                         # Render Docker deployment blueprint (free plan, Singapore)
└── backend/
    ├── Dockerfile                      # python:3.12-slim container running uvicorn on $PORT
    ├── pyproject.toml                  # Dependencies (FastAPI, httpx, Pydantic) & Ruff/Pytest config
    ├── README.md                       # Detailed backend setup, API examples, architecture, CI docs
    ├── app/
    │   ├── main.py                     # FastAPI app factory, lifespan HTTP pool/cache/telemetry, CORS, /health, / -> /docs
    │   ├── core/
    │   │   ├── config.py               # Pydantic Settings (URLs, timeout, CORS, cache, Better Stack)
    │   │   └── telemetry.py            # Non-blocking BetterStackShipper for API & deploy logs
    │   ├── api/v1/coding.py            # POST /api/v1/coding/{codeforces,leetcode,codechef}/preview
    │   ├── schemas/coding.py           # Public API schemas (CodingProfileRequest, CodingProfileResponse, ErrorResponse)
    │   ├── services/coding.py          # CodingService, ProfileTTLCache, & _PLATFORM_REGISTRY
    │   └── integrations/coding/
    │       ├── base.py                 # CodingPlatform Protocol
    │       ├── exceptions.py           # Internal exception hierarchy (400, 404, 502, 504)
    │       ├── models.py               # Canonical CodingProfile model
    │       ├── codeforces/             # Official REST API client, schemas, adapter, platform
    │       ├── leetcode/               # Public GraphQL client, schemas, adapter, platform
    │       └── codechef/               # Public HTML parser client, schemas, adapter, platform
    ├── scripts/
    │   ├── run_tests.py                # 5-stage local verification runner (ruff + pytest)
    │   └── smoke_{codeforces,leetcode,codechef}.py  # Live network smoke scripts (non-CI)
    └── tests/
        ├── conftest.py                 # Shared FastAPI TestClient fixture (with lifespan)
        ├── test_health.py              # /health tests
        ├── test_coding_api.py          # API route tests (mocked CodingService)
        ├── test_coding_service.py      # Unit tests for ProfileTTLCache & CodingService caching
        ├── test_telemetry.py           # Unit tests for BetterStackShipper
        └── integrations/coding/        # Unit tests for Codeforces, LeetCode, and CodeChef
```

---

## 2. What Has Been Done

* **Core FastAPI Backend & Normalized Schema**
  * `backend/app/main.py` exposes `/health`, `/docs` (Swagger UI), and `/api/v1/coding/...` routes, with `CORSMiddleware` and a lifespan-managed shared `httpx.AsyncClient` connection pool.
  * `backend/app/integrations/coding/models.py` and `backend/app/schemas/coding.py` define a unified `CodingProfile` / `CodingProfileResponse` contract (`platform`, `username`, `display_name`, `avatar_url`, `rating`, `max_rating`, `rank`, `max_rank`, `profile_url`) and standardized `ErrorResponse`.
  * `backend/app/integrations/coding/exceptions.py` maps platform failures cleanly to HTTP `400`, `404`, `502`, and `504` via a shared `_fetch_profile_or_raise()` helper in `backend/app/api/v1/coding.py`.
* **In-Memory TTL Caching**
  * `backend/app/services/coding.py` includes `ProfileTTLCache` (bounded `OrderedDict` with configurable `PROFILE_CACHE_TTL_SECONDS` and `PROFILE_CACHE_MAX_SIZE`) to reduce upstream rate-limit pressure.
* **Three Live Platform Integrations**
  * **Codeforces** (`backend/app/integrations/coding/codeforces/`): Uses `/user.info` REST API.
  * **LeetCode** (`backend/app/integrations/coding/leetcode/`): Uses public GraphQL (`matchedUser`, `userContestRanking`, `userContestRankingHistory`).
  * **CodeChef** (`backend/app/integrations/coding/codechef/`): Fetches `/users/{username}` HTML, parses profile fields using `html.parser.HTMLParser`, and maps `stars` to `"<N> Star"` in `rank`.
* **Parameterized Coding Route & API Parity**
  * `backend/app/api/v1/coding.py` consolidates all platform previews into `POST /api/v1/coding/{platform}/preview` (`SupportedPlatform = Literal["codeforces", "leetcode", "codechef"]`).
* **Testing & Code Quality**
  * `pytest -q` passes **82 tests** offline (including Codeforces, LeetCode, CodeChef, unsupported-platform API validation, cache, and telemetry tests).
  * `ruff check .` and `ruff format --check .` pass cleanly across all 49 files.
* **Observability, CI/CD & Deployment**
  * `.github/workflows/backend-ci.yml` runs Ruff + Pytest on pushes and PRs.
  * `backend/Dockerfile` + `render.yaml` deploy the backend to Render, with `.github/workflows/render-keepalive.yml` pinging `/health`.
  * **Better Stack Telemetry & Uptime:** `BetterStackShipper` (`backend/app/core/telemetry.py`) and `track_requests` middleware ship structured `api_request` and `deploy_boot` events to Better Stack; live uptime monitors track `/health` and all 3 `/preview` endpoints with status badges in `README.md`.

---

## 3. What Is Left

* **GitHub Integration:** Listed as `"Coming soon"` in `backend/app/main.py` and referenced in `backend/app/services/coding.py`.
* **Cross-Platform / Aggregated Endpoint:** `backend/app/services/coding.py` notes it is the place for merging profiles across platforms; currently only single-platform `/preview` endpoints exist.
* **Distributed Caching (Multi-Instance):** Current `ProfileTTLCache` is in-process; add Redis if scaling horizontally across multiple instances.
* **Frontend / Client App & Persistence:** No frontend module, database, or user account/saved-profile layer exists yet (currently stateless preview endpoints only).

---

## 4. Completed Improvements

All previously identified code-quality and consistency items (shared `httpx.AsyncClient` lifespan pool, deduplicated API error handling, structured CodeChef HTML parsing, CORS middleware + `ProfileTTLCache`, aligned CodeChef `rank` semantics, parameterized `/coding/{platform}/preview` route, and full API test parity) are now implemented and verified.
