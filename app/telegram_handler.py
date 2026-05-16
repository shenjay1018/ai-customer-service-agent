"""Telegram Bot: webhook parse + sendMessage."""

from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import get_settings
from app.models.schemas import Channel, InboundMessage

logger = logging.getLogger(__name__)


def parse_update(payload: dict[str, Any]) -> list[InboundMessage]:
    msg = payload.get("message") or payload.get("edited_message")
    if not msg or "text" not in msg:
        return []
    chat = msg.get("chat") or {}
    uid = str(chat.get("id", "unknown"))
    text = msg.get("text") or ""
    return [
        InboundMessage(
            channel=Channel.telegram,
            user_id=uid,
            text=text,
            raw_payload=payload,
        )
    ]


async def send_message(chat_id: str, text: str) -> None:
    settings = get_settings()
    token = settings.telegram_bot_token
    if not token:
        logger.warning("Telegram send skipped: missing bot token")
        return
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(
            url,
            json={"chat_id": chat_id, "text": text[:4096]},
        )
        if r.status_code >= 400:
            logger.warning("Telegram send failed: %s %s", r.status_code, r.text)
