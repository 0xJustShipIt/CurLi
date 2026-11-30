"""API v1 GitHub App webhook routes."""

import json
import logging

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request, status

from app.core.config import settings
from app.core.telemetry import BetterStackShipper
from app.schemas.webhooks import GitHubWebhookAck, GitHubWebhookEvent
from app.services.github_webhooks import (
    GitHubEventBuffer,
    get_github_event_buffer,
    normalize_github_event,
    verify_github_signature,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhooks", tags=["GitHub Webhooks"])


@router.post(
    "/github",
    response_model=GitHubWebhookAck,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Receive GitHub App webhook events",
    description=(
        "Verifies `X-Hub-Signature-256`, normalizes `push` / `pull_request` / `issues` / `ping` "
        "payloads, ships telemetry to Better Stack, and stores recent events in memory."
    ),
)
async def receive_github_webhook(
    request: Request,
    x_github_event: str | None = Header(default=None),
    x_github_delivery: str | None = Header(default=None),
    x_hub_signature_256: str | None = Header(default=None),
    buffer: GitHubEventBuffer = Depends(get_github_event_buffer),
) -> GitHubWebhookAck:
    """Ingest and validate a GitHub App webhook delivery."""
    if settings.curli_env == "production" and not settings.github_webhook_secret:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "error": "webhook_unconfigured",
                "message": "Webhook secret is not configured.",
            },
        )

    raw_body = await request.body()
    if not verify_github_signature(raw_body, x_hub_signature_256, settings.github_webhook_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "invalid_signature", "message": "Invalid webhook signature."},
        )

    if not x_github_event:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "missing_event_header", "message": "Missing X-GitHub-Event header."},
        )

    try:
        payload = json.loads(raw_body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "invalid_json", "message": "Webhook body must be valid JSON."},
        ) from exc

    if not isinstance(payload, dict):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "error": "invalid_payload",
                "message": "Webhook payload must be a JSON object.",
            },
        )

    normalized = normalize_github_event(
        event=x_github_event,
        payload=payload,
        delivery_id=x_github_delivery,
    )
    buffer.add(normalized)
    logger.info("GitHub webhook accepted: %s", normalized.summary)

    telemetry: BetterStackShipper | None = getattr(request.app.state, "telemetry", None)
    if telemetry is not None and telemetry.enabled:
        telemetry.emit(
            normalized.summary,
            event="github_webhook",
            github_event=normalized.event,
            repository=normalized.repository,
            sender=normalized.sender,
            branch=normalized.branch,
            commit_count=normalized.commit_count,
            delivery_id=normalized.delivery_id,
        )

    return GitHubWebhookAck(
        event=normalized.event,
        delivery_id=normalized.delivery_id,
        summary=normalized.summary,
    )


@router.get(
    "/github/recent",
    response_model=list[GitHubWebhookEvent],
    status_code=status.HTTP_200_OK,
    summary="List recent GitHub webhook events",
    description="Returns recent normalized GitHub events held in the in-memory buffer.",
)
async def list_recent_github_webhooks(
    limit: int = Query(20, ge=1, le=100),
    username: str | None = Query(None, description="Filter by GitHub sender username."),
    event: str | None = Query(None, description="Filter by GitHub event type (e.g. push)."),
    buffer: GitHubEventBuffer = Depends(get_github_event_buffer),
) -> list[GitHubWebhookEvent]:
    """Return recent GitHub webhook events from the bounded in-memory buffer."""
    return buffer.recent(limit=limit, username=username, event_type=event)
