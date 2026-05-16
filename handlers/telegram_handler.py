import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import asyncio

from app.config import get_settings
from app.crew import arun

logger = logging.getLogger(__name__)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    text = update.message.text.strip()
    logger.info(f"Telegram 收到: {text}")

    try:
        result = await arun(user_input=text)
        reply = result.get("response", "抱歉，我目前無法理解，請再試一次。")
        if any(kw in text for kw in ["真人", "人工", "客服", "轉接"]):
            reply = "好的，我已為您轉接人工客服，請稍等一下～"
        await update.message.reply_text(reply)
    except Exception as e:
        logger.error(f"處理失敗: {e}")
        await update.message.reply_text("系統忙碌中，請稍後再試。")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("歡迎使用 SalesFlow AI 客服助手！\n\n請直接輸入您的問題，我會盡快回覆您。")

def main():
    settings = get_settings()
    if not settings.telegram_bot_token:
        logger.error("❌ TELEGRAM_BOT_TOKEN 未設定！")
        return

    app = Application.builder().token(settings.telegram_bot_token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("🤖 Telegram 智慧客服 Bot 已啟動！ (Ctrl+C 停止)")
    app.run_polling()

if __name__ == "__main__":
    main()   # 改成直接呼叫 main()，避免 asyncio.run 衝突
