"""Хендер «Кабинеты»."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.bot.utils.schedule_cache import get_schedule_for_day
from src.parser.schedule_normalizer import (
    extract_unique_rooms,
    filter_by_room,
)
from src.bot.utils.formatters import format_room_schedule
from src.bot.keyboards.inline import rooms_list_keyboard, back_keyboard
from src.bot.keyboards.reply import get_main_menu
from src.bot.states.fsm_states import RoomSelect
from src.common.constants import WEEKDAY_RU

router = Router()


@router.message(F.text == "🚪 Кабинеты")
async def rooms_list(message: Message, state: FSMContext):
    lessons = await get_schedule_for_day(0)
    rooms = extract_unique_rooms(lessons)

    if not rooms:
        await message.answer(
            "⚠️ Список кабинетов пуст. Расписание ещё не загружено.",
            reply_markup=get_main_menu(),
        )
        return

    await state.set_state(RoomSelect.waiting)
    await message.answer(
        "Выберите кабинет:",
        reply_markup=rooms_list_keyboard(rooms, page=0),
    )


@router.callback_query(F.data.startswith("room:"), RoomSelect.waiting)
async def cb_show_room(callback: CallbackQuery, state: FSMContext):
    room = callback.data.split(":", 1)[1]
    await state.clear()

    lessons_all = await get_schedule_for_day(0)
    lessons = filter_by_room(lessons_all, room)

    text = format_room_schedule(
        lessons, room, WEEKDAY_RU[0]
    )
    await callback.message.edit_text(text, reply_markup=back_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("rooms_page:"))
async def cb_rooms_page(callback: CallbackQuery, state: FSMContext):
    page = int(callback.data.split(":", 1)[1])
    lessons = await get_schedule_for_day(0)
    rooms = extract_unique_rooms(lessons)
    await callback.message.edit_reply_markup(
        reply_markup=rooms_list_keyboard(rooms, page=page)
    )
    await callback.answer()