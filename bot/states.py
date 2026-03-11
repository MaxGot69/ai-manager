# bot/states.py
from aiogram.fsm.state import State, StatesGroup


class BookingStates(StatesGroup):
    """Состояния для записи на услугу"""
    choosing_category = State()
    choosing_city = State()
    choosing_provider = State()
    choosing_service = State()
    entering_name = State()
    entering_phone = State()
    choosing_date = State()
    choosing_time = State()
    confirming = State()


class GPTStates(StatesGroup):
    """Состояния для общения с GPT"""
    waiting_question = State()


class UserStates(StatesGroup):
    """Общие состояния пользователя"""
    main_menu = State()
    in_chat = State()