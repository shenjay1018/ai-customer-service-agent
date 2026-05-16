"""Detect message language; default Traditional Chinese copy for ambiguous short text."""

from __future__ import annotations

import logging
import re

from langdetect import LangDetectException, detect

logger = logging.getLogger(__name__)

ZH_TW_HINT = re.compile(r"[\u4e00-\u9fff]")


def detect_language(text: str) -> str:
    cleaned = (text or "").strip()
    if not cleaned:
        return "zh-tw"
    if ZH_TW_HINT.search(cleaned):
        try:
            code = detect(cleaned)
        except LangDetectException:
            return "zh-tw"
        if code in ("zh-cn", "zh-tw", "zh"):
            return "zh-tw" if code != "zh-cn" else "zh-cn"
        return code
    try:
        return detect(cleaned)
    except LangDetectException:
        return "en"


def language_instruction(code: str) -> str:
    mapping = {
        "zh-tw": "請以繁體中文回覆，語氣專業友善。",
        "zh-cn": "请使用简体中文回复，语气专业友善。",
        "ja": "日本語で丁寧に返信してください。",
        "ko": "한국어로 정중하게 답변하세요.",
    }
    return mapping.get(
        code,
        "Reply in the same language as the user, concise and professional.",
    )
