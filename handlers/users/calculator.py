from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message
from aiogram.filters import StateFilter

from filters import DataFilter, BlockFilter, RegisterFilter
from keyboards.users import inline
from keyboards.users.factory import Gender, Action, Purpose

router = Router()

@router.callback_query(DataFilter('calculator'), BlockFilter(), RegisterFilter())
async def call_catalog(callback: CallbackQuery):
    text = ('Рассчитайте сколько калорий вам нужно потреблять ежедневно для поддержания веса, похудения или набора массы.\n\n'
            'Выберите ваш пол:')
    keyboard = inline.calculator_gender()

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(Gender.filter(), BlockFilter(), RegisterFilter())
async def gender(callback: CallbackQuery, callback_data: Gender, state: FSMContext):
    await state.set_data({'gender': callback_data.name})

    text = 'Введите ваш возраст:'
    keyboard = inline.back(func='calculator')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.set_data({'gender': callback_data.name, 'msg_id': msg.message_id})
    await state.set_state('age_select')


@router.callback_query(DataFilter('gender'), BlockFilter(), RegisterFilter())
async def gender(callback: CallbackQuery, state: FSMContext):
    text = 'Введите ваш возраст:'
    keyboard = inline.back(func='calculator')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.update_data(msg_id=msg.message_id)
    await state.set_state('age_select')


@router.message(StateFilter('age_select'), BlockFilter(), RegisterFilter(), F.text)
async def age(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.delete_message(chat_id=message.from_user.id, message_id=data.get('msg_id'))

    keyboard = inline.back(func='calculator')

    if not message.text.isdigit() or not (0 <= int(message.text) <= 100):
        text = '❌ Вы должны ввести целое число от 0 до 100.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data(msg_id=msg.message_id)
        return

    text = 'Введите свой рост в см:'
    keyboard = inline.back(func='gender')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.update_data(age=int(message.text), msg_id=msg.message_id)
    await state.set_state('rost_select')


@router.callback_query(DataFilter('rost_select'), BlockFilter(), RegisterFilter())
async def gender(callback: CallbackQuery, state: FSMContext):
    text = 'Введите свой рост в см:'
    keyboard = inline.back(func='gender')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.update_data(msg_id=msg.message_id)
    await state.set_state('rost_select')


@router.message(StateFilter('rost_select'), BlockFilter(), RegisterFilter(), F.text)
async def rost_select(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.delete_message(chat_id=message.from_user.id, message_id=data.get('msg_id'))

    keyboard = inline.back(func='gender')

    if not message.text.isdigit() or not (0 <= int(message.text) <= 200):
        text = '❌ Вы должны ввести целое число от 0 до 200.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data(msg_id=msg.message_id)
        return

    text = 'Введите свой вес:'
    keyboard = inline.back(func='rost_select')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.update_data(rost=int(message.text), msg_id=msg.message_id)
    await state.set_state('ves_select')


@router.callback_query(DataFilter('ves_select'), BlockFilter(), RegisterFilter())
async def gender(callback: CallbackQuery, state: FSMContext):
    text = 'Введите свой вес:'
    keyboard = inline.back(func='rost_select')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.update_data(msg_id=msg.message_id)
    await state.set_state('ves_select')


@router.message(StateFilter('ves_select'), BlockFilter(), RegisterFilter(), F.text)
async def ves_select(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.delete_message(chat_id=message.from_user.id, message_id=data.get('msg_id'))

    keyboard = inline.back(func='rost_select')

    if not message.text.isdigit() or not (0 <= int(message.text) <= 200):
        text = '❌ Вы должны ввести целое число от 0 до 200.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data(msg_id=msg.message_id)
        return

    text = ('Дневная активность.\n\n'
            '•	Очень низкая (Редко выхожу из дома, почти весь день сижу)\n'
            '•	Низкая (Хожу в магазин или недолго прогуливаюсь)\n'
            '•	Средняя (Ежедневно гуляю не меньше часа)\n'
            '•	Высокая (Занимаюсь активными видами спорта/досуга 2-3 раза в неделю)\n'
            '•	Очень высокая (Регулярно занимаюсь спортом, минимум 5 раз в неделю)')

    keyboard = inline.action_day()

    await message.answer(text=text, reply_markup=keyboard)
    data = await state.get_data()
    await state.clear()
    await state.set_data(data)
    await state.update_data(ves=int(message.text))


@router.callback_query(Action.filter(), BlockFilter(), RegisterFilter())
async def action(callback: CallbackQuery, callback_data: Action, state: FSMContext):
    await state.update_data(action=callback_data.number)

    text = 'Ваша цель:'
    keyboard = inline.purpose()

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(DataFilter('action_select'), BlockFilter(), RegisterFilter())
async def action(callback: CallbackQuery):
    text = ('Дневная активность.\n\n'
            '•	Очень низкая (Редко выхожу из дома, почти весь день сижу)\n'
            '•	Низкая (Хожу в магазин или недолго прогуливаюсь)\n'
            '•	Средняя (Ежедневно гуляю не меньше часа)\n'
            '•	Высокая (Занимаюсь активными видами спорта/досуга 2-3 раза в неделю)\n'
            '•	Очень высокая (Регулярно занимаюсь спортом, минимум 5 раз в неделю)')

    keyboard = inline.action_day()

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(Purpose.filter(), BlockFilter(), RegisterFilter())
async def purpose(callback: CallbackQuery, callback_data: Purpose, state: FSMContext):
    data = await state.get_data()
    imt = data.get('ves') / ((data.get('rost') / 100) * 2)

    dci = (data.get('ves') * 10) + (data.get('rost') * 6.25) - (data.get('age') * 5)
    if data.get('gender') == 'Мужской':
        dci += 5
    else:
        dci -= 161

    if data.get('action') == 1:
        kfc_action = 1.15
    elif data.get('action') == 2:
        kfc_action = 1.25
    elif data.get('action') == 3:
        kfc_action = 1.38
    elif data.get('action') == 4:
        kfc_action = 1.55
    else:
        kfc_action = 1.9

    dci *= kfc_action

    if callback_data.number == 1:
        dci -= ((dci * 15) / 100)
    elif callback_data.number == 3:
        dci += ((dci * 15) / 100)

    text = (f'<b>Ваш индекс массы тела:</b> <u>{round(imt, 2)}</u>\n\n'
            f'Индекс массы тела (ИМТ) разработал Адольф Кетле более 150 лет назад, методом пользуются до сих пор.\n\n'
            f'•	ИМТ менее 18,5 — дефицит массы тела;\n'
            f'•	ИМТ от 18,5 до 24,9 — нормальный вес;\n'
            f'•	ИМТ от 25 до 30 — избыточный вес;\n'
            f'•	ИМТ больше 30 — ожирение.\n\n'
            f'<b>Ваша суточная норма калорий:</b> <u>{round(dci, 2)}</u>')

    keyboard = inline.back('recipes')
    await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.clear()
