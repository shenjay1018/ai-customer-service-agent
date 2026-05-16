from fastapi import FastAPI, Request
import uvicorn
import logging
import json

from app.config import get_settings
from app.crew import arun

logger = logging.getLogger(__name__)
app = FastAPI(title="AI 客服系統")

@app.get("/")
async def root():
    return {"status": "✅ 運行中", "webhook": "/line/webhook"}

@app.post("/line/webhook")
async def line_webhook(request: Request):
    try:
        body = await request.body()
        body_str = body.decode("utf-8")
        logger.info(f"【Line】收到 webhook: {body_str[:300]}...")

        data = json.loads(body_str)
        events = data.get("events", [])

        for event in events:
            if event.get("type") == "message" and event["message"].get("type") == "text":
                user_text = event["message"]["text"]
                reply_token = event.get("replyToken")

                if reply_token:
                    logger.info(f"【Line】用戶訊息: {user_text}")
                    result = await arun(user_input=user_text, channel="line")
                    reply_text = result.get("response", "抱歉，我目前無法理解您的問題。")

                    if any(kw in user_text for kw in ["真人", "人工", "客服", "轉接"]):
                        reply_text = "好的，我已為您轉接人工客服，請稍等一下～"

                    # 回覆 Line
                    import requests
                    settings = get_settings()
                    url = "https://api.line.me/v2/bot/message/reply"
                    headers = {
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {settings.line_channel_access_token}"
                    }
                    payload = {
                        "replyToken": reply_token,
                        "messages": [{"type": "text", "text": reply_text[:2000]}]
                    }
                    requests.post(url, headers=headers, json=payload)

        return {"status": "ok"}

    except Exception as e:
        logger.error(f"Line webhook 錯誤: {e}")
        return {"status": "error"}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
