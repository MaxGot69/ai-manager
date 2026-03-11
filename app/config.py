# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    TELEGRAM_TOKEN: str = os.getenv("TELEGRAM_TOKEN", "")
    YANDEX_FOLDER_ID: str = os.getenv("YC_FOLDER_ID", "")
    YANDEX_TOKEN: str = os.getenv("YANDEX_TOKEN", "")
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://user:password@db:5432/mydb"
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379")

settings = Settings()