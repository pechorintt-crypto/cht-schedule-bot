"""Хендер «Моя группа» — выбор и смена группы."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.database.crud import get_user, set_user_group
from src.bot.utils.schedule_cache import get_schedule_for_day
from src.parser.schedule_normalizer import extract_unique_groups
from src.bot.keyboards.inline import groups_list_keyboard, back_keyboard
from src.bot.keyboards.reply import get_main_menu
from src.bot.states.fsm_states import GroupSelect
from src.common.constants import MSG_GROUP_SAVED

router = Router()


@router.message(F.text == "👥 Моя группа")
async def my_group(message: Message, state: FSMContext):
    user = await get_user(message.from_user.id)
    current = user.get("group_name") if user else None

    # Собираем все группы из кэша текущего дня (пн) как стартовый список
    lessons = await get_schedule_for_day(0)
    groups = extract_unique_groups(lessons)

    if not groups:
        await message.answer(
            "⚠️ Список групп пуст. Расписание ещё не загружено. Попробуйте позже.",
            reply_markup=get_main_menu(),
        )
        return

    text = f"Текущая группа: <b>{current or 'не выбрана'}</b>\n\nВыберите группу:"
    await state.set_state(GroupSelect.waiting)
    await message.answer(
        text,
        reply_markup=groups_list_keyboard(groups, page=0),
    )


@router.callback_query(F.data.startswith("group:"), GroupSelect.waiting)
async def cb_select_group(callback: CallbackQuery, state: FSMContext):
    group = callback.data.split(":", 1)[1]
    await set_user_group(callback.from_user.id, group)
    await state.clear()

    await callback.message.edit_text(
        MSG_GROUP_SAVED.format(group=group),
        reply_markup=back_keyboard(),
    )
    await callback.message.answer(
        "Главное меню:",
        reply_markup=get_main_menu(),
    )
    await callback.answer()


@router.callback_query(F.data.startswith("groups_page:"))
async def cb_groups_page(callback: CallbackQuery, state: FSMContext):
    page = int(callback.data.split(":", 1)[1])
    lessons = await get_schedule_for_day(0)
    from src.parser.schedule_normalizer import extract_unique_groups

    groups = extract_unique_groups(lessons)
    await callback.message.edit_reply_markup(
        reply_markup=groups_list_keyboard(groups, page=page)
    )
    await callback.answer()