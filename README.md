<div align="center">

<img src="https://img.shields.io/badge/CurLi-Competitive%20Programming%20Profiles-blueviolet?style=for-the-badge" alt="CurLi">

# CurLi

### One API. Every Competitive Programmer. All Platforms.

Fetch profiles from **Codeforces**, **LeetCode** & **CodeChef** — normalized into a single JSON schema.<br>
No API keys. No auth. Just `POST` a username.

<br>

<a href="https://backend-hqiz.onrender.com/docs"><img src="https://img.shields.io/badge/🚀_Try_Live_API-Swagger_UI-009688?style=for-the-badge" alt="Try Live API"></a>

<br><br>

<a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
<a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg" alt="Render Keep-Alive"></a>
<img src="https://img.shields.io/badge/Tests-82%20passed-success" alt="Tests Passed">
<img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">

<br>

<img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+">
<img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI">
<img src="https://img.shields.io/badge/Flutter-Coming_Soon-02569B?logo=flutter&logoColor=white" alt="Flutter">

<br>

<img src="https://img.shields.io/badge/Codeforces-Live-1F8ACB?logo=codeforces&logoColor=white" alt="Codeforces">
<img src="https://img.shields.io/badge/LeetCode-Live-FFA116?logo=leetcode&logoColor=white" alt="LeetCode">
<img src="https://img.shields.io/badge/CodeChef-Live-5B4638?logo=codechef&logoColor=white" alt="CodeChef">
<img src="https://img.shields.io/badge/GitHub-Planned-181717?logo=github&logoColor=white" alt="GitHub">

<br><br>

[**Live API**](https://backend-hqiz.onrender.com/docs) &nbsp;•&nbsp; [**Backend Docs**](backend/README.md) &nbsp;•&nbsp; [**Project Status**](PROJECT_STATUS.md) &nbsp;•&nbsp; [**Contributing**](CONTRIBUTING.md)

</div>

<br>

---

<br>

## 💡 The Idea

> *"I check Codeforces for rating, LeetCode for problems solved, CodeChef for stars, GitHub for contributions... why isn't there ONE place for all of this?"*

**CurLi** solves that. Today it's an API. Tomorrow it's a full app with leaderboards, streaks, and 1v1 challenges.

<br>

## ⚡ See It in Action

```bash
curl -s -X POST https://backend-hqiz.onrender.com/api/v1/coding/codeforces/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "Benq"}'
```

Every platform returns the **exact same shape** — swap `codeforces` for `leetcode` or `codechef`:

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

<details>
<summary><b>🟧 LeetCode Example</b></summary>
<br>

```bash
curl -s -X POST https://backend-hqiz.onrender.com/api/v1/coding/leetcode/preview \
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
<summary><b>⭐ CodeChef Example</b></summary>
<br>

```bash
curl -s -X POST https://backend-hqiz.onrender.com/api/v1/coding/codechef/preview \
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

<br>

---

<br>

## 🟢 Service Status

| Endpoint | Status | Check Interval |
|:---------|:------:|:--------------:|
| Backend API — `/health` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35zqg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 3 min |
| Codeforces — `/preview` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35ztg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 5 min |
| LeetCode — `/preview` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35zth.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 5 min |
| CodeChef — `/preview` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35ztk.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 5 min |

> Monitored 24/7 by [Better Stack](https://betterstack.com). Alerts via email on downtime.

<br>

---

<br>

## 🚀 Quick Start

```bash
git clone https://github.com/0xJustShipIt/CurLi.git
cd CurLi/backend

python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -e ".[dev]"
uvicorn app.main:app --reload      # → http://localhost:8000/docs
```

> 📖 Full setup, config, and deployment docs → [**Backend README**](backend/README.md)

<br>

---

<br>

## 🏗️ How It Works

```
                    ┌─────────────────────────────────────┐
                    │         CurLi Backend (FastAPI)      │
                    │                                     │
  POST /codeforces  │  ┌─────────────┐  ┌──────────────┐ │
  POST /leetcode  ──┼─▶│  TTL Cache   │─▶│  Platform    │─┼──▶ Codeforces REST API
  POST /codechef    │  │  (in-memory) │  │  Registry    │─┼──▶ LeetCode GraphQL
                    │  └─────────────┘  └──────────────┘ │──▶ CodeChef HTML scrape
                    │         │                          │
                    │         ▼                          │
                    │  Normalized CodingProfile JSON      │
                    │  (same schema for every platform)   │
                    └─────────────────────────────────────┘
```

<br>

---

<br>

## 📂 Repo Structure

```
CurLi/
├── backend/              → FastAPI service (the brain)
│   ├── app/              → Routes, services, integrations
│   ├── tests/            → 82 offline tests
│   └── scripts/          → Test runner + smoke tests
├── render.yaml           → Render deployment config
├── .github/              → CI, keep-alive, Dependabot, PR & issue templates
├── CONTRIBUTING.md       → How to contribute
├── CODE_OF_CONDUCT.md    → Community guidelines
└── LICENSE               → MIT
```

<br>

---

<br>

## 🗺️ Roadmap

<table>
<tr><td>

### ✅ Phase 1 — API Foundation <sub><sup>DONE</sup></sub>

The backend is live and production-ready.

- [x] Codeforces integration (REST API)
- [x] LeetCode integration (GraphQL)
- [x] CodeChef integration (HTML scraping)
- [x] Unified `CodingProfile` response schema
- [x] In-memory TTL cache (bounded, configurable)
- [x] CORS middleware
- [x] Better Stack telemetry & uptime monitoring
- [x] CI/CD — GitHub Actions + Render auto-deploy
- [x] 82 tests, Ruff lint/format, full docs

</td><td>

### 🔨 Phase 2 — Expand & Connect <sub><sup>NEXT</sup></sub>

More platforms, persistent data, auth.

- [ ] **GitHub integration** — repos, contributions, streaks, languages
- [ ] Cross-platform aggregated endpoint
- [ ] User accounts (Firebase / Supabase auth)
- [ ] PostgreSQL for user data & history
- [ ] Redis distributed cache

</td></tr>
<tr><td>

### 📱 Phase 3 — Flutter App <sub><sup>PLANNED</sup></sub>

The main product — a full mobile + web app.

- [ ] Flutter (iOS + Android + Web) — single codebase
- [ ] Unified dashboard — all stats at a glance
- [ ] **🏆 Cross-platform leaderboards**
- [ ] **🔥 Solve streaks** across all platforms
- [ ] **🐙 GitHub deep tracking**
- [ ] **⚔️ 1v1 Challenges** — timed head-to-head
- [ ] Shareable profile cards
- [ ] Push notifications

</td><td>

### 🚀 Phase 4 — Social & Gamification <sub><sup>FUTURE</sup></sub>

Make it sticky and competitive.

- [ ] Friends & following system
- [ ] Global + friends-only leaderboards
- [ ] 🏅 Achievement badges & XP levels
- [ ] Weekly/monthly challenges
- [ ] Team competitions & tournaments
- [ ] College & organization leaderboards

</td></tr>
</table>

> 📋 Detailed feature specs → [**PROJECT_STATUS.md**](PROJECT_STATUS.md)

<br>

---

<br>

## 🤝 Contributing

Contributions are welcome! Whether it's a bug fix, new platform integration, or a feature idea — we'd love your help.

1. Read the [**Contributing Guide**](CONTRIBUTING.md)
2. Follow the [**Code of Conduct**](CODE_OF_CONDUCT.md)
3. Use our [**Issue Templates**](https://github.com/0xJustShipIt/CurLi/issues/new/choose) ([Bug](.github/ISSUE_TEMPLATE/bug_report.yml) · [Feature](.github/ISSUE_TEMPLATE/feature_request.yml) · [New Platform](.github/ISSUE_TEMPLATE/new_platform.yml)) or [**PR Template**](.github/PULL_REQUEST_TEMPLATE.md)
4. Fork → Branch → PR 🚀

<br>

---

<br>

## 📄 License

MIT — do whatever you want. See [LICENSE](LICENSE).

<br>

---

<div align="center">
<br>

**Built with ❤️ and too much caffeine by [0xJustShipIt](https://github.com/0xJustShipIt)**

<br>

<sub>⭐ Star this repo if you think every competitive programmer deserves one dashboard to rule them all.</sub>

</div>
