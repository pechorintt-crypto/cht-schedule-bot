"""Точка входа бота."""

from __future__ import annotations

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand

from src.config import settings
from src.database.crud import init_db
from src.bot.middlewares.throttle import ThrottlingMiddleware
from src.bot.middlewares.user_context import UserContextMiddleware
from src.bot.scheduler.jobs import setup_scheduler
from src.bot.handlers import (
    start,
    today,
    tomorrow,
    week,
    my_group,
    teachers,
    rooms,
    bells,
    notifications,
    callbacks,
)

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/bot.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("cht_bot")


async def set_commands(bot: Bot):
    commands = [
        BotCommand(command="start", description="Запуск / главное меню"),
        BotCommand(command="update", description="Обновить расписание (админ)"),
    ]
    await bot.set_my_commands(commands)


async def on_startup(bot: Bot):
    await init_db()
    await set_commands(bot)
    logger.info("Бот запущен.")


async def on_shutdown():
    logger.info("Бот остановлен.")


async def main() -> None:
    bot = Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode="HTML"),
    )
    dp = Dispatcher(storage=MemoryStorage())

    dp.message.middleware(ThrottlingMiddleware(rate_limit=1.0))
    dp.message.middleware(UserContextMiddleware())
    dp.callback_query.middleware(UserContextMiddleware())

    dp.include_router(start.router)
    dp.include_router(today.router)
    dp.include_router(tomorrow.router)
    dp.include_router(week.router)
    dp.include_router(my_group.router)
    dp.include_router(teachers.router)
    dp.include_router(rooms.router)
    dp.include_router(bells.router)
    dp.include_router(notifications.router)
    dp.include_router(callbacks.router)

    scheduler = setup_scheduler(bot)
    scheduler.start()

    try:
        await on_startup(bot)
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        scheduler.shutdown()
        await on_shutdown()
        await bot.session.close()


def cli_main():
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    cli_main()
