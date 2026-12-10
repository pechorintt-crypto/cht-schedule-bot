"""Извлечение таблиц расписания из PDF (pdfplumber)."""

from __future__ import annotations

import io
import re
from typing import Optional

import pdfplumber

from src.common.exceptions import ScheduleParseError


def _clean_cell(value: Optional[str]) -> str:
    if value is None:
        return ""
    return " ".join(str(value).split())


def _split_cell_lines(value: str) -> list[str]:
    """Разбить ячейку на строки по переносам."""
    if not value:
        return []
    return [line.strip() for line in str(value).split("\n") if line.strip()]


def _pair_number_to_time(pair_str: str, day: int) -> tuple[str, str]:
    """Определить время пары по номеру и дню недели."""
    match = re.search(r"(\d+)", pair_str)
    if not match:
        return "", ""
    pair_num = int(match.group(1))

    # Пн/Вт/Пт vs Ср/Чт
    if day in (1, 3):
        bell_pairs = [
            (1, "08:00", "09:30"),
            (2, "09:50", "11:20"),
            (3, "11:50", "13:20"),
            (4, "14:10", "15:40"),
            (5, "16:00", "17:30"),
            (6, "17:40", "19:10"),
            (7, "19:20", "20:50"),
        ]
    else:
        bell_pairs = [
            (1, "08:00", "09:30"),
            (2, "09:50", "11:20"),
            (3, "11:50", "13:20"),
            (4, "13:30", "15:00"),
            (5, "15:30", "17:00"),
            (6, "17:10", "18:40"),
            (7, "18:50", "20:20"),
        ]

    for num, start, end in bell_pairs:
        if num == pair_num:
            return start, end
    return "", ""


def _is_group_cell(value: str) -> bool:
    """Проверяет, выглядит ли ячейка как название группы (например, Б-11, Ф-21, Л-12)."""
    if not value:
        return False
    v = value.strip()
    return bool(re.match(r"^[А-ЯЁA-Z]{1,3}[-]?\d{1,3}", v))


def _is_header_row(row: list[str]) -> bool:
    """Проверяет, является ли строка заголовком таблицы."""
    if not row or len(row) < 1:
        return True
    first = _clean_cell(row[0]).lower()
    if any(word in first for word in ["груп", "№ п.", "номер", "предмет", "преподавател", "ауд"]):
        return True
    return False


def _parse_row(
    row: list[str], day: int
) -> list[dict]:
    """Парсит одну строку таблицы в уроки.

    Поддерживает две структуры:
    - 5 колонок (дни 0, 1, 4): [Группа, № п., Предмет, Преподаватель, Ауд.]
    - 9 колонок (дни 2, 3): [Группа, № п., None, Предмет, None, Преподаватель, None, Ауд., None]
    """
    lessons: list[dict] = []

    if _is_header_row(row):
        return lessons

    group = _clean_cell(row[0]) if len(row) > 0 else ""
    if not group or not _is_group_cell(group):
        return lessons

    pairs_cell = _clean_cell(row[1]) if len(row) > 1 else ""

    # Определяем структуру по количеству колонок
    if len(row) >= 9:
        # Дни 2, 3: 9 колонок с None между ними
        subjects_cell = _clean_cell(row[3]) if len(row) > 3 else ""
        teachers_cell = _clean_cell(row[5]) if len(row) > 5 else ""
        rooms_cell = _clean_cell(row[7]) if len(row) > 7 else ""
    else:
        # Дни 0, 1, 4: 5 колонок без пустых
        subjects_cell = _clean_cell(row[2]) if len(row) > 2 else ""
        teachers_cell = _clean_cell(row[3]) if len(row) > 3 else ""
        rooms_cell = _clean_cell(row[4]) if len(row) > 4 else ""

    pairs = _split_cell_lines(pairs_cell)
    subjects = _split_cell_lines(subjects_cell)
    teachers = _split_cell_lines(teachers_cell)
    rooms = _split_cell_lines(rooms_cell)

    max_len = max(len(pairs), len(subjects), len(teachers), len(rooms))

    for i in range(max_len):
        pair = pairs[i] if i < len(pairs) else ""
        subject = subjects[i] if i < len(subjects) else ""
        teacher = teachers[i] if i < len(teachers) else ""
        room = rooms[i] if i < len(rooms) else ""

        if not pair or not subject:
            continue

        time_start, time_end = _pair_number_to_time(pair, day)

        lessons.append(
            {
                "group": group,
                "subject": subject,
                "teacher": teacher,
                "room": room,
                "time_start": time_start,
                "time_end": time_end,
                "raw_time": pair,
                "pair_number_raw": pair,
            }
        )

    return lessons


def parse_pdf_with_pdfplumber(content: bytes, day: int) -> list[dict]:
    """Парсинг PDF через pdfplumber."""
    lessons: list[dict] = []

    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            tables = page.extract_tables()
            for table in tables:
                for row in table:
                    if not row or len(row) < 3:
                        continue
                    lessons.extend(_parse_row(row, day))

    if not lessons:
        raise ScheduleParseError("pdfplumber не извлек уроков из PDF")

    return lessons


def parse_pdf(content: bytes, day: int) -> list[dict]:
    """Парсинг PDF с указанием дня недели для корректного времени звонков."""
    try:
        return parse_pdf_with_pdfplumber(content, day)
    except Exception as exc:
        raise ScheduleParseError(f"Не удалось распарсить PDF: {exc}") from exc