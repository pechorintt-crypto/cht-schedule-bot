"""Хендер «На неделю»."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message
from datetime import timedelta

from src.database.crud import get_user
from src.bot.utils.schedule_cache import get_schedule_for_day
from src.bot.utils.formatters import format_week_schedule
from src.bot.utils.helpers import get_moscow_now
from src.common.constants import MSG_GROUP_NOT_SET, WEEKDAY_RU

router = Router()


@router.message(F.text == "📅 На неделю")
async def show_week(message: Message):
    user = await get_user(message.from_user.id)
    if not user or not user.get("group_name"):
        await message.answer(MSG_GROUP_NOT_SET)
        return

    group = user["group_name"]
    weekly = {}
    date_strings = {}
    now = get_moscow_now()
    for day in range(5):
        lessons_all = await get_schedule_for_day(day)
        weekly[day] = [l for l in lessons_all if l.get("group") == group]
        dt = now + timedelta(days=day)
        date_strings[day] = f"{dt.day:02d}.{dt.month:02d}"

    text = format_week_schedule(weekly, group=group, date_strings=date_strings)
    await message.answer(text)
