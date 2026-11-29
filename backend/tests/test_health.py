"""Tests for GET /health."""

from fastapi.testclient import TestClient


def test_health_returns_200(client: TestClient) -> None:
    response = client.get("/health")
    assert response.status_code == 200


def test_health_body(client: TestClient) -> None:
    response = client.get("/health")
    assert response.json() == {"status": "ok"}


def test_root_redirects_to_docs(client: TestClient) -> None:
    """Root URL should redirect to /docs."""
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (301, 302, 307, 308)
    assert response.headers["location"] == "/docs"


def test_docs_serves_scalar_api_reference(client: TestClient) -> None:
    """Custom /docs should render Scalar API Reference with pastel caffeine colors."""
    response = client.get("/docs")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "@scalar/api-reference" in response.text
    assert "Scalar.createApiReference" in response.text
    assert "#faf4ec" in response.text
    assert 'href="/favicon.svg"' in response.text
    assert "Swagger" not in response.text
    assert "Dark Roast" not in response.text


def test_favicon_served(client: TestClient) -> None:
    """Both /favicon.svg and /favicon.ico should return the SVG vector mark."""
    for path in ("/favicon.svg", "/favicon.ico"):
        response = client.get(path)
        assert response.status_code == 200
        assert "image/svg+xml" in response.headers["content-type"]
        assert "<svg" in response.text


def test_openapi_schema_loads(client: TestClient) -> None:
    """OpenAPI JSON should load cleanly with the decluttered metadata."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "CurLi API"
    assert "/health" in schema["paths"]
    assert "/api/v1/coding/{platform}/preview" in schema["paths"]
