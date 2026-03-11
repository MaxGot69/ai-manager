# bot/keyboards.py
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton
)


def main_menu():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📋 Записаться на услугу")],
            [KeyboardButton(text="🤖 Спросить AI")],
            [KeyboardButton(text="📅 Мои записи")],
            [KeyboardButton(text="📞 Контакты")]
        ],
        resize_keyboard=True
    )
    return keyboard


def categories_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="💇 Красота и уход", callback_data="cat_beauty")],
            [InlineKeyboardButton(text="🏋️ Спорт и фитнес", callback_data="cat_sport")],
            [InlineKeyboardButton(text="🏥 Медицина", callback_data="cat_medical")],
            [InlineKeyboardButton(text="🔧 Ремонт и сервис", callback_data="cat_repair")],
            [InlineKeyboardButton(text="📚 Обучение", callback_data="cat_education")],
            [InlineKeyboardButton(text="🔙 Назад", callback_data="back_main")]
        ]
    )
    return keyboard


def providers_keyboard(providers: list):
    buttons = []
    for p in providers:
        buttons.append([
            InlineKeyboardButton(
                text=f"⭐ {p.rating} | {p.name}",
                callback_data=f"provider_{p.id}"
            )
        ])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_categories")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def services_keyboard(services: list):
    buttons = []
    for s in services:
        buttons.append([
            InlineKeyboardButton(
                text=f"{s.name} — {s.price}₽",
                callback_data=f"service_{s.id}"
            )
        ])
    buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data="back_providers")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_keyboard():
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="✅ Подтвердить", callback_data="confirm_booking"),
                InlineKeyboardButton(text="❌ Отменить", callback_data="cancel_booking")
            ]
        ]
    )
    return keyboard


def cancel_keyboard():
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="❌ Отмена")]],
        resize_keyboard=True
    )
    return keyboard