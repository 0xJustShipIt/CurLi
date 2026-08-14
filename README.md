# CurLi

[![Backend CI](https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml/badge.svg)](https://github.com/0xJustShipIt/CurLi/actions/workflows/backend-ci.yml)
[![Render Keep-Alive](https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml/badge.svg)](https://github.com/0xJustShipIt/CurLi/actions/workflows/render-keepalive.yml)

**Your coding profile, at a glance.**

CurLi aggregates public coding profiles from platforms like Codeforces into a single normalized schema.

## Modules

| Module | Description |
|--------|-------------|
| [`backend/`](backend/README.md) | FastAPI service — Codeforces integration, REST API, CI |

## Getting started

See the [backend README](backend/README.md) for full setup and usage instructions.

```bash
cd backend
pip install -e ".[dev]"
uvicorn app.main:app --reload
# → http://localhost:8000/redoc
```