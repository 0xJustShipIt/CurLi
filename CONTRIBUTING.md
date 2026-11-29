# Contributing to CurLi

First off, thanks for considering contributing to CurLi! 🎉

This document provides guidelines and steps for contributing. Following these guidelines helps communicate that you respect the time of the developers managing and developing this project.

---

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Project Structure](#project-structure)
- [Making Changes](#making-changes)
- [Adding a New Platform](#adding-a-new-platform)
- [Running Tests](#running-tests)
- [Code Style](#code-style)
- [Submitting a Pull Request](#submitting-a-pull-request)

---

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code. Please report unacceptable behavior by opening an issue.

---

## How Can I Contribute?

### 🐛 Report Bugs

- Check [existing issues](https://github.com/0xJustShipIt/CurLi/issues) first to avoid duplicates
- Use the [**Bug Report template**](.github/ISSUE_TEMPLATE/bug_report.yml) when opening an issue
- Include steps to reproduce, expected behavior, and actual behavior
- Mention your environment (OS, Python version, or Live API)

### 💡 Suggest Features

- Use the [**Feature Request template**](.github/ISSUE_TEMPLATE/feature_request.yml)
- Describe the feature and why it would be useful
- If possible, outline a rough implementation approach

### 🌐 Request or Add a New Platform

- Use the [**New Platform Request template**](.github/ISSUE_TEMPLATE/new_platform.yml) to propose a platform (e.g., AtCoder, GitHub, HackerRank)
- Want to build it yourself? Follow [Adding a New Platform](#adding-a-new-platform) below

### 🔧 Submit Code

- Fix bugs, add features, improve docs — all welcome!
- For large changes, open an issue first to discuss the approach

---

## Development Setup

```bash
# 1. Fork and clone the repository
git clone https://github.com/<your-username>/CurLi.git
cd CurLi/backend

# 2. Create a virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

# 3. Install with dev dependencies
pip install -e ".[dev]"

# 4. Verify everything works
python scripts/run_tests.py
```

---

## Project Structure

```
backend/
├── app/
│   ├── main.py                         # FastAPI app entry point
│   ├── core/                           # Config, telemetry
│   ├── api/v1/coding.py                # API routes
│   ├── schemas/                        # Request/response models
│   ├── services/                       # Business logic, caching
│   └── integrations/coding/            # Platform clients & adapters
│       ├── base.py                     # CodingPlatform Protocol
│       ├── codeforces/                 # Codeforces integration
│       ├── leetcode/                   # LeetCode integration
│       └── codechef/                   # CodeChef integration
├── tests/                              # All tests (fully offline)
└── scripts/                            # Test runner, smoke tests
```

---

## Making Changes

1. **Create a branch** from `main`:
   ```bash
   git checkout -b feat/my-awesome-feature
   ```

2. **Make your changes** — keep commits focused and atomic.

3. **Run the full test pipeline** before committing:
   ```bash
   cd backend
   python scripts/run_tests.py
   ```

4. **Commit** with a clear message following [Conventional Commits](https://www.conventionalcommits.org/):
   ```
   feat(leetcode): add problem count to profile response
   fix(codechef): handle missing avatar gracefully
   docs: update API examples in README
   refactor(services): extract cache into separate module
   test(codeforces): add edge case for unrated users
   ```

---

## Adding a New Platform

CurLi is designed to make adding new platforms straightforward. Follow the existing pattern:

1. **Create the integration directory:**
   ```
   app/integrations/coding/<platform>/
   ├── __init__.py
   ├── schemas.py      # Pydantic models for raw API data
   ├── client.py       # HTTP client (uses httpx.AsyncClient)
   ├── adapter.py      # adapt(raw) → CodingProfile
   └── platform.py     # Wires client + adapter
   ```

2. **Register the platform** in `app/services/coding.py`:
   ```python
   _PLATFORM_REGISTRY: dict[str, type[CodingPlatform]] = {
       ...,
       "newplatform": NewPlatformPlatform,
   }
   ```

3. **Add to the route's `Literal` type** in `app/api/v1/coding.py`:
   ```python
   SupportedPlatform = Literal["codeforces", "leetcode", "codechef", "newplatform"]
   ```

4. **Write tests** in `tests/integrations/coding/test_<platform>.py` using `httpx.MockTransport` — no real network calls.

5. **Add a smoke test** script in `scripts/smoke_<platform>.py` for manual live testing.

> **Key rule:** All tests must run offline. Use `httpx.MockTransport` or mock the service layer.

---

## Running Tests

```bash
cd backend

# Full 5-stage pipeline (recommended)
python scripts/run_tests.py

# Quick pytest run
pytest -v

# Run a specific test file
pytest tests/test_coding_api.py -v

# Run tests matching a keyword
pytest -k "codechef" -v
```

The test pipeline runs:
1. `ruff check .` — lint
2. `ruff format --check .` — format verification
3. LeetCode integration tests
4. Codeforces integration tests
5. CodeChef integration tests
6. Full regression suite (`pytest`)

---

## Code Style

- **Linter/Formatter:** [Ruff](https://docs.astral.sh/ruff/)
- **Line length:** 100 characters
- **Config:** See `[tool.ruff]` in [`pyproject.toml`](backend/pyproject.toml)

```bash
# Check lint
ruff check .

# Check formatting
ruff format --check .

# Auto-fix formatting
ruff format .
```

All code must pass `ruff check` and `ruff format --check` before merging.

---

## Submitting a Pull Request

1. **Push your branch** to your fork:
   ```bash
   git push origin feat/my-awesome-feature
   ```

2. **Open a Pull Request** against `main` on the [upstream repo](https://github.com/0xJustShipIt/CurLi). The [PR template](.github/PULL_REQUEST_TEMPLATE.md) will auto-populate with a checklist.

3. **In the PR description:**
   - Describe what you changed and why
   - Reference any related issues (e.g., `Closes #12`)
   - Note any breaking changes

4. **Wait for CI** — all checks must pass (lint, format, tests).

5. **Respond to review feedback** — maintainers may request changes.

### PR Checklist

- [ ] All tests pass (`python scripts/run_tests.py`)
- [ ] No lint or format errors (`ruff check .` + `ruff format --check .`)
- [ ] New features have tests
- [ ] Documentation updated if needed
- [ ] Commit messages follow Conventional Commits

---

## Questions?

Open an issue or start a discussion on GitHub. We're happy to help! 🙌
