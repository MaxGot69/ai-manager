import httpx

from app.config import settings
from app.models import Booking, Provider, Service, User


async def send_booking_to_bitrix(
    booking: Booking,
    user: User,
    provider: Provider,
    service: Service,
) -> None:
    """
    Отправка информации о бронировании в Bitrix24 через входящий вебхук.

    Ожидается, что settings.BITRIX_WEBHOOK_URL указывает на метод CRM,
    например: https://<portal>.bitrix24.ru/rest/.../crm.lead.add.json
    """
    if not settings.BITRIX_WEBHOOK_URL:
        # Интеграция не настроена — тихо выходим.
        return

    payload = {
        "fields": {
            "TITLE": f"Новая запись: {service.name} ({provider.name})",
            "NAME": booking.client_name or user.full_name or user.username or "Клиент",
            "PHONE": [
                {
                    "VALUE": booking.client_phone or user.phone or "",
                    "VALUE_TYPE": "WORK",
                }
            ],
            "COMMENTS": (
                f"Услуга: {service.name}\n"
                f"Провайдер: {provider.name}\n"
                f"Город: {provider.city}\n"
                f"Адрес: {provider.address or '-'}\n"
                f"Дата: {booking.booking_date or '-'}\n"
                f"Время: {booking.booking_time or '-'}\n"
                f"Статус: {booking.status}"
            ),
            "SOURCE_DESCRIPTION": "Telegram AI-менеджер",
        }
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            await client.post(
                settings.BITRIX_WEBHOOK_URL,
                json=payload,
            )
    except Exception:
        # Ошибка интеграции с Bitrix не должна ломать основную логику бота.
        return

