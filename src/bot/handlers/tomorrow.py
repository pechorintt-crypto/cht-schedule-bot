"""Хендер «На завтра»."""

from __future__ import annotations

from aiogram import Router, F
from aiogram.types import Message
from datetime import timedelta

from src.database.crud import get_user
from src.bot.utils.schedule_cache import get_schedule_for_day
from src.bot.utils.helpers import get_tomorrow_weekday, is_weekend, get_moscow_now
from src.bot.utils.formatters import format_day_schedule
from src.common.constants import MSG_GROUP_NOT_SET, WEEKDAY_RU

router = Router()


@router.message(F.text == "📅 Завтра")
async def show_tomorrow(message: Message):
    user = await get_user(message.from_user.id)
    if not user or not user.get("group_name"):
        await message.answer(MSG_GROUP_NOT_SET)
        return

    day = get_tomorrow_weekday()
    if is_weekend(day):
        await message.answer("Завтра выходной. Пар нет. 🎉")
        return

    group = user["group_name"]
    lessons_all = await get_schedule_for_day(day)
    lessons = [l for l in lessons_all if l.get("group") == group]

    dt = get_moscow_now() + timedelta(days=1)
    date_str = f"{dt.day:02d}.{dt.month:02d}"

    if not lessons:
        await message.answer(f"Завтра ({date_str}) пар нет. 🎉")
        return

    text = format_day_schedule(
        lessons, WEEKDAY_RU[day], group=group, date_str=date_str
    )
    await message.answer(text)
