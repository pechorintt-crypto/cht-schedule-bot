"""Состояния конечного автомата (FSM)."""

from aiogram.fsm.state import State, StatesGroup


class GroupSelect(StatesGroup):
    """Выбор группы пользователем."""
    waiting = State()


class TeacherSelect(StatesGroup):
    """Выбор преподавателя."""
    waiting = State()


class RoomSelect(StatesGroup):
    """Выбор кабинета."""
    waiting = State()


class NotifyTime(StatesGroup):
    """Настройка времени уведомлений."""
    waiting = State()