"""Public API schemas for GitHub App webhook endpoints."""

from datetime import datetime

from pydantic import BaseModel, Field


class GitHubCommitSummary(BaseModel):
    """Normalized commit metadata extracted from a GitHub push event."""

    sha: str = Field(description="Short or full commit SHA.")
    message: str = Field(description="First line of the commit message.")
    author: str | None = Field(None, description="Commit author name or username.")
    timestamp: str | None = Field(None, description="ISO timestamp from GitHub.")
    url: str | None = Field(None, description="Canonical commit URL on GitHub.")


class GitHubWebhookEvent(BaseModel):
    """Normalized GitHub webhook event stored in the recent activity buffer."""

    delivery_id: str | None = Field(None, description="GitHub X-GitHub-Delivery UUID.")
    event: str = Field(description="GitHub event type (e.g. push, pull_request, ping).")
    action: str | None = Field(None, description="Optional event action (e.g. opened).")
    repository: str | None = Field(None, description="Repository full_name (owner/repo).")
    sender: str | None = Field(None, description="GitHub username that triggered the event.")
    branch: str | None = Field(None, description="Target branch name for push events.")
    commit_count: int = Field(0, description="Number of commits included in a push event.")
    commits: list[GitHubCommitSummary] = Field(
        default_factory=list,
        description="Commits included in a push event (capped at 20).",
    )
    summary: str = Field(description="Human-readable one-line summary of the event.")
    received_at: datetime = Field(description="UTC timestamp when CurLi received the event.")


class GitHubWebhookAck(BaseModel):
    """Acknowledgement returned to GitHub after webhook ingestion."""

    status: str = Field("accepted", description="Ingestion status.")
    event: str = Field(description="GitHub event type.")
    delivery_id: str | None = Field(None, description="GitHub X-GitHub-Delivery UUID.")
    summary: str = Field(description="Human-readable one-line summary of the event.")
