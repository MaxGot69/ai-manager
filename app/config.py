# app/config.py
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env (если есть)
load_dotenv()


class Settings:
    """Глобальные настройки приложения (бот + API)."""

    # Telegram
    TELEGRAM_TOKEN: str = os.getenv("TELEGRAM_TOKEN", "")

    # YandexGPT
    YANDEX_FOLDER_ID: str = os.getenv("YC_FOLDER_ID", "")
    YANDEX_TOKEN: str = os.getenv("YANDEX_TOKEN", "")

    # База данных и Redis
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://user:password@db:5432/mydb",
    )
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://redis:6379")

    # API key для административных/интеграционных запросов к FastAPI
    API_KEY: str = os.getenv("API_KEY", "")

    # Bitrix24: рекомендуется использовать входящий вебхук
    # Пример: https://<portal>.bitrix24.ru/rest/<user_id>/<webhook_code>/
    BITRIX_WEBHOOK_URL: str = os.getenv("BITRIX_WEBHOOK_URL", "")


settings = Settings()