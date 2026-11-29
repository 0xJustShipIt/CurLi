# CurLi
<p align="left">
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg" alt="Backend CI"></a>
  <a href="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml"><img src="https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg" alt="Render Keep-Alive"></a>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white" alt="Python 3.12+">
  <img src="https://img.shields.io/badge/FastAPI-0.115%2B-009688?logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/Codeforces-Live-1F8ACB?logo=codeforces&logoColor=white" alt="Codeforces">
  <img src="https://img.shields.io/badge/LeetCode-Live-FFA116?logo=leetcode&logoColor=white" alt="LeetCode">
  <img src="https://img.shields.io/badge/CodeChef-Live-5B4638?logo=codechef&logoColor=white" alt="CodeChef">
  <img src="https://img.shields.io/badge/Tests-82%20passed-success" alt="Tests Passed">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
</p>

> **Your coding profile, at a glance.**

CurLi aggregates public coding profiles from platforms like **Codeforces**, **LeetCode**, and **CodeChef** into a single normalized, developer-friendly schema.

## Modules

| Module | Description | Platforms Supported |
|--------|-------------|---------------------|
| [`backend/`](backend/README.md) | FastAPI service — Codeforces, LeetCode, & CodeChef integrations, TTL cache, CORS, Better Stack telemetry, REST API, CI | Codeforces, LeetCode, CodeChef |

## Live Service Status

| Service / Endpoint | Status |
|--------------------|--------|
| **Backend API** (`/health`) | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35zqg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) |
| **Codeforces** (`/preview`) | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35ztg.svg)](https://incidents.betterstack.com/?utm_source=status_badge) |
| **LeetCode** (`/preview`) | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35zth.svg)](https://incidents.betterstack.com/?utm_source=status_badge) |
| **CodeChef** (`/preview`) | [![Better Stack Badge](https://incidents.betterstack.com/status-badges/v1/monitor/35ztk.svg)](https://incidents.betterstack.com/?utm_source=status_badge) |

## Getting started

See the [backend README](backend/README.md) for full setup, API docs, and usage instructions.

```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
# → http://localhost:8000/docs
```