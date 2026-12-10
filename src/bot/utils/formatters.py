"""Форматирование сообщений с расписанием."""

from __future__ import annotations

from src.common.constants import WEEKDAY_RU, MSG_NO_LESSONS, MSG_NO_LESSONS_DATE


def _lesson_block(lesson: dict) -> list[str]:
    """Сформировать блок одной пары в требуемом виде."""
    lines: list[str] = []

    pair_num = lesson.get("pair_number", 0)
    time_start = lesson.get("time_start", "")
    time_end = lesson.get("time_end", "")
    time_str = f"{time_start}–{time_end}" if time_end else time_start
    subject = lesson.get("subject", "").strip()
    teacher = lesson.get("teacher", "").strip()
    room = lesson.get("room", "").strip()

    # Построение (первая пара без конкретного времени окончания или pair_number=1 с временем)
    if pair_num == 1 and time_start and not time_end:
        lines.append(f"🏆 <b>Построение: {time_str}</b>")
        return lines

    # Пара отменена / не проводится
    if not subject or "не проводится" in subject.lower() or "пар нет" in subject.lower():
        lines.append(f"⛔ <b>Пара {pair_num} ({time_str})</b> — пары нет")
        if subject and "не проводится" not in subject.lower():
            lines.append(f"📖 По расписанию: {subject}")
        return lines

    # Обычная пара
    lines.append(f"📚 <b>Пара {pair_num} ({time_str})</b>")
    if room:
        lines.append(f"🏛 Аудитория: {room}")
    if subject:
        lines.append(f"📖 Предмет: {subject}")
    if teacher:
        lines.append(f"👨‍🏫 Преподаватель: {teacher}")
    return lines


def format_day_schedule(
    lessons: list[dict], day_name: str, group: str | None = None, date_str: str = ""
) -> str:
    """Форматировать расписание на один день."""
    if not lessons:
        return MSG_NO_LESSONS

    header = [f"📅 <b>{day_name}</b>"]
    if date_str:
        header.append(date_str)
    if group:
        header.append(f"Группа: <b>{group}</b>")
    header.append("")

    lines = header
    for lesson in lessons:
        lines.extend(_lesson_block(lesson))
        lines.append("")

    # Убираем последнюю пустую строку
    if lines and lines[-1] == "":
        lines.pop()

    return "\n".join(lines)


def format_week_schedule(
    weekly: dict[int, list[dict]], group: str | None = None, date_strings: dict[int, str] | None = None
) -> str:
    """Форматировать расписание на неделю."""
    date_strings = date_strings or {}
    lines = ["📅 <b>Расписание на неделю</b>"]
    if group:
        lines[0] = f"📅 <b>Расписание на неделю (группа {group})</b>"

    for day_idx in range(5):
        day_name = WEEKDAY_RU[day_idx]
        day_lessons = weekly.get(day_idx, [])
        date_str = date_strings.get(day_idx, "")

        lines.append(f"\n<b>{day_name}</b>")
        if date_str:
            lines.append(date_str)
        if group:
            lines.append(f"Группа: <b>{group}</b>")
        lines.append("")

        if not day_lessons:
            lines.append("Пар нет.")
            continue

        for lesson in day_lessons:
            lines.extend(_lesson_block(lesson))
            lines.append("")

        # Убираем последнюю пустую строку дня
        if lines and lines[-1] == "":
            lines.pop()

    return "\n".join(lines)


def format_bell_schedule() -> str:
    """Форматировать расписание звонков."""
    lines = ["🔔 <b>Расписание звонков</b>\n"]
    BELL_SCHEDULE = __import__("src.common.constants", fromlist=["BELL_SCHEDULE"]).BELL_SCHEDULE
    for entry in BELL_SCHEDULE:
        lines.append(f"<b>{entry['days']}</b>")
        for num, start, end in entry["lessons"]:
            lines.append(f"  {num}. {start} – {end}")
        lines.append("")
    return "\n".join(lines)


def format_teacher_schedule(
    lessons: list[dict], teacher: str, day_name: str
) -> str:
    """Форматировать расписание преподавателя на день."""
    if not lessons:
        return MSG_NO_LESSONS
    lines = [f"👨‍🏫 <b>{teacher}</b>\n📅 {day_name}\n"]
    for lesson in lessons:
        lines.extend(_lesson_block(lesson))
        lines.append("")
    if lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)


def format_room_schedule(
    lessons: list[dict], room: str, day_name: str
) -> str:
    """Форматировать расписание кабинета на день."""
    if not lessons:
        return MSG_NO_LESSONS
    lines = [f"🚪 <b>Кабинет {room}</b>\n📅 {day_name}\n"]
    for lesson in lessons:
        lines.extend(_lesson_block(lesson))
        lines.append("")
    if lines and lines[-1] == "":
        lines.pop()
    return "\n".join(lines)
