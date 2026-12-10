"""Middleware для подгрузки контекста пользователя в состояние."""

from __future__ import annotations

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject

from src.database.crud import get_user


class UserContextMiddleware(BaseMiddleware):
    """Добавляет данные пользователя в data под ключом user_data."""

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if isinstance(event, Message) and event.from_user:
            user = await get_user(event.from_user.id)
            data["user_data"] = user or {}
        return await handler(event, data)