from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram_widgets.pagination import KeyboardPaginator

from keyboards.users.factory import CatalogCategory, VideoCategoryS, RecipesCategoryS, Gender, Action, Purpose

pagination_buttons = [None, '◀️', '▶️', None]


def back(func: str):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🔙 Назад', callback_data=func)

    return keyboard.adjust(1).as_markup()


def register():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='👤 Регистрация', callback_data='registration')
    keyboard.button(text='🔥 Демо [1 день]', callback_data='demo')

    return keyboard.adjust(1).as_markup()


def menu():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🌟 Наши товары', callback_data='catalog')
    keyboard.button(text='📹 Видео тренировок', callback_data='video')
    keyboard.button(text='🌿 Книга ПП рецептов', callback_data='recipes')
    keyboard.button(text='👫 Новости и общение', callback_data='news')
    keyboard.button(text='🔥 Раздача товаров', callback_data='handout')
    keyboard.button(text='ℹ️ Обратная связь', callback_data='feedback')

    return keyboard.adjust(2).as_markup()


def catalog_category(categories, router):
    buttons = []

    for category in categories:
        btn = InlineKeyboardButton(text=category.name, callback_data=CatalogCategory(id=category.id).pack())
        buttons.append(btn)

    additional_buttons = [
        InlineKeyboardButton(text='🔙 Назад', callback_data='start'),
        InlineKeyboardButton(text='🛒 Смотреть на WB', url='https://www.wildberries.ru/brands/311459479-atlix')
    ]

    paginator = KeyboardPaginator(
        data=buttons,
        router=router,
        additional_buttons=[additional_buttons],
        pagination_buttons=pagination_buttons,
        per_page=6,
        per_row=(2, 2)
    )

    return paginator.as_markup()

def catalog(url: str, page: int, pages: int):
    keyboard = InlineKeyboardBuilder()

    if pages != 1:
        keyboard.button(text='◀️', callback_data='order_back')
        keyboard.button(text=f'{page} | {pages}', callback_data='page')
        keyboard.button(text='▶️', callback_data='order_next')
    keyboard.button(text='🛒 Смотреть на WB', url=url)
    keyboard.button(text='🔙 Назад', callback_data='catalog')

    if pages != 1:
        return keyboard.adjust(3, 2).as_markup()
    return keyboard.adjust(2).as_markup()


def video_category(categories, router):
    buttons = []

    for category in categories:
        btn = InlineKeyboardButton(text=category.name, callback_data=VideoCategoryS(id=category.id).pack())
        buttons.append(btn)

    additional_buttons = [
        InlineKeyboardButton(text='🔙 Назад', callback_data='start')
    ]

    paginator = KeyboardPaginator(
        data=buttons,
        router=router,
        additional_buttons=[additional_buttons],
        pagination_buttons=pagination_buttons,
        per_page=6,
        per_row=(2, 2)
    )

    return paginator.as_markup()

def video(page: int, pages: int):
    keyboard = InlineKeyboardBuilder()

    if pages != 1:
        keyboard.button(text='◀️', callback_data='video_back')
        keyboard.button(text=f'{page} | {pages}', callback_data='page')
        keyboard.button(text='▶️', callback_data='video_next')
    keyboard.button(text='🔙 Назад', callback_data='video')

    if pages != 1:
        return keyboard.adjust(3, 2).as_markup()
    return keyboard.adjust(2).as_markup()




def recipe_category(categories, router):
    buttons = []

    for category in categories:
        btn = InlineKeyboardButton(text=category.name, callback_data=RecipesCategoryS(id=category.id).pack())
        buttons.append(btn)

    additional_buttons = [
        InlineKeyboardButton(text='📱 Калькулятор калорий', callback_data='calculator'),
        InlineKeyboardButton(text='🔙 Назад', callback_data='start')
    ]

    paginator = KeyboardPaginator(
        data=buttons,
        router=router,
        additional_buttons=[additional_buttons],
        pagination_buttons=pagination_buttons,
        per_page=6,
        per_row=(2, 2)
    )

    return paginator.as_markup()

def recipe(page: int, pages: int):
    keyboard = InlineKeyboardBuilder()

    if pages != 1:
        keyboard.button(text='◀️', callback_data='recipes_back')
        keyboard.button(text=f'{page} | {pages}', callback_data='page')
        keyboard.button(text='▶️', callback_data='recipes_next')
    keyboard.button(text='🔙 Назад', callback_data='recipes')

    if pages != 1:
        return keyboard.adjust(3, 2).as_markup()
    return keyboard.adjust(2).as_markup()


def calculator_gender():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🚹 Мужской', callback_data=Gender(name='Мужской'))
    keyboard.button(text='🚺 Женский', callback_data=Gender(name='Женский'))
    keyboard.button(text='🔙 Назад', callback_data='recipes')

    return keyboard.adjust(2).as_markup()

def action_day():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Очень низкая', callback_data=Action(number=1))
    keyboard.button(text='Низкая', callback_data=Action(number=2))
    keyboard.button(text='Средняя', callback_data=Action(number=3))
    keyboard.button(text='Высокая', callback_data=Action(number=4))
    keyboard.button(text='Очень высокая', callback_data=Action(number=5))
    keyboard.button(text='🔙 Назад', callback_data='ves_select')

    return keyboard.adjust(2, 2, 1, 1).as_markup()


def purpose():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Похудеть', callback_data=Purpose(number=1))
    keyboard.button(text='Сохранить вес', callback_data=Purpose(number=2))
    keyboard.button(text='Набрать вес', callback_data=Purpose(number=3))
    keyboard.button(text='🔙 Назад', callback_data='action_select')

    return keyboard.adjust(2, 1, 1).as_markup()
