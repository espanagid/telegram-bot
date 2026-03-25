from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile

from database import VideoCategory, Video
from filters import DataFilter, BlockFilter, RegisterFilter
from keyboards.users import inline
from keyboards.users.factory import VideoCategoryS

router = Router()

@router.callback_query(DataFilter('video'), BlockFilter(), RegisterFilter())
async def call_catalog(callback: CallbackQuery):
    categories = VideoCategory.select()

    photo = FSInputFile(path='resources/img/video.jpg')
    text = ('<b>ATLIX</b> - тренируйся вместе с нами 🔥\n\n'
            '<b>Профессиональные фитнес-тренеры</b> из клуба <u>Alex FITNESS</u> специально для Вас подготовили серию тренировок разного уровня. Заниматься можно в любое время и в любом месте.\n\n'
            '<b>Каждая тренировка</b> фитнес-тренером будет неизбежно приближать Вас к результату!')
    keyboard = inline.video_category(categories, router)

    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)


@router.callback_query(VideoCategoryS.filter(), BlockFilter(), RegisterFilter())
async def list_video(callback: CallbackQuery, callback_data: VideoCategoryS, state: FSMContext):
    catalogs = Video.select().where(Video.category == callback_data.id)
    if catalogs.count() == 0:
        text = '❌ В данной категории видео не найдено.'
        await callback.answer(text=text, show_alert=True)
        return

    catalogs_order = []
    for catalog in catalogs:
        data = {
            'id': catalog.id,
            'name': catalog.name,
            'description': catalog.description,
            'file': catalog.file,
            'is_photo': catalog.is_photo
        }
        catalogs_order.append(data)

    order = catalogs_order[0]

    text = ''
    file = order['file']
    if order['name']:
        text += f'\n\n<b>{order["name"]}</b>'
    if order['description']:
        text += f'\n{order["description"]}'

    keyboard = inline.video(1, len(catalogs_order))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.set_data({'catalogs': catalogs_order, 'index': 0})


@router.callback_query(F.data == 'video_back', BlockFilter(), RegisterFilter())
async def call_video_back(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    catalogs = data['catalogs']
    index = data['index']

    if index == 0:
        new_index = len(catalogs) - 1
    else:
        new_index = index - 1

    order = catalogs[new_index]

    text = ''
    file = order['file']
    if order['name']:
        text += f'\n\n<b>{order["name"]}</b>'
    if order['description']:
        text += f'\n{order["description"]}'

    keyboard = inline.video(new_index+1, len(catalogs))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(F.data == 'video_next', BlockFilter(), RegisterFilter())
async def call_video_next(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    catalogs = data['catalogs']
    index = data['index']

    if index + 1 == len(catalogs):
        new_index = 0
    else:
        new_index = index + 1

    order = catalogs[new_index]

    text = ''
    file = order['file']
    if order['name']:
        text += f'\n\n<b>{order["name"]}</b>'
    if order['description']:
        text += f'\n{order["description"]}'

    keyboard = inline.video(new_index+1, len(catalogs))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})
