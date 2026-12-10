"""Работа с кэшем расписания (обёртка над БД)."""

from __future__ import annotations

import json

from src.database.crud import get_cached_schedule


async def get_schedule_for_day(day: int) -> list[dict]:
    """Получить расписание для дня из кэша."""
    cache_key = f"schedule_day_{day}"
    cached = await get_cached_schedule(cache_key)
    if cached:
        return json.loads(cached)
    return []