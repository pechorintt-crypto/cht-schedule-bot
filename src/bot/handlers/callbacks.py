"""Общие callback-хендлеры (пагинация, назад и т.д.)."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import CallbackQuery

from src.bot.keyboards.reply import get_main_menu

router = Router()


@router.callback_query(F.data == "weekday:0")
@router.callback_query(F.data == "weekday:1")
@router.callback_query(F.data == "weekday:2")
@router.callback_query(F.data == "weekday:3")
@router.callback_query(F.data == "weekday:4")
async def cb_weekday(callback: CallbackQuery):
    day = int(callback.data.split(":")[1])
    # Заглушка — можно развить в отдельный хендер просмотра недели
    await callback.answer(f"День {day}")