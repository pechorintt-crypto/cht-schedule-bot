"""CRUD-запросы к SQLite (aiosqlite)."""

from __future__ import annotations

from typing import Optional

import aiosqlite

from src.config import settings
from src.database.models import (
    PDF_META_TABLE_SQL,
    SCHEDULE_CACHE_TABLE_SQL,
    USERS_TABLE_SQL,
)


async def init_db() -> None:
    """Инициализация таблиц БД."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.execute(USERS_TABLE_SQL)
        await db.execute(PDF_META_TABLE_SQL)
        await db.execute(SCHEDULE_CACHE_TABLE_SQL)
        await db.commit()


# ---------- Users ----------

async def upsert_user(
    user_id: int,
    username: Optional[str] = None,
    first_name: Optional[str] = None,
    last_name: Optional[str] = None,
) -> None:
    """Создать или обновить пользователя."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO users (user_id, username, first_name, last_name, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username,
                first_name=excluded.first_name,
                last_name=excluded.last_name,
                updated_at=CURRENT_TIMESTAMP
            """,
            (user_id, username, first_name, last_name),
        )
        await db.commit()


async def get_user(user_id: int) -> Optional[dict]:
    """Получить пользователя по user_id."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM users WHERE user_id = ?", (user_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def set_user_group(user_id: int, group_name: str) -> None:
    """Установить группу пользователя."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.execute(
            """
            UPDATE users SET group_name = ?, updated_at = CURRENT_TIMESTAMP
            WHERE user_id = ?
            """,
            (group_name, user_id),
        )
        await db.commit()


async def set_user_notification(user_id: int, enabled: bool, time_str: str | None = None) -> None:
    """Настроить уведомления пользователя."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        if time_str is not None:
            await db.execute(
                """
                UPDATE users SET notify_enabled = ?, notify_time = ?, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                """,
                (1 if enabled else 0, time_str, user_id),
            )
        else:
            await db.execute(
                """
                UPDATE users SET notify_enabled = ?, updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
                """,
                (1 if enabled else 0, user_id),
            )
        await db.commit()


async def get_users_with_notifications() -> list[dict]:
    """Получить всех пользователей с включёнными уведомлениями."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT user_id, group_name, notify_time FROM users WHERE notify_enabled = 1 AND group_name IS NOT NULL"
        ) as cursor:
            return [dict(row) for row in await cursor.fetchall()]


# ---------- PDF meta ----------

async def get_pdf_meta(day: int) -> Optional[dict]:
    """Получить метаданные PDF по дню недели."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM pdf_meta WHERE day = ?", (day,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None


async def upsert_pdf_meta(day: int, url: str, file_hash: str | None) -> None:
    """Создать или обновить метаданные PDF."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO pdf_meta (day, url, file_hash, downloaded_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(day) DO UPDATE SET
                url=excluded.url,
                file_hash=excluded.file_hash,
                downloaded_at=CURRENT_TIMESTAMP
            """,
            (day, url, file_hash),
        )
        await db.commit()


# ---------- Schedule cache ----------

async def get_cached_schedule(cache_key: str) -> Optional[str]:
    """Получить кэш расписания по ключу."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        async with db.execute(
            "SELECT data FROM schedule_cache WHERE cache_key = ?", (cache_key,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else None


async def set_cached_schedule(cache_key: str, data: str) -> None:
    """Сохранить кэш расписания."""
    async with aiosqlite.connect(settings.DB_PATH) as db:
        await db.execute(
            """
            INSERT INTO schedule_cache (cache_key, data, updated_at)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(cache_key) DO UPDATE SET
                data=excluded.data,
                updated_at=CURRENT_TIMESTAMP
            """,
            (cache_key, data),
        )
        await db.commit()