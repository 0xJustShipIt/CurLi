"""Shared pytest fixtures."""

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="session")
def client() -> Iterator[TestClient]:
    """Synchronous FastAPI test client, reused across the test session."""
    with TestClient(app) as test_client:
        yield test_client
