"""Оркестрация обновления расписания: скачивание → парсинг → кэш → БД."""

from __future__ import annotations

import json
import logging
from typing import Optional

from src.common.constants import DAY_PDF_URLS
from src.common.exceptions import ScheduleDownloadError, ScheduleParseError
from src.config import settings
from src.database.crud import (
    get_cached_schedule,
    get_pdf_meta,
    set_cached_schedule,
    upsert_pdf_meta,
)
from src.parser.pdf_downloader import download_pdf
from src.parser.pdf_parser import parse_pdf
from src.parser.schedule_normalizer import (
    normalize_lessons,
    extract_unique_groups,
)

logger = logging.getLogger("cht_bot.parser")


async def update_day_schedule(day: int) -> dict:
    """Обновить расписание для одного дня недели.

    Возвращает статистику обновления.
    """
    url = DAY_PDF_URLS[day]
    stats = {
        "day": day,
        "downloaded": False,
        "parsed": False,
        "lessons_count": 0,
        "groups_count": 0,
        "changed": False,
        "error": None,
    }

    # Проверяем, нужно ли скачивать (сравниваем хеш)
    existing_meta = await get_pdf_meta(day)

    try:
        content, file_hash = await download_pdf(url)
        stats["downloaded"] = True

        if existing_meta and existing_meta.get("file_hash") == file_hash:
            logger.info("PDF дня %s не изменился, пропускаем парсинг", day)
            stats["changed"] = False
            # Кэш уже должен быть в БД
            cached = await get_cached_schedule(f"schedule_day_{day}")
            if cached:
                lessons = json.loads(cached)
                stats["lessons_count"] = len(lessons)
                stats["groups_count"] = len(extract_unique_groups(lessons))
                return stats

    except ScheduleDownloadError as exc:
        stats["error"] = str(exc)
        logger.error("Ошибка скачивания дня %s: %s", day, exc)
        return stats

    # Парсим PDF
    try:
        raw_lessons = parse_pdf(content, day=day)
        stats["parsed"] = True
    except ScheduleParseError as exc:
        stats["error"] = str(exc)
        logger.error("Ошибка парсинга дня %s: %s", day, exc)
        return stats

    # Нормализуем
    lessons = normalize_lessons(raw_lessons, day=day)
    stats["lessons_count"] = len(lessons)
    stats["groups_count"] = len(extract_unique_groups(lessons))

    # Сохраняем в кэш
    cache_key = f"schedule_day_{day}"
    await set_cached_schedule(cache_key, json.dumps(lessons, ensure_ascii=False))
    await upsert_pdf_meta(day, url, file_hash)
    stats["changed"] = True

    logger.info(
        "День %s обновлён: %s уроков, %s групп", day, stats["lessons_count"], stats["groups_count"]
    )
    return stats


async def update_all_days() -> list[dict]:
    """Обновить расписание на все будние дни."""
    results = []
    for day in range(5):  # пн-пт
        result = await update_day_schedule(day)
        results.append(result)
    return results


async def get_day_schedule_from_cache(day: int) -> list[dict]:
    """Получить расписание дня из кэша БД."""
    import json

    cache_key = f"schedule_day_{day}"
    cached = await get_cached_schedule(cache_key)
    if cached:
        return json.loads(cached)
    return []