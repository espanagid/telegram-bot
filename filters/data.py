from aiogram.filters import BaseFilter
from aiogram.types import CallbackQuery


class DataFilter(BaseFilter):
    def __init__(self, data: str):
        self.data = data

    async def __call__(self, callback: CallbackQuery) -> bool:
        return callback.data == self.data
