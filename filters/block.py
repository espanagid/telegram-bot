from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from database.models.user import User


class BlockFilter(BaseFilter):
    async def __call__(self, message: Message | CallbackQuery, user: User) -> bool:
        return not user.is_block
