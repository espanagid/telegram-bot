from aiogram import Router
from aiogram.types import CallbackQuery, FSInputFile

from filters import DataFilter, BlockFilter, RegisterFilter
from keyboards.users import inline

router = Router()

@router.callback_query(DataFilter('feedback'), BlockFilter(), RegisterFilter())
async def call_feedback(callback: CallbackQuery):
    photo = FSInputFile(path='resources/img/feedback.jpg')
    text = ('Если у вас возникли вопросы или предложения пишите сюда: @Atlix_Vitalii\n\n'
            'По поводу индивидуальных тренировок, вам поможет наш тренер Елизавета: @trener_elizaveta\n\n'
            'По вопросам правильного питания, составления индивидуального плана питания, на связи наш нутрициолог.')
    keyboard = inline.menu()

    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)
