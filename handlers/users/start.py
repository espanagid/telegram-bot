from datetime import datetime

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, FSInputFile

from database import User
from filters import BlockFilter, RegisterFilter, DataFilter
from keyboards.users import inline
from utils.messages import answer_to_edit_message

router = Router()


@router.callback_query(DataFilter('demo'), BlockFilter())
async def call_demo(callback: CallbackQuery, user: User):
    if user.is_demo:
        text = '❌ У вас уже был активирован демо доступ.'
        await callback.answer(text=text, show_alert=True)
        return

    user.is_demo = True
    user.demo_at = datetime.now()
    user.save()

    text = '🔥 Демо доступ активирован. Пропишите /start.'
    await callback.message.edit_text(text=text)


@router.message(CommandStart(), BlockFilter(), RegisterFilter())
async def cmd_start_register(message: Message, state: FSMContext):
    photo = FSInputFile(path='resources/img/main.jpg')
    text = ('Добро пожаловать в фитнес-клуб <b>ATLIX</b>\n\n'
    'В одиночку прийти к своей цели можно, но гораздо сложнее, чем когда тебя окружает целая команда помощников:\n\n'
    '- Профессиональные <b>фитнес-тренеры</b> клуба Alex FITNESS подготовили серию тренировок, которые подходят как для начинающих, так и для продвинутых.\n\n'
    '- <b>Диетологи</b> для Вас собрали более 180 вкусных и полезных ПП рецептов.\n\n'
    '- В нашей группе для общения, вы найдете единомышленников, которые с вами на одной волне, а худеть вместе всегда легче и интереснее!\n\n')
    keyboard = inline.menu()

    await message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(DataFilter('start'), BlockFilter(), RegisterFilter())
async def call_catalog(callback: CallbackQuery):
    photo = FSInputFile(path='resources/img/main.jpg')
    text = ('Добро пожаловать в фитнес-клуб <b>ATLIX</b>\n\n'
    'В одиночку прийти к своей цели можно, но гораздо сложнее, чем когда тебя окружает целая команда помощников:\n\n'
    '- Профессиональные <b>фитнес-тренеры</b> клуба Alex FITNESS подготовили серию тренировок, которые подходят как для начинающих, так и для продвинутых.\n\n'
    '- <b>Диетологи</b> для Вас собрали более 150 вкусных и полезных ПП рецептов.\n\n'
    '- В нашей группе для общения, вы найдете единомышленников, которые с вами на одной волне, а худеть вместе всегда легче и интереснее!\n\n')
    keyboard = inline.menu()

    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)


@router.message(CommandStart(), BlockFilter())
@router.callback_query(DataFilter('start_menu'), BlockFilter())
async def cmd_start(message: Message | CallbackQuery, state: FSMContext):
    text = ('👋 Привет, Ваш аккаунт <b>не зарегистрирован</b>!\n\n'
            'Выберите дальнейшее действие 👇🏻')
    keyboard = inline.register()

    await answer_to_edit_message(message, text=text, reply_markup=keyboard)
    await state.clear()
