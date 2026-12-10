"""Анти-флуд middleware."""

from __future__ import annotations

import time
from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject


class ThrottlingMiddleware(BaseMiddleware):
    """Простая защита от флуда: лимит сообщений на пользователя."""

    def __init__(self, rate_limit: float = 1.0):
        self.rate_limit = rate_limit
        self.last_time: Dict[int, float] = {}

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        if not isinstance(event, Message):
            return await handler(event, data)

        user_id = event.from_user.id
        now = time.monotonic()
        last = self.last_time.get(user_id, 0)

        if now - last < self.rate_limit:
            return  # Игнорируем сообщение

        self.last_time[user_id] = now
        return await handler(event, data)