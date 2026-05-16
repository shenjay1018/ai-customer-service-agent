"""Notify humans when HITL triggers (Slack webhook optional)."""

from __future__ import annotations

import logging

import httpx

from app.config import get_settings

logger = logging.getLogger(__name__)


async def notify_hitl(message: str) -> None:
    settings = get_settings()
    url = settings.hitl_slack_webhook_url
    if not url:
        logger.info("HITL (no webhook): %s", message[:500])
        return
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            await client.post(url, json={"text": message})
    except Exception as e:  # noqa: BLE001
        logger.warning("HITL notify failed: %s", e)
