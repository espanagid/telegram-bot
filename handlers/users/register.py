from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.filters import StateFilter

from database import User, Code
from filters import DataFilter, BlockFilter, RegisterFilter
from utils.messages import answer_to_edit_message

router = Router()


@router.callback_query(DataFilter('registration'), BlockFilter())
async def call_registration(callback: CallbackQuery, state: FSMContext):
    text = '👤 Введите свое имя.'
    await answer_to_edit_message(callback, text)
    await state.set_state('user_name')


@router.message(StateFilter('user_name'), BlockFilter(), F.text)
async def state_user_name(message: Message, user: User, state: FSMContext):
    user.name = message.text
    user.save()

    text = '⚡️ Введите свой код-приглашение.'
    await answer_to_edit_message(message, text)
    await state.set_state('user_code')


@router.message(StateFilter('user_code'), BlockFilter(), F.text)
async def state_user_name(message: Message, user: User, state: FSMContext):
    code = Code.get_or_none((Code.code == message.text) & (Code.is_activate == False))
    if not code:
        text = '❌ Введенный код не найден или уже был активирован.'
        await answer_to_edit_message(message, text)
        return

    user.is_register = True
    user.save()

    code.is_activate = True
    code.save()

    text = ('✅ Регистрация завершена.\n\n'
            'Введите /start для открытия главного меню.')
    await answer_to_edit_message(message, text)
    await state.clear()
