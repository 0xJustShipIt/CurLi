"""GitHub App webhook signature verification, event normalization, and buffering."""

import hashlib
import hmac
from collections import deque
from datetime import UTC, datetime
from typing import Any

from fastapi import Request

from app.schemas.webhooks import GitHubCommitSummary, GitHubWebhookEvent

_MAX_COMMITS_PER_EVENT = 20


def verify_github_signature(
    payload: bytes,
    signature_header: str | None,
    secret: str | None,
) -> bool:
    """Verify GitHub's X-Hub-Signature-256 HMAC-SHA256 digest in constant time.

    When `secret` is None or empty, signature verification is skipped (for local dev).
    """
    if not secret:
        return True
    if not signature_header or not signature_header.startswith("sha256="):
        return False

    expected = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    provided = signature_header.removeprefix("sha256=")
    return hmac.compare_digest(expected, provided)


def _extract_branch(ref: str | None) -> str | None:
    if not ref:
        return None
    for prefix in ("refs/heads/", "refs/tags/"):
        if ref.startswith(prefix):
            return ref.removeprefix(prefix)
    return ref


def _summarize_event(
    *,
    event: str,
    action: str | None,
    repo: str | None,
    sender: str | None,
    branch: str | None,
    commit_count: int,
    payload: dict[str, Any],
) -> str:
    actor = sender or "someone"
    target = repo or "GitHub"

    if event == "ping":
        zen = payload.get("zen")
        return f"Ping received for {target}" + (f" ({zen})" if zen else "")
    if event == "push":
        branch_part = f" ({branch})" if branch else ""
        return f"{actor} pushed {commit_count} commit(s) to {target}{branch_part}"
    if event in {"pull_request", "issues"}:
        label = "PR" if event == "pull_request" else "issue"
        verb = action or "updated"
        return f"{actor} {verb} a {label} in {target}"
    if action:
        return f"{actor} triggered {event}.{action} on {target}"
    return f"{actor} triggered {event} on {target}"


def normalize_github_event(
    event: str,
    payload: dict[str, Any],
    delivery_id: str | None = None,
) -> GitHubWebhookEvent:
    """Normalize a raw GitHub webhook payload into a GitHubWebhookEvent."""
    repo_obj = payload.get("repository")
    repo = repo_obj.get("full_name") if isinstance(repo_obj, dict) else None

    sender_obj = payload.get("sender")
    sender = sender_obj.get("login") if isinstance(sender_obj, dict) else None

    action = payload.get("action") if isinstance(payload.get("action"), str) else None
    branch = _extract_branch(payload.get("ref")) if event == "push" else None

    raw_commits = payload.get("commits") if event == "push" else None
    commits: list[GitHubCommitSummary] = []
    commit_count = 0

    if isinstance(raw_commits, list):
        commit_count = len(raw_commits)
        for item in raw_commits[:_MAX_COMMITS_PER_EVENT]:
            if not isinstance(item, dict):
                continue
            author_obj = item.get("author")
            author = None
            if isinstance(author_obj, dict):
                author = author_obj.get("username") or author_obj.get("name")
            message = str(item.get("message") or "").splitlines()[0] if item.get("message") else ""
            commits.append(
                GitHubCommitSummary(
                    sha=str(item.get("id") or "")[:12],
                    message=message,
                    author=author,
                    timestamp=item.get("timestamp"),
                    url=item.get("url"),
                )
            )

    summary = _summarize_event(
        event=event,
        action=action,
        repo=repo,
        sender=sender,
        branch=branch,
        commit_count=commit_count,
        payload=payload,
    )

    return GitHubWebhookEvent(
        delivery_id=delivery_id,
        event=event,
        action=action,
        repository=repo,
        sender=sender,
        branch=branch,
        commit_count=commit_count,
        commits=commits,
        summary=summary,
        received_at=datetime.now(UTC),
    )


class GitHubEventBuffer:
    """Bounded in-memory ring buffer storing recent GitHub webhook events."""

    def __init__(self, max_size: int = 100) -> None:
        self._events: deque[GitHubWebhookEvent] = deque(maxlen=max(1, max_size))

    def add(self, event: GitHubWebhookEvent) -> None:
        """Prepend a normalized event to the buffer (newest first)."""
        self._events.appendleft(event)

    def recent(
        self,
        *,
        limit: int = 20,
        username: str | None = None,
        event_type: str | None = None,
    ) -> list[GitHubWebhookEvent]:
        """Return recent events optionally filtered by sender username or event type."""
        results: list[GitHubWebhookEvent] = []
        target_user = username.lower() if username else None
        for item in self._events:
            if target_user and (not item.sender or item.sender.lower() != target_user):
                continue
            if event_type and item.event != event_type:
                continue
            results.append(item)
            if len(results) >= limit:
                break
        return results

    def __len__(self) -> int:
        return len(self._events)


def get_github_event_buffer(request: Request) -> GitHubEventBuffer:
    """FastAPI dependency returning the app-scoped GitHubEventBuffer."""
    buffer: GitHubEventBuffer | None = getattr(request.app.state, "github_events", None)
    if buffer is None:
        buffer = GitHubEventBuffer()
        request.app.state.github_events = buffer
    return buffer
