"""
WeChat Work (企業微信) callback.

支援：
- URL 驗證（GET）：明文模式回傳 echostr
- 訊息接收（POST）：明文 XML 解析文字；若為加密模式請改為官方加解密流程（此處保留延伸點）

企業微信加密說明見官方文件「接收消息」。
"""

from __future__ import annotations

import hashlib
import logging
import xml.etree.ElementTree as ET
from typing import Any
from urllib.parse import parse_qs

from app.config import get_settings
from app.models.schemas import Channel, InboundMessage

logger = logging.getLogger(__name__)


def _sha1_signature(token: str, timestamp: str, nonce: str, echo: str | None = None) -> str:
    parts = [token, timestamp, nonce]
    if echo is not None:
        parts.append(echo)
    parts.sort()
    return hashlib.sha1("".join(parts).encode("utf-8")).hexdigest()


def verify_url(
    query_string: str,
) -> tuple[bool, str | None]:
    """
    GET 驗證：msg_signature, timestamp, nonce, echostr（明文模式）
    明文模式下 msg_signature 為 sha1 排序後拼接。
    若與官方加密模式混用，請改用 WXBizMsgCrypt。
    """
    settings = get_settings()
    token = settings.wechat_token
    if not token:
        return False, None
    qs = parse_qs(query_string)
    msg_sig = (qs.get("msg_signature") or [None])[0]
    ts = (qs.get("timestamp") or [""])[0]
    nonce = (qs.get("nonce") or [""])[0]
    echostr = (qs.get("echostr") or [None])[0]
    if not echostr:
        return False, None
    # 明文 URL 驗證：常見實作為 sha1(token, timestamp, nonce, echostr)
    expected = _sha1_signature(token, ts, nonce, echostr)
    if msg_sig and msg_sig != expected:
        # 某些配置僅比對 token 排序三項，再嘗試不含 echostr
        alt = _sha1_signature(token, ts, nonce)
        if msg_sig != alt:
            logger.warning("WeChat URL verify signature mismatch")
            return False, None
    return True, echostr


def parse_plain_xml(body: bytes) -> list[InboundMessage]:
    """解析明文 XML（Content 為文字訊息）。"""
    out: list[InboundMessage] = []
    try:
        root = ET.fromstring(body.decode("utf-8"))
    except Exception as e:  # noqa: BLE001
        logger.warning("WeChat XML parse failed: %s", e)
        return out
    msg_type = root.findtext("MsgType", default="")
    if msg_type != "text":
        return out
    user = root.findtext("FromUserName", default="unknown")
    agent_id = root.findtext("ToUserName", default="")
    text = root.findtext("Content", default="") or ""
    out.append(
        InboundMessage(
            channel=Channel.wechat,
            user_id=user,
            text=text,
            raw_payload={
                "xml": body.decode("utf-8", errors="replace"),
                "wechat_to_user": agent_id,
            },
        )
    )
    return out


def is_likely_encrypted_xml(body: bytes) -> bool:
    s = body[:200].decode("utf-8", errors="ignore")
    return "<Encrypt>" in s and "</Encrypt>" in s


def build_text_reply_xml(to_user: str, from_user: str, content: str) -> bytes:
    """被動回覆需包成 XML；實際主動回覆建議用企業微信 API 發送應用訊息。"""
    # 企業微信被動回覆格式類似公眾號；此處產生最小可用明文 XML 範本
    tpl = f"""<xml>
<ToUserName><![CDATA[{to_user}]]></ToUserName>
<FromUserName><![CDATA[{from_user}]]></FromUserName>
<CreateTime>0</CreateTime>
<MsgType><![CDATA[text]]></MsgType>
<Content><![CDATA[{content[:2048]}]]></Content>
</xml>"""
    return tpl.encode("utf-8")


async def send_application_message(user_id: str, content: str) -> None:
    """
    使用「發送應用訊息」API（需 access_token 與 agentid）。
    此函式為佔位：請在取得 corp secret 後實作 gettoken 與 message/send。
    """
    logger.info(
        "WeChat application message stub: user=%s len=%s (implement with gettoken + message/send)",
        user_id,
        len(content),
    )
