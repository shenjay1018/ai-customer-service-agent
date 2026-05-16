"""LINE Webhook Handler - 簡易穩定版"""

from fastapi import APIRouter, Request, HTTPException
import logging
import asyncio

from app.config import get_settings
from app.crew import arun

logger = logging.getLogger(__name__)
router = APIRouter()

settings = get_settings()

@router.post("/webhook")
async def line_webhook(request: Request):
    """接收 Line 訊息"""
    try:
        body = await request.body()
        body_str = body.decode("utf-8")
        logger.info(f"Line 收到 webhook: {body_str[:300]}...")

        # 簡單解析（先不做完整 signature 驗證，測試用）
        import json
        data = json.loads(body_str)
        events = data.get("events", [])

        for event in events:
            if event.get("type") == "message" and event["message"].get("type") == "text":
                user_text = event["message"]["text"]
                reply_token = event.get("replyToken")

                if not reply_token:
                    continue

                logger.info(f"Line 用戶訊息: {user_text}")

                # 呼叫 AI
                result = await arun(user_input=user_text, channel="line")
                reply_text = result.get("response", "抱歉，我目前無法理解您的問題。")

                # 轉人工
                if any(kw in user_text for kw in ["真人", "人工", "客服", "轉接"]):
                    reply_text = "好的，我已為您轉接人工客服，請稍等一下～"

                # 回覆 Line
                from linebot.v3.messaging import MessagingApi, MessagingApiClient, TextMessage
                line_client = MessagingApi(MessagingApiClient(settings.line_channel_access_token))
                line_client.reply_message(
                    reply_token=reply_token,
                    messages=[TextMessage(text=reply_text[:2000])]
                )

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Line webhook 錯誤: {e}")
        return {"status": "error"}