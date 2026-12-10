"""Исключения бота."""


class BotError(Exception):
    """Базовое исключение бота."""


class ScheduleParseError(BotError):
    """Ошибка парсинга расписания."""


class ScheduleDownloadError(BotError):
    """Ошибка скачивания PDF."""


class UserNotFoundError(BotError):
    """Пользователь не найден в БД."""


class GroupNotFoundError(BotError):
    """Группа не найдена в расписании."""