"""Append conversation rows to Google Sheets via service account."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

import gspread
from google.oauth2.service_account import Credentials

from app.config import get_settings
from app.models.schemas import Channel, ConversationLogRow

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def _client():
    settings = get_settings()
    path = settings.google_sheets_credentials_path
    if not path:
        raise RuntimeError("GOOGLE_SHEETS_CREDENTIALS_PATH not set")
    creds = Credentials.from_service_account_file(path, scopes=SCOPES)
    return gspread.authorize(creds)


def append_conversation(row: ConversationLogRow) -> None:
    settings = get_settings()
    if not settings.google_sheet_id:
        logger.debug("Google Sheet ID missing; skip logging.")
        return
    try:
        gc = _client()
        sh = gc.open_by_key(settings.google_sheet_id)
        ws = sh.worksheet(settings.google_sheet_worksheet)
    except Exception as e:  # noqa: BLE001
        logger.warning("Sheets init failed: %s", e)
        return

    ts = row.timestamp_utc.astimezone(timezone.utc).isoformat()
    values = [
        ts,
        row.channel.value,
        row.user_id,
        row.user_message,
        row.bot_reply,
        row.language,
        str(row.needs_human),
        row.notes,
    ]
    try:
        ws.append_row(values, value_input_option="USER_ENTERED")
    except Exception as e:  # noqa: BLE001
        logger.warning("Sheets append failed: %s", e)


def ensure_worksheet_headers() -> None:
    """Optional: call once to create header row if sheet is empty."""
    settings = get_settings()
    if not settings.google_sheet_id:
        return
    try:
        gc = _client()
        sh = gc.open_by_key(settings.google_sheet_id)
        try:
            ws = sh.worksheet(settings.google_sheet_worksheet)
        except gspread.WorksheetNotFound:
            ws = sh.add_worksheet(
                title=settings.google_sheet_worksheet,
                rows=1000,
                cols=10,
            )
        if ws.row_values(1):
            return
        ws.append_row(
            [
                "timestamp_utc",
                "channel",
                "user_id",
                "user_message",
                "bot_reply",
                "language",
                "needs_human",
                "notes",
            ]
        )
    except Exception as e:  # noqa: BLE001
        logger.warning("ensure_worksheet_headers: %s", e)
