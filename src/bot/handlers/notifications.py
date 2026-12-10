"""Хендер «Уведомления»."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.database.crud import get_user, set_user_notification
from src.bot.keyboards.inline import notifications_keyboard, back_keyboard
from src.bot.keyboards.reply import get_main_menu
from src.bot.states.fsm_states import NotifyTime

router = Router()


@router.message(F.text == "🔔 Уведомления")
async def notifications_menu(message: Message):
    user = await get_user(message.from_user.id)
    enabled = bool(user.get("notify_enabled")) if user else False
    await message.answer(
        "Настройка уведомлений о расписании:",
        reply_markup=notifications_keyboard(enabled),
    )


@router.callback_query(F.data == "notify:toggle")
async def cb_notify_toggle(callback: CallbackQuery):
    user = await get_user(callback.from_user.id)
    enabled = bool(user.get("notify_enabled")) if user else False
    await set_user_notification(callback.from_user.id, enabled=not enabled)
    await callback.message.edit_reply_markup(
        reply_markup=notifications_keyboard(not enabled)
    )
    status = "включены" if not enabled else "отключены"
    await callback.answer(f"Уведомления {status}")


@router.callback_query(F.data == "notify:time")
async def cb_notify_time(callback: CallbackQuery, state: FSMContext):
    await state.set_state(NotifyTime.waiting)
    await callback.message.edit_text(
        "Введите время уведомлений в формате ЧЧ:ММ (например, 08:00):",
        reply_markup=back_keyboard(),
    )
    await callback.answer()


@router.message(NotifyTime.waiting, F.text.regexp(r"^\d{2}:\d{2}$"))
async def process_notify_time(message: Message, state: FSMContext):
    time_str = message.text
    await set_user_notification(message.from_user.id, enabled=True, time_str=time_str)
    await state.clear()
    await message.answer(
        f"✅ Уведомления настроены на {time_str}",
        reply_markup=get_main_menu(),
    )


@router.message(NotifyTime.waiting)
async def process_notify_time_invalid(message: Message):
    await message.answer("⚠️ Неверный формат. Введите время как ЧЧ:ММ (например, 08:00).")