from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile

from database import OrderCategory, Order
from filters import DataFilter, BlockFilter, RegisterFilter
from keyboards.users import inline
from keyboards.users.factory import CatalogCategory

router = Router()

@router.callback_query(DataFilter('catalog'), BlockFilter(), RegisterFilter())
async def call_catalog(callback: CallbackQuery):
    categories = OrderCategory.select()

    photo = FSInputFile(path='resources/img/order.jpg')
    text = ('<b>ATLIX</b> - одежда для похудения с эффектом сауны 🏃‍♀️\n\n'
	   'Вся наша спортивная одежда <u>сделана из специального материала</u>, который не пропускает воздух и благодаря этому создается <u>эффект сауны</u>, который способствует <u>сжиганию жира и выводу лишней воды из организма</u>. Помимо этого, наша одежда для похудения стильная и комфортная, что тоже очень важно!\n\n'
	'<b>Подходит для тренировок в зале, дома и на улице 💪</b>\n'
	'<b>Большая размерная сетка: от 44 до 60 размера ⚠</b>\n'
	'<b>Весь товар сертифицирован 💥</b>')
    keyboard = inline.catalog_category(categories, router)

    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)


@router.callback_query(CatalogCategory.filter(), BlockFilter(), RegisterFilter())
async def list_order(callback: CallbackQuery, callback_data: CatalogCategory, state: FSMContext):
    catalogs = Order.select().where(Order.category == callback_data.id)
    if catalogs.count() == 0:
        text = '❌ В данной категории товаров не найдено.'
        await callback.answer(text=text, show_alert=True)
        return

    catalogs_order = []
    for catalog in catalogs:
        data = {
            'id': catalog.id,
            'name': catalog.name,
            'description': catalog.description,
            'file': catalog.file,
            'is_photo': catalog.is_photo,
            'url': catalog.url
        }
        catalogs_order.append(data)

    order = catalogs_order[0]

    text = ''
    file = order['file']
    if order['name']:
        text += f'\n\n<b>{order["name"]}</b>'
    if order['description']:
        text += f'\n{order["description"]}'

    keyboard = inline.catalog(order['url'], 1, len(catalogs_order))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.set_data({'catalogs': catalogs_order, 'index': 0})


@router.callback_query(F.data == 'order_back', BlockFilter(), RegisterFilter())
async def call_order_back(callback: CallbackQuery, state: FSMContext):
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

    keyboard = inline.catalog(order['url'], new_index+1, len(catalogs))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(F.data == 'order_next', BlockFilter(), RegisterFilter())
async def call_order_back(callback: CallbackQuery, state: FSMContext):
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

    keyboard = inline.catalog(order['url'], new_index+1, len(catalogs))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(F.data == 'page', BlockFilter(), RegisterFilter())
async def call_order_back(callback: CallbackQuery):
    await callback.answer()
