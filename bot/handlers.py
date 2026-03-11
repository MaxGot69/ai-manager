# bot/handlers.py
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext

from app.database import AsyncSessionLocal
from app.models import User
from app.yandex_gpt import ask_yandex_gpt
from bot.keyboards import main_menu, categories_keyboard, cancel_keyboard
from bot.states import BookingStates, GPTStates, UserStates

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    async with AsyncSessionLocal() as session:
        from sqlalchemy import select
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
        f"Я AI-менеджер — помогу записаться на услугу "
        f"или ответить на любой вопрос.\n\n"
        f"Выбери что тебя интересует:",
        reply_markup=main_menu()
    )
    await state.set_state(UserStates.main_menu)


@router.message(F.text == "📋 Записаться на услугу")
async def booking_start(message: Message, state: FSMContext):
    await message.answer(
        "Выбери категорию услуги:",
        reply_markup=categories_keyboard()
    )
    await state.set_state(BookingStates.choosing_category)


@router.message(F.text == "🤖 Спросить AI")
async def gpt_start(message: Message, state: FSMContext):
    await message.answer(
        "Задай свой вопрос, я отвечу с помощью AI 🤖\n\n"
        "Для отмены напиши /cancel",
        reply_markup=cancel_keyboard()
    )
    await state.set_state(GPTStates.waiting_question)


@router.message(GPTStates.waiting_question)
async def gpt_answer(message: Message, state: FSMContext):
    if message.text == "❌ Отмена":
        await state.clear()
        await message.answer(
            "Вернулся в главное меню",
            reply_markup=main_menu()
        )
        return
    thinking = await message.answer("🤔 Думаю над ответом...")
    answer = await ask_yandex_gpt(message.text)
    await thinking.delete()
    await message.answer(f"🤖 {answer}", reply_markup=main_menu())
    await state.set_state(UserStates.main_menu)


@router.message(F.text == "📅 Мои записи")
async def my_bookings(message: Message):
    await message.answer(
        "📅 У тебя пока нет записей.\n\n"
        "Нажми '📋 Записаться на услугу' чтобы создать запись!",
        reply_markup=main_menu()
    )


@router.message(F.text == "📞 Контакты")
async def contacts(message: Message):
    await message.answer(
        "📞 Контакты:\n\n"
        "📧 Email: support@ai-manager.ru\n"
        "💬 Telegram: @ai_manager_support\n"
        "🌐 Сайт: ai-manager.ru",
        reply_markup=main_menu()
    )


@router.message(F.text == "❌ Отмена")
async def cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Вернулся в главное меню",
        reply_markup=main_menu()
    )
    await state.set_state(UserStates.main_menu)


@router.callback_query(F.data == "back_main")
async def back_to_main(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer(
        "Главное меню:",
        reply_markup=main_menu()
    )
    await callback.answer()