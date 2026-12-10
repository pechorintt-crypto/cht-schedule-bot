"""Вспомогательные функции."""

from datetime import datetime, timedelta

try:
    from zoneinfo import ZoneInfo
except ImportError:  # Python < 3.9
    from backports.zoneinfo import ZoneInfo


def get_moscow_now() -> datetime:
    """Текущее время по Москве."""
    return datetime.now(ZoneInfo("Europe/Moscow"))


def get_today_weekday() -> int:
    """Текущий день недели (0=пн ... 6=вс)."""
    return get_moscow_now().weekday()


def get_tomorrow_weekday() -> int:
    """День недели завтра."""
    return (get_moscow_now() + timedelta(days=1)).weekday()


def is_weekend(day: int) -> bool:
    """Является ли день выходным."""
    return day in (5, 6)


def format_date_for_day(day_offset: int = 0) -> str:
    """Форматировать дату для отображения."""
    from src.common.constants import WEEKDAY_RU

    dt = get_moscow_now() + timedelta(days=day_offset)
    return f"{dt.day:02d}.{dt.month:02d} ({WEEKDAY_RU[dt.weekday()]})"