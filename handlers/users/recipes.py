from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile

from database import RecipesCategory, Recipes
from filters import DataFilter, BlockFilter, RegisterFilter
from keyboards.users import inline
from keyboards.users.factory import RecipesCategoryS

router = Router()

@router.callback_query(DataFilter('recipes'), BlockFilter(), RegisterFilter())
async def call_recipes(callback: CallbackQuery):
    categories = RecipesCategory.select()

    photo = FSInputFile(path='resources/img/recipes.jpg')
    text = ('<b>КНИГА ПП РЕЦЕПТОВ</b> 🥬 🥦 🍄\n\n'
		'Правильное питание – <b>это минимум +30% для достижения вашей цели!</b>\n\n'
		'Специально для Вас мы подготовили <b>более 150 видео рецептов</b>, которые помогут вам сбрасывать лишние килограммы, но при этом не отказывать себе в удовольствии.\n\n'
		'Для достижения максимального эффекта рекомендуем Вам обратиться к профессиональным диетологам <b>для составления индивидуального плана питания:</b> @')
    keyboard = inline.recipe_category(categories, router)

    await callback.message.delete()
    await callback.message.answer_photo(photo=photo, caption=text, reply_markup=keyboard)


@router.callback_query(RecipesCategoryS.filter(), BlockFilter(), RegisterFilter())
async def list_recipes(callback: CallbackQuery, callback_data: RecipesCategoryS, state: FSMContext):
    catalogs = Recipes.select().where(Recipes.category == callback_data.id)
    if catalogs.count() == 0:
        text = '❌ В данной категории рецептов не найдено.'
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

    keyboard = inline.recipe(1, len(catalogs_order))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.set_data({'catalogs': catalogs_order, 'index': 0})


@router.callback_query(F.data == 'recipes_back', BlockFilter(), RegisterFilter())
async def call_recipes_back(callback: CallbackQuery, state: FSMContext):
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

    keyboard = inline.recipe(new_index+1, len(catalogs))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(F.data == 'recipes_next', BlockFilter(), RegisterFilter())
async def call_recipes_next(callback: CallbackQuery, state: FSMContext):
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

    keyboard = inline.recipe(new_index+1, len(catalogs))

    await callback.message.delete()

    if order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})
