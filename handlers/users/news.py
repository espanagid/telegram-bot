from aiogram import Router
from aiogram.types import CallbackQuery, FSInputFile

from filters import DataFilter, BlockFilter, RegisterFilter
from keyboards.users import inline

router = Router()

@router.callback_query(DataFilter('news'), BlockFilter(), RegisterFilter())
async def call_feedback(callback: CallbackQuery):
    photo = FSInputFile(path='resources/img/news.jpg')
    text = ('<b>ATLIX</b> – мотивируем на успех\n\n'
    	'Выкладываем интересную информацию, связанную с похудением и здоровым образом жизни, также там можно задать свой вопрос специалисту.\n\n'
    	'В нашей группе вы найдете единомышленников, которые с вами на одной волне, а худеть вместе всегда легче и интереснее!\n\n'
    	'Присоединяйтесь к нашему каналу: https://t.me/+QT0ZnWUwyhI4YWZi')
    keyboard = inline.menu()

    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)
