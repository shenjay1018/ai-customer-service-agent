from fastapi import FastAPI
import uvicorn

from handlers.line_handler import router as line_router

app = FastAPI(title="AI 多通道客服系統")

app.include_router(line_router, prefix="/line")

@app.get("/")
async def root():
    return {
        "status": "✅ AI 客服系統運行中",
        "supported": ["Line", "Telegram"]
    }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)