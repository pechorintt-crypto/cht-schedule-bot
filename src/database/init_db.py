"""Точка инициализации БД при старте бота."""

import asyncio

from src.database.crud import init_db


async def main() -> None:
    await init_db()
    print("База данных инициализирована.")


if __name__ == "__main__":
    asyncio.run(main())