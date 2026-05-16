from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # LLM
    openai_api_key: Optional[str] = None
    xai_api_key: Optional[str] = None
    openai_model: str = "gpt-4o-mini"

    # Telegram
    telegram_bot_token: Optional[str] = None

    # Line
    line_channel_secret: Optional[str] = None
    line_channel_access_token: Optional[str] = None

    # 其他
    log_level: str = "INFO"

settings = Settings()

# 方便其他檔案使用
def get_settings():
    return settings
