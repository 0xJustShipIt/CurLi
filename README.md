<div align="center">

<img src="https://img.shields.io/badge/CurLi-One_API_To_Rule_Them_All-blueviolet?style=for-the-badge" alt="CurLi">

# CurLi

### One API. Every Competitive Programmer. Zero Cost. 💸

Fetch profiles from **Codeforces**, **LeetCode** & **CodeChef** — normalized into one clean JSON schema.<br>
No API keys. No auth walls. No paid servers. Just `POST` a username and ship. 🚀

<br>

<a href="https://backend-hqiz.onrender.com/docs"><img src="https://img.shields.io/badge/⚡_Fire_Up_Live_API-Interactive_Docs-009688?style=for-the-badge" alt="Try Live API"></a>
&nbsp;
<img src="https://img.shields.io/badge/Hosting_Bill-$0%2Fmonth-brightgreen?style=for-the-badge" alt="Zero Dollar Hosting">

<br><br>

<a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
<a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg" alt="Render Keep-Alive"></a>
<img src="https://img.shields.io/badge/Tests-92%20passed-success" alt="Tests Passed">
<img src="https://img.shields.io/badge/Infra-100%25%20Free--Tier-ff69b4" alt="100% Free-Tier">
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

## 💡 Why CurLi Exists

> *"Checking Codeforces for rating, LeetCode for streak, CodeChef for stars, GitHub for commits... tab-switching is cardio nobody asked for."*

**CurLi** brings your whole coding identity under one roof.<br>
Today it's a fast, normalized REST API. Next up? A **Flutter app** with cross-platform leaderboards, universal solve streaks, deep GitHub tracking, and **1v1 coding duels**. ⚔️

<br>

## ⚡ Try It Right Now (Seriously, Copy-Paste This)

```bash
curl -s -X POST https://backend-hqiz.onrender.com/api/v1/coding/codeforces/preview \
  -H "Content-Type: application/json" \
  -d '{"username": "Benq"}'
```

Every platform replies in the **exact same dialect** — swap `codeforces` for `leetcode` or `codechef`:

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
<summary><b>🟧 Peek at LeetCode Response</b></summary>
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
<summary><b>⭐ Peek at CodeChef Response</b></summary>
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

## 💸 Built on $0 — The Free-Tier Stack

> **No VC money. No credit card burned. No paid APIs.**<br>
> Everything powering CurLi — from code to cloud to monitoring — runs **100% on free tiers** (and will stay that way unless someone sponsors the project 💜).

| Layer | Powered By | Plan / Cost |
|:------|:-----------|:-----------:|
| **API Hosting** | [Render](https://render.com) (Docker) | Free Tier (`$0`) |
| **Uptime & Logs** | [Better Stack](https://betterstack.com) | Free Tier (`$0`) |
| **CI/CD & Keep-Alive** | GitHub Actions | Free Tier (`$0`) |
| **Data Sources** | CF REST · LC GraphQL · CC Public HTML | Public (`$0`) |
| **Caching** | Bounded In-Memory TTL Cache | Built-in (`$0`) |
| **Future Auth / DB** | Firebase / Supabase / Free-tier Postgres & Redis | Free Tier (`$0`) |

<sub>*(Note: Render's free tier naps after 15 min of silence, so if a cold start ever takes ~30s, send coffee — or sponsor an always-on instance! ☕)*</sub>

<br>

---

<br>

## 🟢 Live Service Pulse

| Endpoint | Status | Check Interval |
|:---------|:------:|:--------------:|
| Backend API — `/health` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35zqg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 3 min |
| Codeforces — `/preview` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35ztg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 5 min |
| LeetCode — `/preview` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35zth.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 5 min |
| CodeChef — `/preview` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/35ztk.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 5 min |
| GitHub Webhooks — `/recent` | [![Status](https://incidents.betterstack.com/status-badges/v1/monitor/3648z.svg)](https://incidents.betterstack.com/?utm_source=status_badge) | every 5 min |

> Watched 24/7 by [Better Stack](https://betterstack.com) — if anything blinks, we know immediately.

<br>

---

<br>

## 🚀 Spin It Up Locally (60 Seconds)

```bash
git clone https://github.com/0xJustShipIt/CurLi.git
cd CurLi/backend

python -m venv .venv
# Windows:      .venv\Scripts\activate
# macOS/Linux:  source .venv/bin/activate

pip install -e ".[dev]"
uvicorn app.main:app --reload      # → http://localhost:8000/docs
```

No `.env` gymnastics. No Docker required locally. No database to install.

> 📖 Full setup, config, and deployment docs → [**Backend README**](backend/README.md)

<br>

---

<br>

## 🏗️ Under the Hood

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

## 📂 Repo Map

```
CurLi/
├── backend/              → FastAPI service (the brain)
│   ├── app/              → Routes, services, platform integrations
│   ├── tests/            → 92 offline tests (zero network flake)
│   └── scripts/          → 5-stage test runner + live smoke scripts
├── .github/              → CI, keep-alive cron, Dependabot, PR & issue templates
├── render.yaml           → Render Docker blueprint (free plan)
├── CONTRIBUTING.md       → How to jump in & ship PRs
├── CODE_OF_CONDUCT.md    → Be cool to each other
└── LICENSE               → MIT
```

<br>

---

<br>

## 🗺️ The Master Plan

<table>
<tr><td>

### ✅ Phase 1 — API Foundation <sub><sup>SHIPPED</sup></sub>

Live, tested, monitored, and costing `$0`.

- [x] Codeforces integration (REST API)
- [x] LeetCode integration (GraphQL)
- [x] CodeChef integration (HTML scraping)
- [x] Unified `CodingProfile` response schema
- [x] In-memory TTL cache (bounded, configurable)
- [x] CORS middleware
- [x] Better Stack telemetry & uptime monitoring
- [x] CI/CD — GitHub Actions + Render auto-deploy
- [x] 92 tests, Ruff lint/format, full docs

</td><td>

### 🔨 Phase 2 — Expand & Connect <sub><sup>UP NEXT</sup></sub>

More platforms, persistent data, zero paid infra.

- [x] GitHub App webhook receiver (live `push`, `PR`, `issues`)
- [ ] **GitHub profile integration** — GraphQL contributions, streaks, languages
- [ ] Cross-platform aggregated endpoint
- [ ] User accounts (Firebase / Supabase free-tier auth)
- [ ] Free-tier PostgreSQL for user data & history
- [ ] Free-tier Redis cache (when scaling)

</td></tr>
<tr><td>

### 📱 Phase 3 — Flutter App <sub><sup>THE ENDGAME</sup></sub>

One app every competitive programmer opens daily.

- [ ] Flutter (iOS + Android + Web) — single codebase
- [ ] Unified dashboard — all stats at a glance
- [ ] **🏆 Cross-platform leaderboards**
- [ ] **🔥 Universal solve streaks** across all platforms
- [ ] **🐙 Deep GitHub tracking**
- [ ] **⚔️ 1v1 Challenges** — random question, timed duel
- [ ] Shareable flex cards
- [ ] Push notifications

</td><td>

### 🚀 Phase 4 — Social & Gamification <sub><sup>LATER</sup></sub>

Turn grinding into a multiplayer game.

- [ ] Friends & following system
- [ ] Global + friends-only leaderboards
- [ ] 🏅 Achievement badges & XP levels
- [ ] Weekly/monthly challenges
- [ ] Team competitions & tournaments
- [ ] College & organization leaderboards

</td></tr>
</table>

> 📋 Want the deep technical breakdown? Read [**PROJECT_STATUS.md**](PROJECT_STATUS.md).

<br>

---

<br>

## 🤝 Jump In & Contribute

Bugs, new platforms (AtCoder? HackerRank? GitHub?), docs, or wild ideas — **all PRs welcome!**

1. Check the [**Contributing Guide**](CONTRIBUTING.md)
2. Respect the [**Code of Conduct**](CODE_OF_CONDUCT.md)
3. Pick a template: [**Issue Chooser**](https://github.com/0xJustShipIt/CurLi/issues/new/choose) ([Bug](.github/ISSUE_TEMPLATE/bug_report.yml) · [Feature](.github/ISSUE_TEMPLATE/feature_request.yml) · [New Platform](.github/ISSUE_TEMPLATE/new_platform.yml)) or [**PR Template**](.github/PULL_REQUEST_TEMPLATE.md)
4. Fork → Branch → PR 🚀

<br>

---

<br>

## 📄 License

**MIT** — fork it, remix it, build cool stuff with it. See [LICENSE](LICENSE).

<br>

---

<div align="center">
<br>

**Crafted with ❤️, free-tier magic ✨, and questionable amounts of caffeine by [0xJustShipIt](https://github.com/0xJustShipIt)**

<br>

<sub>⭐ Drop a star if you're tired of opening 4 tabs just to check your own coding stats!</sub>

</div>
