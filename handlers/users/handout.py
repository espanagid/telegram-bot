from aiogram import Router
from aiogram.types import CallbackQuery, FSInputFile

from filters import DataFilter, BlockFilter, RegisterFilter
from keyboards.users import inline

router = Router()

@router.callback_query(DataFilter('handout'), BlockFilter(), RegisterFilter())
async def call_feedback(callback: CallbackQuery):
    photo = FSInputFile(path='resources/img/handout.jpg')
    text = ('<b>РАЗДАЁМ БЕСПЛАТНО ТОВАРЫ ДЛЯ ТЕСТА</b>\n\n'
            'Когда мы вводим новинки, либо вносим изменения в старые модели, на регулярной основе мы '
            'раздаем бесплатно наш товар своим клиентам, чтобы они его "протестировали", выявили основные '
            'плюсы и минусы, чтобы мы могли сделать свой товар практически идеальным.\n\n'
            'Вступайте в наш канал бесплатных раздач, чтобы не упустить свой шанс и быть среди первых: https://t.me/+rq47wtCDxSRmZmZi')
    keyboard = inline.menu()

    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)
