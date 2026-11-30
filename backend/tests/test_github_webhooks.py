"""Unit and API tests for GitHub App webhook ingestion and recent event buffer."""

import hashlib
import hmac
import json

from fastapi.testclient import TestClient

from app.core.config import settings
from app.services.github_webhooks import (
    GitHubEventBuffer,
    normalize_github_event,
    verify_github_signature,
)

WEBHOOK_ENDPOINT = "/api/v1/webhooks/github"
RECENT_ENDPOINT = "/api/v1/webhooks/github/recent"


def _sign(body: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


# ── Signature & Normalization Unit Tests ──────────────────────────────────────


def test_verify_signature_valid_and_invalid() -> None:
    payload = b'{"hello":"world"}'
    secret = "super-secret"
    valid_sig = _sign(payload, secret)

    assert verify_github_signature(payload, valid_sig, secret) is True
    assert verify_github_signature(payload, "sha256=deadbeef", secret) is False
    assert verify_github_signature(payload, None, secret) is False
    assert verify_github_signature(payload, None, None) is True


def test_normalize_push_event() -> None:
    payload = {
        "ref": "refs/heads/main",
        "repository": {"full_name": "0xJustShipIt/CurLi"},
        "sender": {"login": "0xJustShipIt"},
        "commits": [
            {
                "id": "abcdef1234567890",
                "message": "feat: add webhook receiver\n\nDetailed body",
                "author": {"username": "0xJustShipIt"},
                "timestamp": "2026-11-30T22:00:00Z",
                "url": "https://github.com/0xJustShipIt/CurLi/commit/abcdef1234567890",
            }
        ],
    }

    event = normalize_github_event("push", payload, delivery_id="deliv-1")
    assert event.event == "push"
    assert event.branch == "main"
    assert event.repository == "0xJustShipIt/CurLi"
    assert event.sender == "0xJustShipIt"
    assert event.commit_count == 1
    assert event.commits[0].sha == "abcdef123456"
    assert event.commits[0].message == "feat: add webhook receiver"
    assert "pushed 1 commit(s)" in event.summary


def test_event_buffer_bounded_and_filterable() -> None:
    buf = GitHubEventBuffer(max_size=2)
    e1 = normalize_github_event(
        "push", {"sender": {"login": "Alice"}, "repository": {"full_name": "a/b"}}
    )
    e2 = normalize_github_event(
        "pull_request",
        {"action": "opened", "sender": {"login": "Bob"}, "repository": {"full_name": "a/b"}},
    )
    e3 = normalize_github_event(
        "issues",
        {"action": "closed", "sender": {"login": "Alice"}, "repository": {"full_name": "a/b"}},
    )

    buf.add(e1)
    buf.add(e2)
    buf.add(e3)

    assert len(buf) == 2
    assert [e.event for e in buf.recent()] == ["issues", "pull_request"]
    assert len(buf.recent(username="alice")) == 1
    assert buf.recent(event_type="pull_request")[0].sender == "Bob"


# ── API Route Tests ───────────────────────────────────────────────────────────


def test_webhook_push_accepted_with_valid_signature(client: TestClient, monkeypatch) -> None:
    monkeypatch.setattr(settings, "github_webhook_secret", "test-secret")
    monkeypatch.setattr(settings, "curli_env", "production")

    payload = {
        "ref": "refs/heads/main",
        "repository": {"full_name": "0xJustShipIt/CurLi"},
        "sender": {"login": "divye"},
        "commits": [
            {"id": "1111222233334444", "message": "init commit", "author": {"username": "divye"}}
        ],
    }
    raw = json.dumps(payload).encode("utf-8")

    response = client.post(
        WEBHOOK_ENDPOINT,
        content=raw,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "push",
            "X-GitHub-Delivery": "uuid-123",
            "X-Hub-Signature-256": _sign(raw, "test-secret"),
        },
    )

    assert response.status_code == 202
    ack = response.json()
    assert ack["status"] == "accepted"
    assert ack["event"] == "push"
    assert ack["delivery_id"] == "uuid-123"

    recent = client.get(RECENT_ENDPOINT, params={"username": "divye", "event": "push"})
    assert recent.status_code == 200
    items = recent.json()
    assert len(items) == 1
    assert items[0]["commit_count"] == 1


def test_webhook_rejects_invalid_signature(client: TestClient, monkeypatch) -> None:
    monkeypatch.setattr(settings, "github_webhook_secret", "test-secret")
    raw = b'{"zen":"Keep it logically awesome."}'

    response = client.post(
        WEBHOOK_ENDPOINT,
        content=raw,
        headers={
            "Content-Type": "application/json",
            "X-GitHub-Event": "ping",
            "X-Hub-Signature-256": "sha256=wrong",
        },
    )
    assert response.status_code == 401


def test_webhook_production_requires_secret(client: TestClient, monkeypatch) -> None:
    monkeypatch.setattr(settings, "github_webhook_secret", None)
    monkeypatch.setattr(settings, "curli_env", "production")

    response = client.post(
        WEBHOOK_ENDPOINT,
        json={"zen": "hi"},
        headers={"X-GitHub-Event": "ping"},
    )
    assert response.status_code == 503


def test_webhook_missing_event_header_and_invalid_json(client: TestClient, monkeypatch) -> None:
    monkeypatch.setattr(settings, "github_webhook_secret", None)
    monkeypatch.setattr(settings, "curli_env", "development")

    missing_hdr = client.post(WEBHOOK_ENDPOINT, json={"zen": "hi"})
    assert missing_hdr.status_code == 400

    bad_json = client.post(
        WEBHOOK_ENDPOINT,
        content=b"{not-json",
        headers={"X-GitHub-Event": "ping"},
    )
    assert bad_json.status_code == 400
