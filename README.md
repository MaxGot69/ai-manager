## AI Manager — Telegram-бот и API для записи на услуги с YandexGPT и Bitrix24

Проект состоит из:
- **Telegram-бота** на `aiogram 3`, который:
  - ведёт диалог с пользователем как AI-менеджер (YandexGPT),
  - умеет записывать на услуги (провайдеры / услуги / дата / время),
  - показывает список текущих записей пользователя.
- **FastAPI-сервиса**, который:
  - предоставляет тестовый эндпоинт для проверки YandexGPT (`/test-gpt`),
  - даёт админское API для управления провайдерами/услугами и просмотра бронирований.
- **Интеграции с Bitrix24** через входящий вебхук: при создании брони создаётся лид в CRM.

### Основные компоненты

- `main.py` — запуск Telegram-бота.
- `app/main.py` — FastAPI-приложение.
- `app/models.py` — SQLAlchemy-модели (Company, User, Provider, Service, Booking и др.).
- `app/database.py` — настройка async SQLAlchemy и инициализация БД.
- `app/yandex_gpt.py` — асинхронная обёртка над YandexGPT.
- `app/bitrix.py` — отправка брони в Bitrix24.
- `bot/handlers.py` — логика бота (меню, запись, GPT-чат).
- `bot/keyboards.py` и `bot/states.py` — клавиатуры и состояния FSM.
- `docker-compose.yml` и `Dockerfile` — запуск через Docker.

### Переменные окружения (.env)

Создайте файл `.env` в корне проекта со значениями:

```env
TELEGRAM_TOKEN=ваш_telegram_бот_токен

# YandexGPT
YC_FOLDER_ID=ваш_yandex_cloud_folder_id
YANDEX_TOKEN=ваш_yandex_gpt_api_key

# API key для админского FastAPI
API_KEY=любой_сложный_ключ_для_admin_api

# Bitrix24
# Пример: https://<portal>.bitrix24.ru/rest/<user_id>/<webhook_code>/crm.lead.add.json
BITRIX_WEBHOOK_URL=полный_url_вебхука_для_crm.lead.add.json
```

БД и Redis по умолчанию настраиваются через `docker-compose.yml`:

```env
DATABASE_URL=postgresql+asyncpg://user:password@db:5432/mydb
REDIS_URL=redis://redis:6379
```

### Запуск в Docker

1. Установите Docker и Docker Compose.
2. В корне проекта создайте `.env` (см. выше).
3. Запустите:

```bash
docker-compose up --build
```

Будут подняты сервисы:
- `api` — FastAPI (`http://localhost:8000`),
- `bot` — Telegram-бот,
- `db` — Postgres,
- `redis` — Redis.

### Использование админского API

Все административные эндпоинты требуют заголовок:

```http
X-API-Key: <API_KEY из .env>
```

- Список провайдеров:
  - `GET /admin/providers`
- Создать провайдера:
  - `POST /admin/providers`
  - Тело (JSON): `{"name": "...", "category": "...", "city": "...", "address": "...", "phone": "...", "description": "...", "rating": 0, "is_active": true}`
- Список услуг:
  - `GET /admin/services`
- Создать услугу:
  - `POST /admin/services`
  - Тело (JSON): `{"provider_id": 1, "name": "...", "price": 1000, "duration_minutes": 60, "is_active": true}`
- Список бронирований:
  - `GET /admin/bookings`

### Сценарий работы бота

1. Пользователь пишет `/start` в Telegram.
2. Бот:
   - создаёт/обновляет пользователя в БД,
   - показывает главное меню:
     - `📋 Записаться на услугу`,
     - `🤖 Спросить AI`,
     - `📅 Мои записи`,
     - `📞 Контакты`.
3. При выборе **записи на услугу**:
   - выбор категории,
   - ввод города,
   - выбор провайдера,
   - выбор услуги,
   - ввод имени и телефона,
   - ввод даты и времени,
   - подтверждение бронирования.
4. При подтверждении:
   - создаётся запись в таблице `bookings`,
   - (если указан `BITRIX_WEBHOOK_URL`) создаётся лид в Bitrix24.
5. В разделе **“Мои записи”** пользователь видит список своих бронирований.

### Деплой на свой сервер

На сервере с Docker:

```bash
git clone <репозиторий> ai-manager
cd ai-manager
cp .env.example .env  # если вы подготовите шаблон, иначе создайте .env вручную
docker-compose up -d --build
```

Рекомендуется:
- закрыть прямой SSH-доступ паролем и использовать ключи,
- не хранить `.env` в репозитории,
- настроить обратный прокси (Nginx/Caddy) для доступа к FastAPI по HTTPS,
- ограничить доступ к `/admin/*` по сети (VPN/бастион) + `X-API-Key`.

