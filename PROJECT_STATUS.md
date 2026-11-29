# 📊 CurLi — Project Status

> Living document tracking progress, architecture decisions, and what's next.

**Last updated:** November 2026

---

## Current Stats

| Metric | Value |
|--------|-------|
| **Tests** | 82 passing (fully offline) |
| **Lint** | Ruff check + format clean (49 files) |
| **Platforms** | Codeforces, LeetCode, CodeChef |
| **Uptime** | Monitored via Better Stack (4 endpoints) |
| **CI** | GitHub Actions (lint + test on every push/PR) |
| **Deployment** | Render (Docker, free tier, auto-deploy) |

---

## 📁 Repository Structure

```text
CurLi/
├── .github/
│   ├── dependabot.yml                  # Automated dependency updates
│   └── workflows/
│       ├── backend-ci.yml              # CI: ruff + pytest (Python 3.12)
│       └── render-keepalive.yml        # Cron ping to keep Render awake
├── README.md                           # Project overview & quick start
├── PROJECT_STATUS.md                   # This file
├── CONTRIBUTING.md                     # Contribution guidelines
├── CODE_OF_CONDUCT.md                  # Contributor Covenant
├── LICENSE                             # MIT License
├── render.yaml                         # Render deployment blueprint
└── backend/
    ├── Dockerfile                      # python:3.12-slim, uvicorn on $PORT
    ├── pyproject.toml                  # Dependencies & tool config
    ├── README.md                       # Detailed backend documentation
    ├── app/
    │   ├── main.py                     # FastAPI app, lifespan, CORS, routes
    │   ├── core/
    │   │   ├── config.py               # Pydantic Settings
    │   │   └── telemetry.py            # Better Stack log shipper
    │   ├── api/v1/coding.py            # POST /{platform}/preview routes
    │   ├── schemas/coding.py           # Request/response schemas
    │   ├── services/coding.py          # Service layer + TTL cache
    │   └── integrations/coding/
    │       ├── base.py                 # CodingPlatform Protocol
    │       ├── exceptions.py           # Error hierarchy (400/404/502/504)
    │       ├── models.py               # Canonical CodingProfile model
    │       ├── codeforces/             # REST API client
    │       ├── leetcode/               # GraphQL client
    │       └── codechef/               # HTML parser client
    ├── scripts/
    │   ├── run_tests.py                # 5-stage test pipeline
    │   └── smoke_*.py                  # Live network smoke tests
    └── tests/
        ├── conftest.py                 # Shared TestClient fixture
        ├── test_health.py              # Health endpoint tests
        ├── test_coding_api.py          # API route tests (mocked)
        ├── test_coding_service.py      # Cache & service unit tests
        ├── test_telemetry.py           # Telemetry unit tests
        └── integrations/coding/        # Platform-specific tests
```

---

## ✅ Completed

### Core Backend
- **FastAPI application** with lifespan-managed shared `httpx.AsyncClient` connection pool
- **Unified `CodingProfile` schema** — consistent response format across all platforms
- **Parameterized route** — `POST /api/v1/coding/{platform}/preview` with `Literal` validation
- **Deduplicated error handling** via `_fetch_profile_or_raise()` helper
- **CORS middleware** with configurable origins

### Platform Integrations
- **Codeforces** — `/user.info` REST API
- **LeetCode** — `matchedUser` + `userContestRanking` GraphQL queries
- **CodeChef** — HTML scraping with `html.parser.HTMLParser` (stack-based capture), star→rank mapping

### Performance & Observability
- **In-memory TTL cache** — bounded `OrderedDict` with configurable TTL and max size
- **Better Stack telemetry** — non-blocking `BetterStackShipper` shipping `api_request` and `deploy_boot` events
- **Uptime monitoring** — 4 Better Stack monitors (backend health + 3 platform previews) with status badges

### Testing & Code Quality
- **82 tests** — fully offline using `httpx.MockTransport` and mocked services
- **Ruff** — lint + format enforcement across all 49 files
- **5-stage test pipeline** — `scripts/run_tests.py` runs lint → format → platform tests → full regression

### CI/CD & Deployment
- **GitHub Actions CI** — runs on every push/PR to `main`
- **Render deployment** — Docker container, auto-deploy from GitHub
- **Keep-alive cron** — prevents Render free-tier spin-down
- **Dependabot** — automated dependency updates

### Documentation
- Root README with architecture overview, quick start, status badges
- Backend README with full API reference, examples, configuration
- Contributing guide and Code of Conduct
- MIT License

---

## 🔮 What's Next — Immediate

| Priority | Feature | Notes |
|----------|---------|-------|
| 🔴 High | **GitHub profile integration** | Repos, contributions, commit streaks, languages |
| 🔴 High | **Cross-platform aggregated endpoint** | All platform profiles in one API call |
| 🟡 Medium | **User accounts & auth** | Firebase / Supabase, persistent profiles |
| 🟡 Medium | **Database layer** | PostgreSQL for user data, solve history, streaks |
| 🟡 Medium | **Redis distributed cache** | Needed for horizontal scaling |
| 🟢 Low | **Rate limiting** | Per-IP or per-key throttling at the API layer |

---

## 📱 The Vision — CurLi Flutter App

> **The end goal: a full-fledged Flutter app that becomes the one place every competitive programmer checks daily.**

### Core Features

#### 🏆 Cross-Platform Leaderboards
- Unified ranking system that combines stats from **Codeforces + LeetCode + CodeChef + GitHub**
- Weighted scoring algorithm (rating, problems solved, contest participation, GitHub contributions)
- Global leaderboard, friends leaderboard, and college/org leaderboards
- Filter by platform, time range, and region

#### 🔥 Solve Streaks
- Track daily problem-solving activity **across all platforms** in one place
- Streak counter with longest-streak records
- Streak freeze mechanism (like Duolingo)
- Daily solve targets and progress tracking
- Push notification reminders to keep the streak alive

#### 🐙 GitHub Deep Tracking
- Full GitHub profile integration — not just stars, but **contributions, commit streaks, top languages, repo activity**
- Contribution heatmap synced with coding platform activity
- Track open-source contributions alongside competitive programming progress

#### ⚔️ 1v1 Challenges
- Challenge a friend (or get matched with a random opponent)
- System picks a random competitive programming question (from a curated pool or platform API)
- Timed head-to-head — both players solve the same problem, fastest correct solution wins
- ELO-style rating for challenge matches
- Challenge history and win/loss stats

#### 👤 Profile & Social
- Beautiful unified profile card — all platforms, all stats, one view
- Shareable profile cards (image export for social media / LinkedIn)
- Friends & following system
- Activity feed — see what your friends are solving

#### 🎮 Gamification
- Achievement badges (100-day streak, first 1v1 win, reached Expert on CF, etc.)
- Weekly and monthly challenges
- Team competitions and tournaments
- XP system with levels

### Tech Stack (Planned)

| Layer | Technology | Notes |
|-------|-----------|-------|
| **Mobile + Web** | Flutter (Dart) | Single codebase for iOS, Android, Web |
| **State Management** | Riverpod / Bloc | TBD |
| **Backend API** | FastAPI (Python) | ✅ Already built — CurLi backend |
| **Auth** | Firebase Auth / Supabase | Google, GitHub OAuth |
| **Database** | PostgreSQL + Redis | User data, leaderboards, caching |
| **Push Notifications** | Firebase Cloud Messaging | Streak reminders, challenge invites |
| **Hosting** | Render / Railway / GCP | Backend already on Render |

### App Architecture (High-Level)

```
Flutter App (iOS / Android / Web)
  │
  ├── Auth (Firebase / Supabase)
  │
  ├── CurLi Backend API (FastAPI)
  │     ├── /api/v1/coding/{platform}/preview    ← ✅ exists
  │     ├── /api/v1/coding/aggregate              ← planned
  │     ├── /api/v1/github/{username}/profile      ← planned
  │     ├── /api/v1/leaderboard                    ← planned
  │     ├── /api/v1/streaks/{user_id}              ← planned
  │     ├── /api/v1/challenges                     ← planned
  │     └── /api/v1/users                          ← planned
  │
  ├── PostgreSQL
  │     ├── users, profiles, streaks
  │     ├── challenges, matches, results
  │     └── leaderboard snapshots
  │
  └── Redis
        ├── Profile TTL cache (upgraded from in-memory)
        └── Real-time leaderboard sorted sets
```

---

## 🏗️ Architecture Decisions

| Decision | Rationale |
|----------|-----------|
| `html.parser.HTMLParser` over regex for CodeChef | More robust, handles nested tags via stack-based captures |
| In-process TTL cache over Redis | Zero infrastructure for single-instance; Redis upgrade path documented |
| Parameterized `/{platform}/preview` route | Avoids route duplication; `Literal` type validates at framework level |
| Shared `httpx.AsyncClient` via lifespan | Connection pooling, proper cleanup on shutdown |
| Better Stack over self-hosted metrics | Zero ops overhead, free tier sufficient for current scale |
