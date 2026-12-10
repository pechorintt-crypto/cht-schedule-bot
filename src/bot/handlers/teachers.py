"""Хендер «Преподаватели»."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.bot.utils.schedule_cache import get_schedule_for_day
from src.parser.schedule_normalizer import (
    extract_unique_teachers,
    filter_by_teacher,
)
from src.bot.utils.formatters import format_teacher_schedule
from src.bot.keyboards.inline import teachers_list_keyboard, back_keyboard
from src.bot.keyboards.reply import get_main_menu
from src.bot.states.fsm_states import TeacherSelect
from src.common.constants import WEEKDAY_RU

router = Router()


@router.message(F.text == "👨‍🏫 Преподаватели")
async def teachers_list(message: Message, state: FSMContext):
    lessons = await get_schedule_for_day(0)
    teachers = extract_unique_teachers(lessons)

    if not teachers:
        await message.answer(
            "⚠️ Список преподавателей пуст. Расписание ещё не загружено.",
            reply_markup=get_main_menu(),
        )
        return

    await state.set_state(TeacherSelect.waiting)
    await message.answer(
        "Выберите преподавателя:",
        reply_markup=teachers_list_keyboard(teachers, page=0),
    )


@router.callback_query(F.data.startswith("teacher:"), TeacherSelect.waiting)
async def cb_show_teacher(callback: CallbackQuery, state: FSMContext):
    teacher = callback.data.split(":", 1)[1]
    await state.clear()

    # Показываем расписание преподавателя на сегодня (день 0 = пн)
    lessons_all = await get_schedule_for_day(0)
    lessons = filter_by_teacher(lessons_all, teacher)

    text = format_teacher_schedule(
        lessons, teacher, WEEKDAY_RU[0]
    )
    await callback.message.edit_text(text, reply_markup=back_keyboard())
    await callback.answer()


@router.callback_query(F.data.startswith("teachers_page:"))
async def cb_teachers_page(callback: CallbackQuery, state: FSMContext):
    page = int(callback.data.split(":", 1)[1])
    lessons = await get_schedule_for_day(0)
    teachers = extract_unique_teachers(lessons)
    await callback.message.edit_reply_markup(
        reply_markup=teachers_list_keyboard(teachers, page=page)
    )
    await callback.answer()