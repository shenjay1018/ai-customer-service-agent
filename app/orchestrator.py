"""End-to-end: Crew → optional HITL notify → Google Sheets log."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

from app.crew import run_customer_service_crew
from app.models.schemas import Channel, ConversationLogRow, InboundMessage
from app.services.hitl_notify import notify_hitl
from app.services.sheets_logger import append_conversation

logger = logging.getLogger(__name__)


async def handle_inbound_message(msg: InboundMessage) -> str:
    result = run_customer_service_crew(msg.text, msg.channel)
    reply = result.reply_text
    if result.needs_human:
        reply = (
            reply
            + "\n\n（此問題已標記由專人協助，請稍候，我們會盡快與您聯繫。）"
        )
        await notify_hitl(
            f"[HITL][{msg.channel.value}] user={msg.user_id}\n"
            f"原因: {result.escalation_reason or 'confidence/low'}\n"
            f"訊息: {msg.text[:500]}"
        )

    row = ConversationLogRow(
        timestamp_utc=datetime.now(timezone.utc),
        channel=msg.channel,
        user_id=msg.user_id,
        user_message=msg.text,
        bot_reply=reply,
        language=result.detected_language,
        needs_human=result.needs_human,
        notes=result.escalation_reason or "",
    )
    try:
        append_conversation(row)
    except Exception as e:  # noqa: BLE001
        logger.warning("Conversation log failed: %s", e)

    return reply
