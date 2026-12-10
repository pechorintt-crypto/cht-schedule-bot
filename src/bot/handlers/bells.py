"""Хендер «Расписание звонков»."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message

from src.bot.utils.formatters import format_bell_schedule
from src.bot.keyboards.reply import get_main_menu

router = Router()


@router.message(F.text == "🔔 Расписание звонков")
async def show_bells(message: Message):
    text = format_bell_schedule()
    await message.answer(text, reply_markup=get_main_menu())