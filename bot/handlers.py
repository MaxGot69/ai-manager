# bot/handlers.py
import os
import aiohttp
from aiogram import Router, F
from aiogram.types import Message, KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import User
from app.yandex_gpt import ask_yandex_gpt

router = Router()

YANDEX_MAPS_KEY = os.getenv("YANDEX_MAPS_KEY")

SYSTEM_PROMPT = """Ты — AI-менеджер, умный помощник сервиса по записи на услуги.
Отвечай кратко, по делу, дружелюбно.
Если спрашивают про запись на услуги — помоги разобраться.
Если пользователь хочет найти барбершоп, салон, мастера — попроси его поделиться геолокацией или указать адрес.
Отвечай на том же языке на котором пишет пользователь."""


# Кнопка геолокации
def geo_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📍 Поделиться геолокацией", request_location=True)],
            [KeyboardButton(text="❌ Отмена")]
        ],
        resize_keyboard=True,
        one_time_keyboard=True
    )


# Поиск организаций через Yandex Maps API
async def search_places(lat: float, lon: float, query: str = "барбершоп") -> list:
    url = "https://search-maps.yandex.ru/v1/"
    params = {
        "text": query,
        "ll": f"{lon},{lat}",
        "spn": "0.05,0.05",
        "type": "biz",
        "lang": "ru_RU",
        "apikey": YANDEX_MAPS_KEY,
        "results": 5
    }
    async with aiohttp.ClientSession() as session:
        async with session.get(url, params=params) as response:
            if response.status == 200:
                data = await response.json()
                features = data.get("features", [])
                places = []
                for f in features:
                    name = f["properties"].get("name", "Без названия")
                    address = f["properties"].get("description", "Адрес неизвестен")
                    coords = f["geometry"]["coordinates"]
                    maps_link = f"https://yandex.ru/maps/?ll={coords[0]},{coords[1]}&z=17&pt={coords[0]},{coords[1]},pm2rdm"
                    places.append({
                        "name": name,
                        "address": address,
                        "link": maps_link
                    })
                return places
    return []


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(User.telegram_id == str(message.from_user.id))
        )
        user = result.scalar_one_or_none()
        if not user:
            user = User(
                telegram_id=str(message.from_user.id),
                username=message.from_user.username,
                full_name=message.from_user.full_name
            )
            session.add(user)
            await session.commit()

    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        f"Я AI-менеджер — просто напиши мне что тебя интересует, "
        f"и я отвечу! 🤖\n\n"
        f"Можешь спросить про услуги, записаться или просто поболтать 😊",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(Command("clear"))
async def cmd_clear(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "🗑 История очищена! Начнём заново 😊",
        reply_markup=ReplyKeyboardRemove()
    )


@router.message(Command("near"))
async def cmd_near(message: Message, state: FSMContext):
    await message.answer(
        "📍 Поделись геолокацией — найду ближайшие места!",
        reply_markup=geo_keyboard()
    )


# Обработка геолокации
@router.message(F.location)
async def handle_location(message: Message, state: FSMContext):
    try:
        lat = message.location.latitude
        lon = message.location.longitude

        await state.update_data(lat=lat, lon=lon)

        thinking = await message.answer(
            "🔍 Ищу ближайшие места...",
            reply_markup=ReplyKeyboardRemove()
        )

        data = await state.get_data()
        last_query = data.get("last_search_query", "барбершоп")

        import logging
        logging.info(f"Поиск: lat={lat}, lon={lon}, query={last_query}, key={YANDEX_MAPS_KEY}")

        places = await search_places(lat, lon, last_query)

        await thinking.delete()

        if not places:
            await message.answer(
                "😔 К сожалению, ничего не нашёл рядом.\n"
                "Попробуй написать что именно ищешь!"
            )
            return

        result_text = f"📍 Нашёл {len(places)} мест рядом с тобой:\n\n"
        for i, place in enumerate(places, 1):
            result_text += (
                f"{i}. 🏪 *{place['name']}*\n"
                f"   📌 {place['address']}\n"
                f"   🗺 [Открыть на карте]({place['link']})\n\n"
            )

        await message.answer(result_text, parse_mode="Markdown")

    except Exception as e:
        import logging
        logging.error(f"Ошибка геолокации: {e}", exc_info=True)
        await message.answer("😔 Произошла ошибка при поиске. Попробуй позже!")


# Обработка кнопки Отмена
@router.message(F.text == "❌ Отмена")
async def handle_cancel(message: Message, state: FSMContext):
    await message.answer(
        "Отменено! Чем могу помочь? 😊",
        reply_markup=ReplyKeyboardRemove()
    )


# Обработка текстовых сообщений
@router.message(F.text)
async def search_places(lat: float, lon: float, query: str = "барбершоп") -> list:
    import logging
    url = "https://search-maps.yandex.ru/v1/"
    params = {
        "text": query,
        "ll": f"{lon},{lat}",
        "spn": "0.05,0.05",
        "type": "biz",
        "lang": "ru_RU",
        "apikey": YANDEX_MAPS_KEY,
        "results": 5
    }
    
    logging.info(f"🗺 Запрос к Yandex Maps: {url}")
    logging.info(f"🗺 Параметры: {params}")
    
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url, params=params) as response:
                status = response.status
                text = await response.text()
                logging.info(f"🗺 Статус ответа: {status}")
                logging.info(f"🗺 Ответ: {text[:500]}")
                
                if status == 200:
                    import json
                    data = json.loads(text)
                    features = data.get("features", [])
                    places = []
                    for f in features:
                        name = f["properties"].get("name", "Без названия")
                        address = f["properties"].get("description", "Адрес неизвестен")
                        coords = f["geometry"]["coordinates"]
                        maps_link = f"https://yandex.ru/maps/?ll={coords[0]},{coords[1]}&z=17&pt={coords[0]},{coords[1]},pm2rdm"
                        places.append({
                            "name": name,
                            "address": address,
                            "link": maps_link
                        })
                    return places
                else:
                    logging.error(f"🗺 Ошибка API: {status} - {text}")
                    return []
    except Exception as e:
        logging.error(f"🗺 Исключение: {e}", exc_info=True)
        return []

    # Ключевые слова для поиска мест
    search_keywords = [
        "найди", "найти", "ищу", "поищи", "барбершоп",
        "салон", "мастер", "рядом", "недалеко", "поблизости"
    ]

    text_lower = message.text.lower()
    is_search = any(keyword in text_lower for keyword in search_keywords)

    # Если пользователь ищет место — сохраняем запрос и предлагаем геолокацию
    if is_search:
        await state.update_data(last_search_query=message.text)

        # Проверяем есть ли уже геолокация
        lat = data.get("lat")
        lon = data.get("lon")

        if lat and lon:
            # Уже есть геолокация — сразу ищем
            thinking = await message.answer("🔍 Ищу...")
            places = await search_places(lat, lon, message.text)
            await thinking.delete()

            if places:
                result_text = f"📍 Нашёл {len(places)} мест:\n\n"
                for i, place in enumerate(places, 1):
                    result_text += (
                        f"{i}. 🏪 *{place['name']}*\n"
                        f"   📌 {place['address']}\n"
                        f"   🗺 [Открыть на карте]({place['link']})\n\n"
                    )
                await message.answer(result_text, parse_mode="Markdown")
                return

    history.append({
        "role": "user",
        "text": message.text
    })

    thinking = await message.answer("⏳ Думаю...")

    context = "\n".join([
        f"{'Пользователь' if m['role'] == 'user' else 'Ассистент'}: {m['text']}"
        for m in history[-10:]
    ])

    # Если ищет место — добавляем в промпт что нужно предложить геолокацию
    extra_prompt = ""
    if is_search:
        extra_prompt = "\nПользователь ищет место. Предложи нажать кнопку /near чтобы поделиться геолокацией и найти ближайшие места."

    answer = await ask_yandex_gpt(context, system_prompt=SYSTEM_PROMPT + extra_prompt)

    history.append({
        "role": "assistant",
        "text": answer
    })

    await state.update_data(history=history[-20:])
    await thinking.delete()
    await message.answer(f"🤖 {answer}")