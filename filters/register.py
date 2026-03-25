from datetime import datetime, timedelta

from aiogram.filters import BaseFilter
from aiogram.types import Message, CallbackQuery

from database.models.user import User


class RegisterFilter(BaseFilter):
    async def __call__(self, message: Message | CallbackQuery, user: User) -> bool:
        return True
        # if user.is_register:
        #     return True
        #
        # if user.is_demo:
        #     if user.demo_at and (datetime.now() - user.demo_at) <= timedelta(hours=24):
        #         return True
        #     else:
        #         if isinstance(message, Message):
        #             await message.answer('❌ Ваш демо-период истек. Пожалуйста, зарегистрируйтесь командой /start.')
        #         else:
        #             await message.answer('❌ Ваш демо-период истек. Пожалуйста, зарегистрируйтесь командой /start.', show_alert=True)
        #         return False
        #
        # return False
