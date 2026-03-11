# bot/handlers.py
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from sqlalchemy import select
from app.database import AsyncSessionLocal
from app.models import User
from app.yandex_gpt import ask_yandex_gpt

router = Router()

SYSTEM_PROMPT = """Ты — AI-менеджер, умный помощник. 
Отвечай кратко, по делу, дружелюбно. 
Если спрашивают про запись на услуги — помоги разобраться.
Отвечай на том же языке на котором пишет пользователь."""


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
        f"Можешь спросить про услуги, записаться или просто поболтать 😊"
    )


@router.message(Command("clear"))
async def cmd_clear(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("🗑 История очищена! Начнём заново 😊")


@router.message(F.text)
async def handle_message(message: Message, state: FSMContext):
    # Получаем историю сообщений из state
    data = await state.get_data()
    history = data.get("history", [])

    # Добавляем сообщение пользователя в историю
    history.append({
        "role": "user",
        "text": message.text
    })

    # Показываем что печатаем
    thinking = await message.answer("⏳ Думаю...")

    # Формируем контекст для GPT из истории
    context = "\n".join([
        f"{'Пользователь' if m['role'] == 'user' else 'Ассистент'}: {m['text']}"
        for m in history[-10:]  # последние 10 сообщений
    ])

    # Спрашиваем YandexGPT
    answer = await ask_yandex_gpt(context, system_prompt=SYSTEM_PROMPT)

    # Добавляем ответ в историю
    history.append({
        "role": "assistant",
        "text": answer
    })

    # Сохраняем историю (максимум 20 сообщений)
    await state.update_data(history=history[-20:])

    # Удаляем "Думаю..." и отправляем ответ
    await thinking.delete()
    await message.answer(f"🤖 {answer}")