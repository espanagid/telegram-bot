from aiogram.types import InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram_widgets.pagination import KeyboardPaginator

from database import User
from .factory import ReturnData, UserData, APCatalogCategory, EditCatalog, APVideoCategory, EditVideo, \
    APRecipesCategory, EditRecipes, NameDescOrder, NameDescVideo, NameDescRecipe, DeleteCatalogOrder, DeleteVideoVideo, \
    DeleteRecipeRecipe, DeleteCatalogCategory, DeleteVideoCategory, DeleteRecipeCategory, PositionData

pagination_buttons = [None, '◀️', '▶️', None]


def apanel_menu():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='👤 Пользователи', callback_data='GetUsers')
    keyboard.button(text='✉️ Рассылка', callback_data='GetMessages')
    keyboard.button(text='🔗 База', callback_data='GetBase')
    keyboard.button(text='⚡️ Статистика', callback_data='GetStats')
    keyboard.button(text='🌟 Товары', callback_data='APanelCatalog')
    keyboard.button(text='📹 Видео', callback_data='APanelVideo')
    keyboard.button(text='🌿 Рецепты', callback_data='APanelRecipes')
    keyboard.button(text='🗝 Скачать коды', callback_data='DownloadCode')
    keyboard.button(text='🛠 Создать коды', callback_data='CreateCode')

    return keyboard.adjust(2).as_markup()


def catalog_category(categories, router):
    buttons = []

    for category in categories:
        btn = InlineKeyboardButton(text=category.name, callback_data=APCatalogCategory(id=category.id).pack())
        buttons.append(btn)

    additional_buttons = [
        InlineKeyboardButton(text='➕ Добавить категорию', callback_data='CreateCategory'),
        InlineKeyboardButton(text='🔙 Назад', callback_data='MainMenuAPanel')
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

def catalog(category_id: int, order_id = None, page = None, pages = None):
    keyboard = InlineKeyboardBuilder()

    if order_id:
        if pages != 1:
            keyboard.button(text='◀️', callback_data=EditCatalog(id=order_id, action='back'))
            keyboard.button(text=f'{page} | {pages}', callback_data=EditCatalog(id=order_id, action='page'))
            keyboard.button(text='▶️', callback_data=EditCatalog(id=order_id, action='next'))
        keyboard.button(text='Имя товара', callback_data=EditCatalog(id=order_id, action='name_order'))
        keyboard.button(text='Описание товара', callback_data=EditCatalog(id=order_id, action='desc_order'))
        keyboard.button(text='➖ Удалить товар', callback_data=EditCatalog(id=order_id, action='delete_order'))
    keyboard.button(text='➕ Добавить товар', callback_data=EditCatalog(id=category_id, action='add_order'))
    keyboard.button(text='✍️ Переименовать категорию', callback_data=EditCatalog(id=category_id, action='rename_category'))
    keyboard.button(text='➖ Удалить категорию', callback_data=EditCatalog(id=category_id, action='delete_category'))
    keyboard.button(text='Позиция категории', callback_data=EditCatalog(id=category_id, action='edit_position'))
    keyboard.button(text='🔙 Назад', callback_data=ReturnData(action='APanelCatalog'))

    if order_id:
        if pages != 1:
            return keyboard.adjust(3, 2, 2, 2, 1).as_markup()
        return keyboard.adjust(2, 2, 2, 1).as_markup()
    return keyboard.adjust(2, 1).as_markup()


def back_catalog(category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🔙 Назад', callback_data=APCatalogCategory(id=category_id))

    return keyboard.adjust(1).as_markup()


def name_desc_catalog(category_id, order_id, action):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='➖ Пропустить', callback_data=NameDescOrder(id=order_id, action=action))
    keyboard.button(text='🔙 Меню', callback_data=APCatalogCategory(id=category_id))

    return keyboard.adjust(1).as_markup()


def name_desc_video(category_id, video_id, action):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='➖ Пропустить', callback_data=NameDescVideo(id=video_id, action=action))
    keyboard.button(text='🔙 Меню', callback_data=APVideoCategory(id=category_id))

    return keyboard.adjust(1).as_markup()


def success_delete_catalog_order(order_id, category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Да', callback_data=DeleteCatalogOrder(id=order_id))
    keyboard.button(text='Нет', callback_data=APCatalogCategory(id=category_id))

    return keyboard.adjust(2).as_markup()


def success_delete_video_video(video_id, category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Да', callback_data=DeleteVideoVideo(id=video_id))
    keyboard.button(text='Нет', callback_data=APVideoCategory(id=category_id))

    return keyboard.adjust(2).as_markup()


def success_delete_recipe_recipe(recipe_id, category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Да', callback_data=DeleteRecipeRecipe(id=recipe_id))
    keyboard.button(text='Нет', callback_data=APRecipesCategory(id=category_id))

    return keyboard.adjust(2).as_markup()


def success_delete_catalog_category(category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Да', callback_data=DeleteCatalogCategory(id=category_id))
    keyboard.button(text='Нет', callback_data=APCatalogCategory(id=category_id))

    return keyboard.adjust(2).as_markup()


def success_delete_video_category(category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Да', callback_data=DeleteVideoCategory(id=category_id))
    keyboard.button(text='Нет', callback_data=APVideoCategory(id=category_id))

    return keyboard.adjust(2).as_markup()


def success_delete_recipe_category(category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Да', callback_data=DeleteRecipeCategory(id=category_id))
    keyboard.button(text='Нет', callback_data=APRecipesCategory(id=category_id))

    return keyboard.adjust(2).as_markup()


def name_desc_recipe(category_id, recipe_id, action):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='➖ Пропустить', callback_data=NameDescRecipe(id=recipe_id, action=action))
    keyboard.button(text='🔙 Меню', callback_data=APRecipesCategory(id=category_id))

    return keyboard.adjust(1).as_markup()

def return_main():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🔙 Главное меню', callback_data='MainMenuAPanel')

    return keyboard.adjust(1).as_markup()


def return_search(user: User):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Разблокировать' if user.is_block else 'Заблокировать', callback_data=UserData(uid=user.id, action='block'))
    keyboard.button(text='Снять администратора' if user.is_admin else 'Назначить администратором', callback_data=UserData(uid=user.id, action='admin'))
    keyboard.button(text='🔙 Назад', callback_data='GetUsers')

    return keyboard.adjust(1).as_markup()


def message_button():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='Да', callback_data='YesBtn')
    keyboard.button(text='Нет', callback_data='NoBtn')
    keyboard.button(text='🔙 Назад', callback_data='GetMessages')

    return keyboard.adjust(2, 1).as_markup()


def return_btn(action):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🔙 Назад', callback_data=ReturnData(action=action))

    return keyboard.adjust(1).as_markup()


def return_btn_start():
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='✅ Продолжить', callback_data=ReturnData(action='main'))

    return keyboard.adjust(1).as_markup()


def messages_btn(btns):
    keyboard = InlineKeyboardBuilder()

    for btn in btns:
        keyboard.button(text=btn['name'], url=btn['url'])

    return keyboard.adjust(1).as_markup()


def video_category(categories, router):
    buttons = []

    for category in categories:
        btn = InlineKeyboardButton(text=category.name, callback_data=APVideoCategory(id=category.id).pack())
        buttons.append(btn)

    additional_buttons = [
        InlineKeyboardButton(text='➕ Добавить категорию', callback_data='CreateVideoCategory'),
        InlineKeyboardButton(text='🔙 Назад', callback_data='MainMenuAPanel')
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


def video(category_id: int, video_id = None, page = None, pages = None):
    keyboard = InlineKeyboardBuilder()

    if video_id:
        if pages != 1:
            keyboard.button(text='◀️', callback_data=EditVideo(id=video_id, action='back'))
            keyboard.button(text=f'{page} | {pages}', callback_data=EditVideo(id=video_id, action='page'))
            keyboard.button(text='▶️', callback_data=EditVideo(id=video_id, action='next'))
        keyboard.button(text='Имя видео', callback_data=EditVideo(id=video_id, action='name_video'))
        keyboard.button(text='Описание видео', callback_data=EditVideo(id=video_id, action='desc_video'))
        keyboard.button(text='➖ Удалить видео', callback_data=EditVideo(id=video_id, action='delete_video'))
    keyboard.button(text='➕ Добавить видео', callback_data=EditVideo(id=category_id, action='add_video'))
    keyboard.button(text='✍️ Переименовать категорию', callback_data=EditVideo(id=category_id, action='rename_category'))
    keyboard.button(text='➖ Удалить категорию', callback_data=EditVideo(id=category_id, action='delete_category'))
    keyboard.button(text='Позиция категории', callback_data=EditVideo(id=category_id, action='edit_position'))
    keyboard.button(text='🔙 Назад', callback_data=ReturnData(action='APanelVideo'))

    if video_id:
        if pages != 1:
            return keyboard.adjust(3, 2, 2, 2, 1).as_markup()
        return keyboard.adjust(2, 2, 2, 1).as_markup()
    return keyboard.adjust(2, 1).as_markup()


def back_video(category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🔙 Назад', callback_data=APVideoCategory(id=category_id))

    return keyboard.adjust(1).as_markup()




def recipes_category(categories, router):
    buttons = []

    for category in categories:
        btn = InlineKeyboardButton(text=category.name, callback_data=APRecipesCategory(id=category.id).pack())
        buttons.append(btn)

    additional_buttons = [
        InlineKeyboardButton(text='➕ Добавить категорию', callback_data='CreateRecipesCategory'),
        InlineKeyboardButton(text='🔙 Назад', callback_data='MainMenuAPanel')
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


def recipes(category_id: int, recipe_id = None, page = None, pages = None):
    keyboard = InlineKeyboardBuilder()

    if recipe_id:
        if pages != 1:
            keyboard.button(text='◀️', callback_data=EditRecipes(id=recipe_id, action='back'))
            keyboard.button(text=f'{page} | {pages}', callback_data=EditRecipes(id=recipe_id, action='page'))
            keyboard.button(text='▶️', callback_data=EditRecipes(id=recipe_id, action='next'))
        keyboard.button(text='Имя рецепта', callback_data=EditRecipes(id=recipe_id, action='name_recipe'))
        keyboard.button(text='Описание рецепта', callback_data=EditRecipes(id=recipe_id, action='desc_recipe'))
        keyboard.button(text='➖ Удалить рецепт', callback_data=EditRecipes(id=recipe_id, action='delete_recipe'))
    keyboard.button(text='➕ Добавить рецепт', callback_data=EditRecipes(id=category_id, action='add_recipe'))
    keyboard.button(text='✍️ Переименовать категорию', callback_data=EditRecipes(id=category_id, action='rename_category'))
    keyboard.button(text='➖ Удалить категорию', callback_data=EditRecipes(id=category_id, action='delete_category'))
    keyboard.button(text='Позиция категории', callback_data=EditRecipes(id=category_id, action='edit_position'))
    keyboard.button(text='🔙 Назад', callback_data=ReturnData(action='APanelRecipes'))

    if recipe_id:
        if pages != 1:
            return keyboard.adjust(3, 2, 2, 2, 1).as_markup()
        return keyboard.adjust(2, 2, 2, 1).as_markup()
    return keyboard.adjust(2, 1).as_markup()


def back_recipe(category_id):
    keyboard = InlineKeyboardBuilder()

    keyboard.button(text='🔙 Назад', callback_data=APRecipesCategory(id=category_id))

    return keyboard.adjust(1).as_markup()


def category_pos_order(data, category_id, name):
    keyboard = InlineKeyboardBuilder()

    count = 1
    for btn in data:
        keyboard.button(text=f'{count}', callback_data=PositionData(old_id=category_id, new_id=btn, type=name))
        count += 1

    if name == 'order':
        keyboard.button(text='🔙 Назад', callback_data=APCatalogCategory(id=category_id))
    elif name == 'video':
        keyboard.button(text='🔙 Назад', callback_data=APVideoCategory(id=category_id))
    else:
        keyboard.button(text='🔙 Назад', callback_data=APRecipesCategory(id=category_id))

    return keyboard.adjust(3).as_markup()
