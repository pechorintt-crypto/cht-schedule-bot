"""Inline-клавиатуры бота."""

from __future__ import annotations

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from src.common.constants import WEEKDAY_RU, WEEKDAY_RU_SHORT
from src.common.constants import BTN_BACK


def groups_list_keyboard(
    groups: list[str], page: int = 0, per_page: int = 10
) -> InlineKeyboardMarkup:
    """Клавиатура со списком групп и пагинацией."""
    builder = InlineKeyboardBuilder()

    start = page * per_page
    end = start + per_page
    page_groups = groups[start:end]

    for group in page_groups:
        builder.button(text=group, callback_data=f"group:{group}")

    # Пагинация
    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️", callback_data=f"groups_page:{page - 1}")
        )
    if end < len(groups):
        nav_buttons.append(
            InlineKeyboardButton(text="▶️", callback_data=f"groups_page:{page + 1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    builder.button(text=BTN_BACK, callback_data="menu:back")
    builder.adjust(2, 2, 2, 2, 2, 1)
    return builder.as_markup()


def teachers_list_keyboard(
    teachers: list[str], page: int = 0, per_page: int = 10
) -> InlineKeyboardMarkup:
    """Клавиатура со списком преподавателей и пагинацией."""
    builder = InlineKeyboardBuilder()

    start = page * per_page
    end = start + per_page
    page_teachers = teachers[start:end]

    for teacher in page_teachers:
        builder.button(text=teacher, callback_data=f"teacher:{teacher}")

    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️", callback_data=f"teachers_page:{page - 1}")
        )
    if end < len(teachers):
        nav_buttons.append(
            InlineKeyboardButton(text="▶️", callback_data=f"teachers_page:{page + 1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    builder.button(text=BTN_BACK, callback_data="menu:back")
    builder.adjust(2, 2, 2, 2, 2, 1)
    return builder.as_markup()


def rooms_list_keyboard(
    rooms: list[str], page: int = 0, per_page: int = 10
) -> InlineKeyboardMarkup:
    """Клавиатура со списком кабинетов и пагинацией."""
    builder = InlineKeyboardBuilder()

    start = page * per_page
    end = start + per_page
    page_rooms = rooms[start:end]

    for room in page_rooms:
        builder.button(text=room, callback_data=f"room:{room}")

    nav_buttons = []
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️", callback_data=f"rooms_page:{page - 1}")
        )
    if end < len(rooms):
        nav_buttons.append(
            InlineKeyboardButton(text="▶️", callback_data=f"rooms_page:{page + 1}")
        )
    if nav_buttons:
        builder.row(*nav_buttons)

    builder.button(text=BTN_BACK, callback_data="menu:back")
    builder.adjust(2, 2, 2, 2, 2, 1)
    return builder.as_markup()


def day_selection_keyboard() -> InlineKeyboardMarkup:
    """Клавиатура выбора дня недели (для просмотра недели)."""
    builder = InlineKeyboardBuilder()
    for day_idx in range(5):
        builder.button(
            text=WEEKDAY_RU[day_idx],
            callback_data=f"weekday:{day_idx}",
        )
    builder.button(text=BTN_BACK, callback_data="menu:back")
    builder.adjust(2, 2, 1)
    return builder.as_markup()


def notifications_keyboard(enabled: bool) -> InlineKeyboardMarkup:
    """Клавиатура управления уведомлениями."""
    builder = InlineKeyboardBuilder()
    status = "ВКЛ" if enabled else "ВЫКЛ"
    builder.button(
        text=f"Уведомления: {status}",
        callback_data="notify:toggle",
    )
    builder.button(text="⏰ Время", callback_data="notify:time")
    builder.button(text=BTN_BACK, callback_data="menu:back")
    builder.adjust(1)
    return builder.as_markup()


def back_keyboard() -> InlineKeyboardMarkup:
    """Простая кнопка «Назад»."""
    builder = InlineKeyboardBuilder()
    builder.button(text=BTN_BACK, callback_data="menu:back")
    return builder.as_markup()