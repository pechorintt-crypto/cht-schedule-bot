"""Приведение распарсенных уроков к единому формату."""

from __future__ import annotations

import re
from typing import Optional

# Тип урока после нормализации
Lesson = dict


def normalize_lessons(
    raw_lessons: list[dict], day: int, week_type: int = 0
) -> list[Lesson]:
    """Нормализовать список уроков для одного дня.

    day: 0=пн ... 4=пт
    week_type: 0=все недели, 1=числитель, 2=знаменатель
    """
    normalized: list[Lesson] = []

    for lesson in raw_lessons:
        group = lesson.get("group", "").strip()
        subject = lesson.get("subject", "").strip()
        teacher = lesson.get("teacher", "").strip()
        room = lesson.get("room", "").strip()

        # Определяем номер пары: сначала из парсера (pair_number_raw), потом по времени
        pair_number_raw = lesson.get("pair_number_raw", "")
        if pair_number_raw:
            match = re.search(r"(\d+)", pair_number_raw)
            pair_number = int(match.group(1)) if match else _pair_number_from_time(lesson.get("time_start", ""))
        else:
            pair_number = _pair_number_from_time(lesson.get("time_start", ""))

        normalized.append(
            {
                "pair_number": pair_number,
                "time_start": lesson.get("time_start", ""),
                "time_end": lesson.get("time_end", ""),
                "group": group,
                "subject": subject,
                "teacher": teacher,
                "room": room,
                "day": day,
                "week_type": week_type,
            }
        )

    # Сортируем по номеру пары
    normalized.sort(key=lambda l: l["pair_number"])
    return normalized


def _pair_number_from_time(time_str: str) -> int:
    """Определить номер пары по времени начала."""
    time_map = {
        "08:00": 1,
        "09:50": 2,
        "11:50": 3,
        "13:30": 4,
        "14:10": 4,
        "15:30": 5,
        "16:00": 5,
        "17:10": 6,
        "17:40": 6,
        "18:50": 7,
        "19:20": 7,
    }
    return time_map.get(time_str.strip(), 99)


def extract_unique_groups(lessons: list[Lesson]) -> list[str]:
    """Извлечь уникальные группы из списка уроков."""
    groups = sorted({l["group"] for l in lessons if l["group"]})
    return groups


def extract_unique_teachers(lessons: list[Lesson]) -> list[str]:
    """Извлечь уникальных преподавателей."""
    teachers = sorted({l["teacher"] for l in lessons if l["teacher"]})
    return teachers


def extract_unique_rooms(lessons: list[Lesson]) -> list[str]:
    """Извлечь уникальные кабинеты."""
    rooms = sorted({l["room"] for l in lessons if l["room"]})
    return rooms


def filter_by_group(lessons: list[Lesson], group: str) -> list[Lesson]:
    """Отфильтровать уроки по группе."""
    return [l for l in lessons if l["group"] == group]


def filter_by_teacher(lessons: list[Lesson], teacher: str) -> list[Lesson]:
    """Отфильтровать уроки по преподавателю."""
    return [l for l in lessons if l["teacher"] == teacher]


def filter_by_room(lessons: list[Lesson], room: str) -> list[Lesson]:
    """Отфильтровать уроки по кабинету."""
    return [l for l in lessons if l["room"] == room]