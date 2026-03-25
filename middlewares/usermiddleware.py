from typing import Callable, Dict, Any, Awaitable

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from database import User


class UsersMiddleware(BaseMiddleware):
    async def __call__(
            self,
            handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
            event: TelegramObject,
            data: Dict[str, Any],
    ) -> Any:

        user = data['event_from_user']
        data['user'], _ = User.get_or_create(
            id=user.id,
            defaults={'last_name': user.last_name, 'first_name': user.first_name, 'username': user.username}
        )

        return await handler(event, data)
