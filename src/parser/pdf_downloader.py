"""Асинхронное скачивание PDF-файлов расписания с сайта ЧКТ."""

from __future__ import annotations

import hashlib
import os
from typing import Optional

import httpx

from src.common.constants import DAY_PDF_URLS, MAIN_SCHEDULE_PDF_URL
from src.common.exceptions import ScheduleDownloadError
from src.config import settings


async def download_pdf(url: str, dest_dir: str | None = None) -> tuple[bytes, str]:
    """Скачать PDF по URL.

    Возвращает (содержимое_файла, sha256_хеш).
    """
    dest_dir = dest_dir or settings.CACHE_DIR
    os.makedirs(dest_dir, exist_ok=True)

    async with httpx.AsyncClient(timeout=60.0, follow_redirects=True) as client:
        try:
            resp = await client.get(url)
            resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise ScheduleDownloadError(f"Не удалось скачать {url}: {exc}") from exc

    content = resp.content
    file_hash = hashlib.sha256(content).hexdigest()
    return content, file_hash


async def save_pdf(content: bytes, filename: str, dest_dir: str | None = None) -> str:
    """Сохранить PDF на диск и вернуть путь."""
    dest_dir = dest_dir or settings.CACHE_DIR
    os.makedirs(dest_dir, exist_ok=True)
    path = os.path.join(dest_dir, filename)
    with open(path, "wb") as f:
        f.write(content)
    return path


async def download_all_day_pdfs() -> dict[int, tuple[bytes, str]]:
    """Скачать все PDF по дням недели.

    Возвращает {день: (содержимое, хеш)}.
    """
    result: dict[int, tuple[bytes, str]] = {}
    for day, url in DAY_PDF_URLS.items():
        content, file_hash = await download_pdf(url)
        result[day] = (content, file_hash)
    return result