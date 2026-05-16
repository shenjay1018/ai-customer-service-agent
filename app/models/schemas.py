from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class Channel(str, Enum):
    line = "line"
    telegram = "telegram"
    wechat = "wechat"


class InboundMessage(BaseModel):
    channel: Channel
    user_id: str
    text: str
    raw_payload: dict[str, Any] | None = None
    reply_token: str | None = None  # LINE only


class AgentPipelineResult(BaseModel):
    reply_text: str
    detected_language: str = "zh-tw"
    needs_human: bool = False
    escalation_reason: str | None = None
    confidence: float = Field(ge=0.0, le=1.0, default=0.8)
    agent_trace: str = ""


class ConversationLogRow(BaseModel):
    timestamp_utc: datetime
    channel: Channel
    user_id: str
    user_message: str
    bot_reply: str
    language: str
    needs_human: bool
    notes: str = ""
