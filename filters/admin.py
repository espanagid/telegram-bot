from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from database.models.user import User


class AdminFilter(BaseFilter):
    async def __call__(self, message: Message | CallbackQuery, user: User) -> bool:
        return user.is_admin
