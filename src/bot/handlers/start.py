"""Хендер /start и главного меню."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.config import settings
from src.database.crud import upsert_user, get_user, set_user_group
from src.parser.schedule_updater import update_all_days
from src.bot.keyboards.reply import get_main_menu
from src.bot.keyboards.inline import back_keyboard
from src.bot.states.fsm_states import GroupSelect
from src.common.constants import MSG_START, MSG_WELCOME, MSG_GROUP_NOT_SET

router = Router()


@router.message(F.text == "/start")
async def cmd_start(message: Message, state: FSMContext):
    await upsert_user(
        user_id=message.from_user.id,
        username=message.from_user.username,
        first_name=message.from_user.first_name,
        last_name=message.from_user.last_name,
    )
    user = await get_user(message.from_user.id)

    if user and user.get("group_name"):
        await message.answer(
            MSG_WELCOME.format(group=user["group_name"]),
            reply_markup=get_main_menu(),
        )
    else:
        await message.answer(
            MSG_START,
            reply_markup=get_main_menu(),
        )
        await state.set_state(GroupSelect.waiting)
        await message.answer(
            MSG_GROUP_NOT_SET,
            reply_markup=back_keyboard(),
        )


@router.message(Command("update"))
async def cmd_update(message: Message):
    """Обновление расписания (только для администратора)."""
    admin_ids = [
        int(x.strip()) for x in (settings.ADMIN_USER_IDS or "").split(",") if x.strip()
    ]
    if message.from_user.id not in admin_ids:
        await message.answer("⛆ У тебя нет прав на эту команду.")
        return

    await message.answer("🔄 Обновляю расписание с сайта ЧКТ, подождите…")
    try:
        results = await update_all_days()
        total_lessons = sum(r["lessons_count"] for r in results)
        total_groups = sum(r["groups_count"] for r in results)
        errors = [r for r in results if r.get("error")]

        text = (
            f"✅ Обновление завершено.\n"
            f"Уроков: {total_lessons}\n"
            f"Групп: {total_groups}\n"
        )
        if errors:
            text += f"\n⚠️ Ошибок: {len(errors)}"

        await message.answer(text)
    except Exception as exc:
        await message.answer(f"❌ Ошибка обновления: {exc}")


@router.callback_query(F.data == "menu:back")
async def cb_back(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer(
        "Главное меню:",
        reply_markup=get_main_menu(),
    )
    await callback.answer()
