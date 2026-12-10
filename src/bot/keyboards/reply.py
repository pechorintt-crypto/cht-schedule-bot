"""Reply-клавиатура главного меню."""

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

from src.common.constants import (
    BTN_TODAY,
    BTN_TOMORROW,
    BTN_WEEK,
    BTN_MY_GROUP,
    BTN_TEACHERS,
    BTN_ROOMS,
    BTN_NOTIFICATIONS,
    BTN_BELLS,
)


def get_main_menu() -> ReplyKeyboardMarkup:
    """Главное меню бота."""
    keyboard = [
        [
            KeyboardButton(text=BTN_TODAY),
            KeyboardButton(text=BTN_TOMORROW),
        ],
        [
            KeyboardButton(text=BTN_WEEK),
            KeyboardButton(text=BTN_MY_GROUP),
        ],
        [
            KeyboardButton(text=BTN_TEACHERS),
            KeyboardButton(text=BTN_ROOMS),
        ],
        [
            KeyboardButton(text=BTN_NOTIFICATIONS),
            KeyboardButton(text=BTN_BELLS),
        ],
    ]
    return ReplyKeyboardMarkup(
        keyboard=keyboard,
        resize_keyboard=True,
        input_field_placeholder="Выберите действие…",
    )