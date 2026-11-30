<div align="center">

<img src="assets/logo.png" alt="CurLi Logo" width="88" />

# 📊 CurLi — Project Status & Vision

**Living document · Last updated November 2026**

</div>

<br>

---

## 📈 Current State — At a Glance

| | Metric | Status |
|:--:|--------|--------|
| ✅ | **Tests** | 92 passing (fully offline, zero network calls) |
| ✅ | **Code Quality** | Ruff lint + format clean across 54 files |
| ✅ | **Platforms** | Codeforces • LeetCode • CodeChef • GitHub (Webhooks) |
| ✅ | **Uptime** | 5 Better Stack monitors (backend + 3 coding platforms + GitHub webhooks) |
| ✅ | **CI/CD** | GitHub Actions → Render auto-deploy on every push |
| ✅ | **Docs** | README, Backend README, Contributing, CoC, MIT License |
| 💰 | **Infrastructure Budget** | **100% Free-Tier (`$0/month`)** — no paid services unless sponsored |

<br>

---

## 📁 Repository Map

```
CurLi/
│
├── 📄 README.md                        # You are here
├── 📊 PROJECT_STATUS.md                # This file — status & vision
├── 🤝 CONTRIBUTING.md                  # How to contribute
├── 📜 CODE_OF_CONDUCT.md              # Contributor Covenant v2.1
├── ⚖️  LICENSE                          # MIT
├── 🔧 render.yaml                      # Render deployment blueprint
│
├── .github/
│   ├── dependabot.yml                  # Auto dependency updates
│   └── workflows/
│       ├── backend-ci.yml              # Ruff + pytest on push/PR
│       └── render-keepalive.yml        # Ping /health every ~3 min
│
└── backend/                            # ← THE BRAIN
    ├── Dockerfile                      # python:3.12-slim, uvicorn
    ├── pyproject.toml                  # Deps + Ruff/pytest config
    ├── README.md                       # Full API docs
    │
    ├── app/
    │   ├── main.py                     # FastAPI app + lifespan
    │   ├── core/
    │   │   ├── config.py               # Pydantic Settings (env vars)
    │   │   ├── docs_theme.py           # Scalar API docs + pastel caffeine theme
    │   │   └── telemetry.py            # Better Stack log shipper
    │   ├── api/v1/
    │   │   ├── coding.py               # POST /{platform}/preview
    │   │   └── webhooks.py             # POST /webhooks/github + GET /recent
    │   ├── schemas/
    │   │   ├── coding.py               # Coding profile Pydantic models
    │   │   └── webhooks.py             # GitHub webhook Pydantic models
    │   ├── services/
    │   │   ├── coding.py               # Service layer + TTL cache
    │   │   └── github_webhooks.py      # HMAC verify, normalize, ring buffer
    │   └── integrations/coding/
    │       ├── base.py                 # CodingPlatform Protocol
    │       ├── exceptions.py           # Error hierarchy
    │       ├── models.py               # Canonical CodingProfile
    │       ├── codeforces/             # REST API → CodingProfile
    │       ├── leetcode/               # GraphQL → CodingProfile
    │       └── codechef/               # HTML scrape → CodingProfile
    │
    ├── tests/                          # 92 tests, all offline
    └── scripts/
        ├── run_tests.py                # 5-stage verification pipeline
        └── smoke_*.py                  # Live API smoke tests
```

<br>

---

## ✅ What's Built & Working

### 🔌 Backend API
- **FastAPI** app with lifespan-managed shared `httpx.AsyncClient` connection pool
- **Unified `CodingProfile` schema** — every platform returns the exact same JSON shape
- **Parameterized route** — `POST /api/v1/coding/{platform}/preview` with `Literal` type validation
- **Deduplicated error handling** — single `_fetch_profile_or_raise()` helper maps exceptions → HTTP codes
- **CORS middleware** — configurable origins for frontend integration

### 🌐 Platform Integrations
| Platform | Method | Key Details |
|----------|--------|-------------|
| **Codeforces** | REST API (`/user.info`) | Official public API, no auth needed |
| **LeetCode** | GraphQL (`matchedUser`, `userContestRanking`) | Public endpoint, no auth needed |
| **CodeChef** | HTML scraping (`HTMLParser`) | No free API — parses profile page, stack-based tag capture, star→rank mapping |

### ⚡ Performance & Observability
- **In-memory TTL cache** — bounded `OrderedDict` with configurable TTL (default 5 min) and max size (default 512)
- **Better Stack telemetry** — non-blocking shipper sending `api_request` and `deploy_boot` JSON events
- **Uptime monitoring** — 5 endpoints monitored 24/7, status badges in README

### 🐙 GitHub App Webhooks
- **Signed ingestion** — `POST /api/v1/webhooks/github` verifies `X-Hub-Signature-256` (HMAC-SHA256)
- **Live event buffer** — `GET /api/v1/webhooks/github/recent` exposes normalized `push`, `pull_request`, `issues`, and `ping` events
- **Telemetry** — ships structured `github_webhook` events to Better Stack

### 🧪 Testing & Quality
- **92 tests** — fully offline using `httpx.MockTransport` and mocked services
- **Ruff** — lint + format enforcement, 100-char line length, clean across all 54 files
- **5-stage pipeline** — `scripts/run_tests.py`: ruff check → ruff format → LeetCode tests → CF tests → CC tests → full regression

### 🚀 CI/CD & Deployment
- **GitHub Actions CI** — lint + test on every push and PR to `main`
- **Render** — Docker-based auto-deploy, free tier
- **Keep-alive cron** — GitHub Actions pings `/health` every ~3 min to prevent cold starts
- **Dependabot** — automated dependency updates for Python packages and GitHub Actions

<br>

---

## 🔮 Immediate Next Steps

| Priority | Feature | What It Involves |
|:--------:|---------|-----------------|
| 🔴 | **GitHub profile integration** | GitHub REST/GraphQL API — repos, stars, contributions, commit streaks, top languages |
| 🔴 | **Cross-platform aggregated endpoint** | `POST /api/v1/coding/aggregate` — all platforms in one call |
| 🟡 | **User accounts & auth** | Firebase Auth or Supabase — Google/GitHub OAuth |
| 🟡 | **Database layer** | PostgreSQL for persistent user data, solve history, streaks |
| 🟡 | **Redis cache upgrade** | Replace in-memory TTL cache for multi-instance scaling |
| 🟢 | **Rate limiting** | Per-IP throttling at the API layer |

<br>

---

<br>

<div align="center">

# 📱 The Vision — CurLi App

### *The one place every competitive programmer opens daily.*

**Flutter · iOS · Android · Web**

</div>

<br>

CurLi isn't just an API — the endgame is a **full-fledged Flutter app** that brings together everything a competitive programmer cares about into one beautiful, addictive experience.

<br>

### 🏆 Cross-Platform Leaderboards

> *Who's the best all-rounder? Not just on one platform — across ALL of them.*

- **Unified ranking** that combines Codeforces rating + LeetCode problems + CodeChef stars + GitHub contributions
- **Weighted scoring algorithm** — contest ratings, problems solved, participation frequency, open-source work
- **Multiple leaderboard types:**
  - 🌍 Global — compete with the world
  - 👥 Friends — just your circle
  - 🏫 College / Organization — represent your team
- **Filters** — by platform, time range (weekly/monthly/all-time), region
- **Live updates** — leaderboard refreshes as people solve and compete

<br>

### 🔥 Solve Streaks

> *Like Duolingo streaks, but for competitive programming.*

- **Unified daily tracker** — counts solves across Codeforces, LeetCode, CodeChef, and GitHub in ONE streak
- **Streak counter** with longest-streak records and personal bests
- **Streak freeze** — miss a day? Use a freeze (earned or purchased) to protect your streak
- **Daily targets** — set custom goals (e.g., "2 problems/day") and track progress
- **Push notifications** — *"You're 1 problem away from 100 days! Don't break it 🔥"*
- **Heatmap visualization** — GitHub-style contribution grid showing your coding activity

<br>

### 🐙 GitHub Deep Tracking

> *Your open-source life, side by side with your competitive programming journey.*

Not just stars and followers — CurLi tracks what actually matters:

- **Contribution streaks** — longest commit streak, active days
- **Top languages** — across all repos, weighted by recent activity
- **Repo activity** — stars, forks, PRs opened/merged
- **Contribution heatmap** — synced and overlaid with coding platform activity
- **Open-source score** — quantified impact across the ecosystem

<br>

### ⚔️ 1v1 Challenges

> *Think you're faster? Prove it.*

The killer feature. Head-to-head coding battles:

- **Challenge a friend** or get **matched with a random opponent** at your skill level
- **Random question** — system picks a CP problem from a curated pool (or pulls from platform APIs)
- **Timed battle** — both players see the same problem, same timer. Fastest correct solution wins.
- **ELO rating system** — separate challenge rating that goes up/down based on wins and opponent strength
- **Challenge history** — full win/loss record, stats, replays
- **Formats:**
  - ⚡ Speed Round — 1 easy problem, 5 min
  - 🧠 Strategy Round — 1 medium problem, 15 min
  - 🏔️ Endurance — 3 problems, 45 min

<br>

### 👤 Unified Profile Cards

> *One card to flex them all.*

- **Beautiful profile card** — all platforms, all ratings, all stats in one glanceable view
- **Shareable** — export as image for Twitter, LinkedIn, Discord, WhatsApp
- **Customizable** — choose which platforms to show, pick themes/colors
- **Embeddable** — use as GitHub README badge or portfolio widget

<br>

### 🎮 Gamification & Social

> *Make grinding fun.*

- **Achievement badges:**
  - 🔥 `Inferno` — 100-day solve streak
  - ⚔️ `Duelist` — win your first 1v1 challenge
  - 🌟 `Rising Star` — reach Expert on Codeforces
  - 🐙 `Open Sourcerer` — 500 GitHub contributions
  - 🏆 `All-Rounder` — active on 3+ platforms
- **XP & Levels** — earn XP from solves, streaks, challenges, contributions
- **Weekly challenges** — platform-wide events with prizes/badges
- **Monthly tournaments** — bracket-style 1v1 tournament
- **Team competitions** — form teams, compete in org-level leaderboards

<br>

---

<br>

## 🛠️ Planned Tech Stack

| Layer | Tech | Why |
|:------|:-----|:----|
| **App** | Flutter (Dart) | Single codebase → iOS, Android, Web |
| **State** | Riverpod / Bloc | TBD — will decide during Flutter phase |
| **Backend** | FastAPI (Python) | ✅ Already built and deployed |
| **Auth** | Firebase Auth / Supabase | Google + GitHub OAuth, JWT tokens |
| **Database** | PostgreSQL | Users, profiles, streaks, challenges, leaderboards |
| **Cache** | Redis | TTL cache upgrade + real-time leaderboard sorted sets |
| **Notifications** | Firebase Cloud Messaging | Streak reminders, challenge invites, rating alerts |
| **Hosting** | Render → GCP/AWS | Backend already on Render, scale when needed |
| **Monitoring** | Better Stack | ✅ Already set up — telemetry + uptime |

<br>

## 🏛️ Full System Architecture (Planned)

```
┌──────────────────────────────────────────────────────────┐
│                   Flutter App                            │
│              (iOS · Android · Web)                       │
│                                                          │
│  ┌──────────┐  ┌──────────┐  ┌───────┐  ┌───────────┐  │
│  │Dashboard │  │Leaderboard│  │Streaks│  │ 1v1       │  │
│  │  View    │  │  View    │  │ View  │  │ Challenge │  │
│  └────┬─────┘  └────┬─────┘  └───┬───┘  └─────┬─────┘  │
│       └──────────────┴────────────┴────────────┘        │
│                        │                                 │
└────────────────────────┼─────────────────────────────────┘
                         │  HTTPS / JWT
                         ▼
┌────────────────────────────────────────────────────────────┐
│                 CurLi Backend (FastAPI)                     │
│                                                            │
│  Existing (✅)                    Planned (🔮)             │
│  ─────────────                    ───────────              │
│  POST /{platform}/preview         POST /aggregate          │
│  GET  /health                     GET  /leaderboard        │
│                                   GET  /streaks/{user}     │
│                                   POST /challenges         │
│                                   CRUD /users              │
│                                   GET  /github/{user}      │
│                                                            │
│  ┌─────────────┐  ┌──────────┐  ┌──────────────────────┐  │
│  │ TTL Cache   │  │ Telemetry│  │ Platform Registry    │  │
│  │ (→ Redis)   │  │ (Better  │  │ CF · LC · CC · GH    │  │
│  │             │  │  Stack)  │  │                      │  │
│  └──────┬──────┘  └──────────┘  └──────────┬───────────┘  │
│         │                                   │              │
└─────────┼───────────────────────────────────┼──────────────┘
          │                                   │
          ▼                                   ▼
   ┌──────────┐                     ┌──────────────────┐
   │  Redis   │                     │ External APIs    │
   │          │                     │                  │
   │ • Cache  │                     │ • CF REST API    │
   │ • Sorted │                     │ • LC GraphQL     │
   │   Sets   │                     │ • CC HTML scrape │
   └──────────┘                     │ • GitHub API     │
          │                         └──────────────────┘
          │
   ┌──────────────┐    ┌──────────────┐
   │ PostgreSQL   │    │ Firebase     │
   │              │    │              │
   │ • users      │    │ • Auth (JWT) │
   │ • profiles   │    │ • Push notif │
   │ • streaks    │    │ • FCM tokens │
   │ • challenges │    │              │
   │ • matches    │    └──────────────┘
   │ • leaderboard│
   └──────────────┘
```

<br>

---

## 🏗️ Architecture Decisions & Infrastructure Policy

> **Cost Constraint Policy:** CurLi is strictly built, hosted, and operated on **free-tier services (`$0/month`)** across all layers (compute, observability, CI/CD, and planned auth/database/cache tiers). Paid infrastructure upgrades will only be introduced if funded through external sponsorship.

| Decision | Rationale |
|:---------|:----------|
| `HTMLParser` over regex for CodeChef | Stack-based tag capture handles nested HTML reliably |
| In-memory TTL cache (for now) | Zero infrastructure cost for single-instance free tier; Redis upgrade path documented |
| `/{platform}/preview` parameterized route | Avoids duplication; `Literal` type validates at framework level |
| Shared `httpx.AsyncClient` via lifespan | Connection pooling + proper cleanup on shutdown |
| Better Stack for observability | Zero ops overhead, free tier covers current telemetry & uptime needs |
| Flutter for the app | Single codebase for iOS + Android + Web; minimizes dev overhead |
| Free-tier managed Auth/DB (planned) | Firebase/Supabase + Postgres free tiers keep operational cost at `$0` |

<br>

---

<div align="center">
<br>

**📋 This is a living document. Updated as CurLi evolves.**

**Star the repo ⭐ · [Contribute](CONTRIBUTING.md) · [Read the API docs](backend/README.md)**

</div>
