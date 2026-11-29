<div align="center">

# 🔗 CurLi

**Your coding profile, at a glance.**

Aggregate competitive programming profiles from **Codeforces**, **LeetCode**, and **CodeChef** into a single, normalized API.

<p>
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg" alt="Render Keep-Alive"></a>
  <img src="https://img.shields.io/badge/Tests-82%20passed-success" alt="Tests Passed">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
</p>

<p>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Codeforces-Live-1F8ACB?logo=codeforces&logoColor=white" alt="Codeforces">
  <img src="https://img.shields.io/badge/LeetCode-Live-FFA116?logo=leetcode&logoColor=white" alt="LeetCode">
  <img src="https://img.shields.io/badge/CodeChef-Live-5B4638?logo=codechef&logoColor=white" alt="CodeChef">
</p>

[Live API Docs](https://backend-hqiz.onrender.com/docs) · [Backend Details](backend/README.md) · [Project Status](PROJECT_STATUS.md) · [Contributing](CONTRIBUTING.md)

</div>

---

## ✨ What is CurLi?

CurLi is an open-source REST API that lets you fetch any competitive programmer's profile from multiple platforms through a **single, unified JSON schema**. No API keys required.

```bash
# Fetch a Codeforces profile
curl -s -X POST https://backend-hqiz.onrender.com/api/v1/coding/codeforces/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "Benq"}' | python -m json.tool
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

---

## 🟢 Live Service Status

| Service | Status | Interval |
|---------|--------|----------|
| **Backend API** `/health` | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35zqg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | 3 min |
| **Codeforces** `/preview` | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35ztg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | 5 min |
| **LeetCode** `/preview` | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35zth.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | 5 min |
| **CodeChef** `/preview` | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35ztk.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | 5 min |

---

## 🏗️ Architecture

```
Client (curl / frontend / bot)
  │
  ▼
FastAPI Backend  ──→  POST /api/v1/coding/{platform}/preview
  │
  ├── ProfileTTLCache (in-memory, bounded)
  │
  ├── Codeforces  ──→  REST API (user.info)
  ├── LeetCode    ──→  GraphQL API (matchedUser)
  └── CodeChef    ──→  HTML scraping (HTMLParser)
         │
         ▼
   Normalized CodingProfile JSON
```

> Every platform returns the **same schema**: `platform`, `username`, `display_name`, `avatar_url`, `rating`, `max_rating`, `rank`, `max_rank`, `profile_url`.

---

## 🚀 Quick Start

```bash
# 1. Clone the repo
git clone https://github.com/0xJustShipIt/CurLi.git
cd CurLi/backend

# 2. Create virtual environment
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install dependencies
pip install -e ".[dev]"

# 4. Start the dev server
uvicorn app.main:app --reload
# → http://localhost:8000/docs
```

See the [Backend README](backend/README.md) for full API docs, configuration, deployment, and testing instructions.

---

## 📂 Project Structure

| Path | Description |
|------|-------------|
| [`backend/`](backend/README.md) | FastAPI service — integrations, caching, telemetry, tests, CI |
| [`render.yaml`](render.yaml) | Render deployment blueprint |
| [`.github/workflows/`](.github/workflows/) | CI pipeline + keep-alive cron |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | Detailed progress tracker |

---

## 🗺️ Roadmap

### ✅ Phase 1 — Backend API (Done)
- [x] Codeforces integration (REST API)
- [x] LeetCode integration (GraphQL)
- [x] CodeChef integration (HTML scraping)
- [x] In-memory TTL cache with bounded size
- [x] Better Stack telemetry & uptime monitoring
- [x] CI/CD with GitHub Actions + Render

### 🔨 Phase 2 — Expand & Connect
- [ ] GitHub profile integration (repos, contributions, streaks, languages)
- [ ] Cross-platform aggregated endpoint (all profiles in one call)
- [ ] User accounts with auth (Firebase / Supabase)
- [ ] Database layer for persistent profiles & history
- [ ] Redis distributed cache for horizontal scaling

### 📱 Phase 3 — Flutter App
- [ ] Flutter mobile + web app (single codebase)
- [ ] Unified dashboard — all platform stats at a glance
- [ ] **Cross-platform leaderboards** — rank users across Codeforces, LeetCode, CodeChef, and GitHub combined
- [ ] **Solve streaks** — track daily solves across all platforms, maintain streak counters
- [ ] **GitHub deep tracking** — contributions, commit streaks, top languages, repo stats
- [ ] **1v1 Challenges** — challenge friends with a random competitive programming question, timed head-to-head
- [ ] Profile cards — shareable, beautiful profile summary images
- [ ] Push notifications — streak reminders, challenge invites, rating changes

### 🚀 Phase 4 — Social & Gamification
- [ ] Friends & following system
- [ ] Global & friends-only leaderboards
- [ ] Achievement badges (100-day streak, first 1v1 win, etc.)
- [ ] Weekly/monthly challenges & tournaments
- [ ] Team competitions

---

## 🤝 Contributing

We welcome contributions! Please read our [Contributing Guide](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md) before getting started.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

Made with ❤️ by [0xJustShipIt](https://github.com/0xJustShipIt)

</div>


See the [Backend README](backend/README.md) for full API docs, configuration, deployment, and testing instructions.

---

## 📂 Project Structure

| Path | Description |
|------|-------------|
| [`backend/`](backend/README.md) | FastAPI service — integrations, caching, telemetry, tests, CI |
| [`render.yaml`](render.yaml) | Render deployment blueprint |
| [`.github/workflows/`](.github/workflows/) | CI pipeline + keep-alive cron |
| [`PROJECT_STATUS.md`](PROJECT_STATUS.md) | Detailed progress tracker |

---

## 🗺️ Roadmap

### ✅ Phase 1 — Backend API (Done)
- [x] Codeforces integration (REST API)
- [x] LeetCode integration (GraphQL)
- [x] CodeChef integration (HTML scraping)
- [x] In-memory TTL cache with bounded size
- [x] Better Stack telemetry & uptime monitoring
- [x] CI/CD with GitHub Actions + Render

### 🔨 Phase 2 — Expand & Connect
- [ ] GitHub profile integration (repos, contributions, streaks, languages)
- [ ] Cross-platform aggregated endpoint (all profiles in one call)
- [ ] User accounts with auth (Firebase / Supabase)
- [ ] Database layer for persistent profiles & history
- [ ] Redis distributed cache for horizontal scaling

### 📱 Phase 3 — Flutter App
- [ ] Flutter mobile + web app (single codebase)
- [ ] Unified dashboard — all platform stats at a glance
- [ ] **Cross-platform leaderboards** — rank users across Codeforces, LeetCode, CodeChef, and GitHub combined
- [ ] **Solve streaks** — track daily solves across all platforms, maintain streak counters
- [ ] **GitHub deep tracking** — contributions, commit streaks, top languages, repo stats
- [ ] **1v1 Challenges** — challenge friends with a random competitive programming question, timed head-to-head
- [ ] Profile cards — shareable, beautiful profile summary images
- [ ] Push notifications — streak reminders, challenge invites, rating changes

### 🚀 Phase 4 — Social & Gamification
- [ ] Friends & following system
- [ ] Global & friends-only leaderboards
- [ ] Achievement badges (100-day streak, first 1v1 win, etc.)
- [ ] Weekly/monthly challenges & tournaments
- [ ] Team competitions

---

## 🤝 Contributing

We welcome contributions! Please read our [Contributing Guide](CONTRIBUTING.md) and [Code of Conduct](CODE_OF_CONDUCT.md) before getting started.

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

Made with ❤️ by [0xJustShipIt](https://github.com/0xJustShipIt)

</div>