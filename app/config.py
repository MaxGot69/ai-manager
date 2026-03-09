# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

# YandexGPT
YANDEX_FOLDER_ID = os.getenv("YC_FOLDER_ID")
YANDEX_TOKEN = os.getenv("YANDEX_TOKEN")

# База данных
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://user:password@localhost:5433/mydb"
)

# Redis
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379")