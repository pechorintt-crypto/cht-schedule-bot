"""Задачи планировщика: обновление расписания и уведомления."""

from __future__ import annotations

import logging
from datetime import time

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot

from src.parser.schedule_updater import update_all_days
from src.config import settings
from src.database.crud import get_users_with_notifications
from src.bot.utils.helpers import get_moscow_now

logger = logging.getLogger("cht_bot.scheduler")


async def job_update_schedule(bot: Bot):
    """Ежедневное обновление расписания с сайта ЧКТ."""
    logger.info("Запуск обновления расписания...")
    try:
        results = await update_all_days()
        for r in results:
            if r.get("error"):
                logger.warning("День %s: %s", r["day"], r["error"])
            else:
                logger.info(
                    "День %s: %s уроков, %s групп, изменено=%s",
                    r["day"], r["lessons_count"], r["groups_count"], r["changed"],
                )
    except Exception as exc:
        logger.exception("Ошибка обновления расписания: %s", exc)


async def job_send_notifications(bot: Bot):
    """Рассылка уведомлений пользователям."""
    users = await get_users_with_notifications()
    now = get_moscow_now()
    current_time = now.strftime("%H:%M")

    for user in users:
        notify_time = user.get("notify_time", "08:00")
        if notify_time != current_time:
            continue

        group = user.get("group_name")
        if not group:
            continue

        try:
            from src.bot.utils.schedule_cache import get_schedule_for_day
            from src.bot.utils.helpers import get_tomorrow_weekday, is_weekend
            from src.bot.utils.formatters import format_day_schedule
            from src.common.constants import WEEKDAY_RU

            day = get_tomorrow_weekday()
            if is_weekend(day):
                continue

            lessons_all = await get_schedule_for_day(day)
            lessons = [l for l in lessons_all if l.get("group") == group]

            if not lessons:
                continue

            text = format_day_schedule(
                lessons, f"Завтра — {WEEKDAY_RU[day]}", group=group
            )
            await bot.send_message(user["user_id"], text)
        except Exception as exc:
            logger.exception("Ошибка отправки уведомления пользователю %s: %s", user["user_id"], exc)


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    """Настроить и вернуть планировщик."""
    scheduler = AsyncIOScheduler(timezone=settings.TZ)

    # Обновление расписания — каждые N часов
    scheduler.add_job(
        job_update_schedule,
        "interval",
        hours=settings.SCHEDULE_UPDATE_INTERVAL_HOURS,
        args=[bot],
        id="update_schedule",
        replace_existing=True,
    )

    # Уведомления — каждую минуту проверяем, время ли прислать
    scheduler.add_job(
        job_send_notifications,
        "cron",
        minute="*",
        args=[bot],
        id="send_notifications",
        replace_existing=True,
    )

    return scheduler