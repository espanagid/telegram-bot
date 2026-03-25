import random
from asyncio import sleep
from datetime import datetime

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message, CallbackQuery, FSInputFile

from database import User, OrderCategory, Order, VideoCategory, Video, RecipesCategory, Recipes, Code
from filters import AdminFilter, BlockFilter


from core.config import config
from keyboards.admins import inline

from keyboards.admins.factory import UserData, ReturnData, APCatalogCategory, EditCatalog, APVideoCategory, EditVideo, \
    APRecipesCategory, EditRecipes, NameDescOrder, NameDescVideo, NameDescRecipe, DeleteCatalogOrder, DeleteVideoVideo, \
    DeleteRecipeRecipe, DeleteCatalogCategory, DeleteVideoCategory, DeleteRecipeCategory, PositionData
from utils.messages import answer_to_edit_message
from utils.states.admin import APanelState

router = Router()


@router.message(Command(commands='apanel'), AdminFilter(), BlockFilter())
@router.callback_query(F.data == 'MainMenuAPanel', AdminFilter(), BlockFilter())
async def cmd_apanel(message: Message | CallbackQuery, state: FSMContext):
    await state.clear()

    users = User.select().count()
    users_block = User.select().where(User.is_block).count()
    users_admin = User.select().where(User.is_admin).count()

    text = f'👋 Добро пожаловать, <b>{message.from_user.first_name}</b>!\n' \
           f'👉 Ваш ID: <code>{message.from_user.id}</code>\n\n' \
           f'<b>📎 Информация</b>\n' \
           f'╔ Версия: <b><i>0.0.1</i></b>\n' \
           f'╠ Дата обновления: <b><i>26.05.2024</i></b>\n' \
           f'╚ Техническая поддержка: @aleksBotCreate\n\n' \
           f'<b>📌 Статистика</b>\n' \
           f'╔ Зарегистрировано пользователей: <b><i>{users} чел.</i></b>\n' \
           f'╠ Заблокировано: <b><i>{users_block} чел.</i></b>\n' \
           f'╚ Администраторов: <b><i>{users_admin} чел.</i></b>\n\n' \
           f'Выберите дальнейшее действие 👇'
    keyboard = inline.apanel_menu()

    await answer_to_edit_message(message, text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'GetUsers', AdminFilter(), BlockFilter())
async def get_search_users(callback: CallbackQuery, state: FSMContext):
    text = '✍️ Для поиска пользователя в базе данных, пришлите его уникальный <b>ID</b> или <b>username</b>.'
    keyboard = inline.return_main()

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.set_data({'message_id': msg.message_id})
    await state.set_state(APanelState.wait_user)


@router.message(APanelState.wait_user, F.text, AdminFilter(), BlockFilter())
async def select_user(message: Message, state: FSMContext):
    message_id = (await state.get_data())['message_id']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=message_id)

    user = User.get_or_none(User.id == int(message.text)) if message.text.isdigit() \
        else User.get_or_none(User.username == message.text.replace('@', ''))

    if not user:
        text = f'❌ Пользователь <b>{message.text}</b> не найден в базе данных. Повторите ввод.'
        keyboard = inline.return_main()

        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data({'message_id': msg.message_id})
        return

    text = user_info(user)
    keyboard = inline.return_search(user)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(UserData.filter(F.action == 'block'), AdminFilter(), BlockFilter())
async def block_user(callback: CallbackQuery, callback_data: UserData):
    user = User.get_or_none(User.id == callback_data.uid)

    if user.id == callback.from_user.id:
        text = '❌ Действие запрещено для данного пользователя.'
        await callback.answer(text=text, show_alert=True)
        return

    user.is_block = not user.is_block
    user.save()

    text = '✅ Изменения применены.'
    await callback.answer(text=text, show_alert=True)

    text = user_info(user)
    keyboard = inline.return_search(user)

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(UserData.filter(F.action == 'admin'), AdminFilter(), BlockFilter())
async def admin_user(callback: CallbackQuery, callback_data: UserData):
    user = User.get_or_none(User.id == callback_data.uid)

    if user.id == callback.from_user.id:
        text = '❌ Действие запрещено для данного пользователя.'
        await callback.answer(text=text, show_alert=True)
        return

    user.is_admin = not user.is_admin
    user.save()

    text = '✅ Изменения применены.'
    await callback.answer(text=text, show_alert=True)

    text = user_info(user)
    keyboard = inline.return_search(user)

    await callback.message.edit_text(text=text, reply_markup=keyboard)

    text = '✅ Вы получили права администратора. Доступ в панель управления /apanel' if user.is_admin \
        else '❌ У вас убраны права администратора.'
    try:
        await callback.bot.send_message(chat_id=user.id, text=text)
    except:
        pass


def user_info(user: User):
    days = datetime.now() - user.created_at
    text = f'👤 Пользователь <a href="tg://user?id={user.id}">{user.first_name}</a> (<b>{user.id}</b>)\n\n' \
           f'┌ ID пользователя: <code>{user.id}</code>\n' \
           f'├ Имя пользователя: {f"@{user.username}" if user.username else "Нет"}\n' \
           f'├ Имя: <b>{user.first_name}</b>\n' \
           f'├ Фамилия: <b>{user.first_name if user.last_name else "Нет"}</b>\n' \
           f'├ Дата регистрации: <b>{user.created_at.strftime("%d.%m.%Y %H:%M")}</b>\n' \
           f'└ Дней в боте: <b>{days.days}</b>\n\n' \
           f'┌ Заблокирован: <b>{"Да" if user.is_block else "Нет"}</b>\n' \
           f'└ Администратор: <b>{"Да" if user.is_admin else "Нет"}</b>'

    return text


@router.callback_query(F.data == 'GetStats', AdminFilter(), BlockFilter())
async def get_stats(callback: CallbackQuery):
    users = User.select().count()
    users_block = User.select().where(User.is_block).count()
    users_admin = User.select().where(User.is_admin).count()

    days = datetime.now() - datetime.strptime(config.start_date, '%d.%m.%Y')
    text = f'<b>⚡️ Статистика работы бота</b>\n\n' \
           f'🕟 Бот работает <b>{days.days}</b> дн. (с <b>{config.start_date}</b>)\n\n' \
           f'Зарегистрировано пользователей: <b><i>{users} чел.</i></b>\n' \
           f'Заблокировано: <b><i>{users_block} чел.</i></b>\n' \
           f'Администраторов: <b><i>{users_admin} чел.</i></b>'
    keyboard = inline.return_main()

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'DownloadCode', AdminFilter(), BlockFilter())
async def get_code(callback: CallbackQuery):
    inactive_codes = Code.select().where(Code.is_activate == False)
    if inactive_codes.count() == 0:
        text = '❌ Кодов не найдено.'
        await callback.answer(text=text, show_alert=True)
        return

    await callback.message.delete_reply_markup()

    path = 'inactive_codes.txt'
    with open(path, 'w') as file:
        for code in inactive_codes:
            file.write(f'{code.code}\n')

    file = FSInputFile(path=path)
    await callback.message.answer_document(document=file)

    text = '✅ Коды загружена.'
    keyboard = inline.return_main()

    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'CreateCode', AdminFilter(), BlockFilter())
async def generate_and_get_code(callback: CallbackQuery):
    await callback.message.delete_reply_markup()

    codes = []
    while len(codes) < 100:
        code_value = random.randint(1, 9999999999999999)
        code, created = Code.get_or_create(code=code_value)
        if created:
            codes.append(code)

    path = 'generated_codes.txt'
    with open(path, 'w') as file:
        for code in codes:
            file.write(f'{code.code}\n')

    file = FSInputFile(path=path)
    await callback.message.answer_document(document=file)

    text = '✅ 100 кодов сгенерированы и сохранены.'
    keyboard = inline.return_main()

    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'GetBase', AdminFilter(), BlockFilter())
async def get_base(callback: CallbackQuery):
    await callback.message.delete_reply_markup()

    file = FSInputFile(path='base.db')
    await callback.message.answer_document(document=file)

    text = '✅ База данных загружена.\n\n' \
           'Для открытия, можете использовать <a href="https://sqlitestudio.pl">SQLiteStudio</a>'
    keyboard = inline.return_main()

    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'GetMessages', AdminFilter(), BlockFilter())
async def get_message(callback: CallbackQuery, state: FSMContext):
    text = '✉️ Пришлите сообщение, которое вы хотите отправить в рассылку пользователям бота.'
    keyboard = inline.return_main()

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.set_data({'message_id': msg.message_id, 'btn': []})
    await state.set_state(APanelState.wait_msg)


@router.message(APanelState.wait_msg, AdminFilter(), BlockFilter())
async def check_message(message: Message, state: FSMContext):
    message_id = (await state.get_data())['message_id']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=message_id)

    await message.copy_to(chat_id=message.from_user.id)
    text = '👆 Так выглядит ваше сообщение для рассылки. Желаете добавить кнопки?'
    keyboard = inline.message_button()
    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()
    await state.set_data({'btn_list': [], 'message_id': message.message_id})


@router.callback_query(ReturnData.filter(F.action == 'main'), AdminFilter(), BlockFilter())
async def preview(callback: CallbackQuery, state: FSMContext):
    await callback.message.delete_reply_markup()
    data = await state.get_data()

    keyboard = inline.messages_btn(data['btn_list'])
    await callback.bot.copy_message(chat_id=callback.from_user.id, from_chat_id=callback.from_user.id, message_id=data['message_id'], reply_markup=keyboard)
    text = '👆 Так выглядит ваше сообщение для рассылки. Желаете добавить кнопки?'
    keyboard = inline.message_button()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'YesBtn', AdminFilter(), BlockFilter())
@router.callback_query(ReturnData.filter(F.action == 'name'), AdminFilter(), BlockFilter())
async def get_name_btn(callback: CallbackQuery, state: FSMContext):
    text = '🖊 Отправьте текст для кнопки.'
    keyboard = inline.return_btn('main')
    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.update_data({'msg_id': msg.message_id})
    await state.set_state(APanelState.wait_btn_name)


@router.message(APanelState.wait_btn_name, F.text, AdminFilter(), BlockFilter())
async def check_name(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)
    if len(message.text) > 30:
        text = '❌ Имя кнопки не должно превышать 30 символов. Повторите ввод.'
        keyboard = inline.return_btn('main')
        msg = await message.answer(text=text, reply_markup=keyboard)
        return await state.update_data({'msg_id': msg.message_id})

    text = '🖊 Отлично, теперь отправьте ссылку для кнопки.'
    keyboard = inline.return_btn('name')
    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.update_data({'msg_id': msg.message_id, 'btn_name': message.text})
    await state.set_state(APanelState.wait_btn_url)


@router.message(APanelState.wait_btn_url, F.text, AdminFilter(), BlockFilter())
async def check_url(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    btn_list = (await state.get_data())['btn_list']
    name = (await state.get_data())['btn_name']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    text = '💾 Кнопка сохранена.'
    keyboard = inline.return_btn_start()
    await message.answer(text=text, reply_markup=keyboard)

    btn_list.append({'name': name, 'url': message.text})
    await state.update_data({'btn_list': btn_list})


@router.callback_query(F.data == 'NoBtn', AdminFilter(), BlockFilter())
async def get_message(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    await state.clear()

    count, success, error = 0, 0, 0
    users = (User.select().count()) - 1

    text = f'<b>Рассылка успешно запущена.</b>\n\n' \
           f'Отправлено сообщений: <b>{count} из {users}</b>\n' \
           f'✅ Успешно отправлено: <b>{success}</b>\n' \
           f'❌ Не удалось отправить: <b>{error}</b>'

    msg = await callback.message.edit_text(text=text)

    keyboard = inline.messages_btn(data['btn_list'])
    for user in User.select():
        if user.id == callback.from_user.id:
            continue

        count += 1
        try:
            await callback.bot.copy_message(chat_id=user.id, from_chat_id=callback.from_user.id, message_id=data['message_id'], reply_markup=keyboard)
            success += 1
        except:
            error += 1
        await sleep(0.5)

        if count % 10 == 0:
            text = f'<b>Статус рассылки.</b>\n\n' \
                   f'Отправлено сообщений: <b>{count} из {users}</b>\n' \
                   f'✅ Успешно отправлено: <b>{success}</b>\n' \
                   f'❌ Не удалось отправить: <b>{error}</b>'
            await msg.edit_text(text=text)

    text = f'<b>Рассылка завершена.</b>\n\n' \
           f'Отправлено сообщений: <b>{count} из {users}</b>\n' \
           f'✅ Успешно отправлено: <b>{success}</b>\n' \
           f'❌ Не удалось отправить: <b>{error}</b>'
    keyboard = inline.return_main()
    await msg.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'APanelCatalog', AdminFilter(), BlockFilter())
@router.callback_query(ReturnData.filter(F.action == 'APanelCatalog'), AdminFilter(), BlockFilter())
async def get_apanel_catalog(callback: CallbackQuery):
    categories = OrderCategory.select()

    text = 'Выберите категорию или создайте новую.'
    keyboard = inline.catalog_category(categories, router)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'CreateCategory', AdminFilter(), BlockFilter())
async def get_create_category(callback: CallbackQuery, state: FSMContext):
    text = 'Введите имя категории.'
    keyboard = inline.return_btn('APanelCatalog')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id})
    await state.set_state(APanelState.name_category)


@router.message(APanelState.name_category, AdminFilter(), BlockFilter(), F.text)
async def save_category(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    keyboard = inline.return_btn('APanelCatalog')

    select = OrderCategory.get_or_none(OrderCategory.name == message.text)
    if select:
        text = '❌ Категория с таким именем уже есть в базе данных.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.set_data({'msg_id': msg.message_id})
        return

    OrderCategory.create(name=message.text)

    text = '✅ Категория добавлена.'

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(APCatalogCategory.filter(), AdminFilter(), BlockFilter())
async def get_order(callback: CallbackQuery, callback_data: APCatalogCategory, state: FSMContext):
    catalogs = Order.select().where(Order.category == callback_data.id)
    if catalogs.count() == 0:
        text = 'Товаров не найдено.'
        keyboard = inline.catalog(callback_data.id)
        await callback.message.edit_text(text=text, reply_markup=keyboard)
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

    one_order = catalogs_order[0]
    text = '<b>Информация о товаре</b>'
    file = one_order['file']
    if one_order['name']:
        text += f'\n\n<b>Имя:</b> {one_order["name"]}'
    if one_order['description']:
        text += f'\n<b>Описание:</b> {one_order["description"]}'

    keyboard = inline.catalog(callback_data.id, one_order['id'], 1, catalogs.count())

    await callback.message.delete()

    if one_order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.set_data({'catalogs': catalogs_order, 'index': 0})


@router.callback_query(EditCatalog.filter(F.action == 'back'), AdminFilter(), BlockFilter())
async def get_order_back(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    order = Order.get(Order.id == callback_data.id)
    data = await state.get_data()
    catalogs = data['catalogs']
    index = data['index']
    if index == 0:
        new_index = len(catalogs) - 1
    else:
        new_index = index - 1

    one_order = catalogs[new_index]
    text = '<b>Информация о товаре</b>'
    file = one_order['file']
    if one_order['name']:
        text += f'\n\n<b>Имя:</b> {one_order["name"]}'
    if one_order['description']:
        text += f'\n<b>Описание:</b> {one_order["description"]}'

    keyboard = inline.catalog(order.category.id, one_order['id'], new_index+1, len(catalogs))

    await callback.message.delete()

    if one_order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(EditCatalog.filter(F.action == 'next'), AdminFilter(), BlockFilter())
async def get_order_next(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    order = Order.get(Order.id == callback_data.id)
    data = await state.get_data()
    catalogs = data['catalogs']
    index = data['index']
    if index + 1 == len(catalogs):
        new_index = 0
    else:
        new_index = index + 1

    one_order = catalogs[new_index]
    text = '<b>Информация о товаре</b>'
    file = one_order['file']
    if one_order['name']:
        text += f'\n\n<b>Имя:</b> {one_order["name"]}'
    if one_order['description']:
        text += f'\n<b>Описание:</b> {one_order["description"]}'

    keyboard = inline.catalog(order.category.id, one_order['id'], new_index+1, len(catalogs))

    await callback.message.delete()

    if one_order['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(EditCatalog.filter(F.action == 'page'), AdminFilter(), BlockFilter())
async def get_order_page(callback: CallbackQuery):
    await callback.answer()


@router.callback_query(EditCatalog.filter(F.action == 'delete_order'), AdminFilter(), BlockFilter())
async def get_order_delete(callback: CallbackQuery, callback_data: EditCatalog):
    order = Order.get(Order.id == callback_data.id)

    text = 'Вы действительно хотите удалить товар?'
    keyboard = inline.success_delete_catalog_order(order.id, order.category.id)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(DeleteCatalogOrder.filter(), AdminFilter(), BlockFilter())
async def delete(callback: CallbackQuery, callback_data: DeleteCatalogOrder):
    order = Order.get(Order.id == callback_data.id)
    category = order.category.id
    order.delete_instance()

    text = '✅ Товар удален.'
    keyboard = inline.back_catalog(category)

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(DeleteVideoVideo.filter(), AdminFilter(), BlockFilter())
async def delete(callback: CallbackQuery, callback_data: DeleteVideoVideo):
    video = Video.get(Video.id == callback_data.id)
    category = video.category.id
    video.delete_instance()

    text = '✅ Видео удалено.'
    keyboard = inline.back_video(category)

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(DeleteRecipeRecipe.filter(), AdminFilter(), BlockFilter())
async def delete(callback: CallbackQuery, callback_data: DeleteRecipeRecipe):
    recipe = Recipes.get(Recipes.id == callback_data.id)
    category = recipe.category.id
    recipe.delete_instance()

    text = '✅ Рецепт удален.'
    keyboard = inline.back_recipe(category)

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(EditCatalog.filter(F.action == 'delete_category'), AdminFilter(), BlockFilter())
async def get_order_delete(callback: CallbackQuery, callback_data: EditCatalog):
    category = OrderCategory.get_or_none(OrderCategory.id == callback_data.id)

    text = 'Вы действительно хотите удалить категорию?'
    keyboard = inline.success_delete_catalog_category(category.id)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(DeleteCatalogCategory.filter(), AdminFilter(), BlockFilter())
async def delete(callback: CallbackQuery, callback_data: DeleteCatalogCategory):
    category = OrderCategory.get_or_none(OrderCategory.id == callback_data.id)
    Order.delete().where(Order.category == category.id).execute()
    category.delete_instance()

    text = '✅ Категория и товары в ней удалены.'
    keyboard = inline.return_btn('APanelCatalog')

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(DeleteVideoCategory.filter(), AdminFilter(), BlockFilter())
async def delete(callback: CallbackQuery, callback_data: DeleteVideoCategory):
    category = VideoCategory.get_or_none(VideoCategory.id == callback_data.id)
    Video.delete().where(Video.category == category.id).execute()
    category.delete_instance()

    text = '✅ Категория и видео в ней удалены.'
    keyboard = inline.return_btn('APanelVideo')

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(DeleteRecipeCategory.filter(), AdminFilter(), BlockFilter())
async def delete(callback: CallbackQuery, callback_data: DeleteRecipeCategory):
    category = RecipesCategory.get_or_none(RecipesCategory.id == callback_data.id)
    Recipes.delete().where(Recipes.category == category.id).execute()
    category.delete_instance()

    text = '✅ Категория и рецепты в ней удалены.'
    keyboard = inline.return_btn('APanelRecipes')

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(EditCatalog.filter(F.action == 'rename_category'), AdminFilter(), BlockFilter())
async def get_order_delete(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    text = 'Введите новое имя категории.'
    keyboard = inline.back_catalog(callback_data.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.rename_category_order)
    await state.set_data({'category': callback_data.id, 'msg_id': msg.message_id})


@router.message(APanelState.rename_category_order, AdminFilter(), BlockFilter())
async def save_category_name(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    keyboard = inline.back_catalog(category)

    select = OrderCategory.get_or_none(OrderCategory.name == message.text)
    if select:
        text = '❌ Категория с таким именем уже есть в базе данных.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.set_data({'msg_id': msg.message_id})
        return

    category = OrderCategory.get(OrderCategory.id == category)
    category.name = message.text
    category.save()

    text = '✅ Имя категории изменено.'

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditCatalog.filter(F.action == 'name_order'), AdminFilter(), BlockFilter())
async def get_order_name(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    text = 'Введите имя для товара.'
    order = Order.get(Order.id == callback_data.id)
    keyboard = inline.back_catalog(order.category.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'order': callback_data.id})
    await state.set_state(APanelState.order_name)


@router.message(APanelState.order_name, AdminFilter(), BlockFilter(), F.text)
async def get_order_name_save(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    order_id = (await state.get_data())['order']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    order = Order.get(Order.id == order_id)

    if len(message.text) > 150:
        text = '❌ Имя товара не должно превышать 150 символов.'
        keyboard = inline.back_catalog(order.category.id)
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    order.name = message.text
    order.save()

    text = '✅ Имя товара сохранено.'
    keyboard = inline.back_catalog(order.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditCatalog.filter(F.action == 'desc_order'), AdminFilter(), BlockFilter())
async def get_order_desc(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    text = 'Введите описание для товара.'
    order = Order.get(Order.id == callback_data.id)
    keyboard = inline.back_catalog(order.category.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'order': callback_data.id})
    await state.set_state(APanelState.order_desc)


@router.message(APanelState.order_desc, AdminFilter(), BlockFilter(), F.text)
async def get_order_desc_save(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    order_id = (await state.get_data())['order']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    order = Order.get(Order.id == order_id)

    if len(message.text) > 600:
        text = '❌ Описание товара не должно превышать 600 символов.'
        keyboard = inline.back_catalog(order.category.id)
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    order.description = message.text
    order.save()

    text = '✅ Описание товара сохранено.'
    keyboard = inline.back_catalog(order.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditCatalog.filter(F.action == 'add_order'), AdminFilter(), BlockFilter())
async def get_order_create(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    text = 'Пришлите обложку товара.'
    keyboard = inline.back_catalog(callback_data.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'category': callback_data.id})
    await state.set_state(APanelState.order_video)


@router.message(APanelState.order_video, AdminFilter(), BlockFilter(), F.photo)
async def get_video(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    text = 'Фото сохранено. Пришлите ссылку на товар.'
    keyboard = inline.back_catalog(category)

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.update_data({'msg_id': msg.message_id, 'file': message.photo[-1].file_id, 'is_photo': True})
    await state.set_state(APanelState.order_url)


@router.message(APanelState.order_video, AdminFilter(), BlockFilter(), F.video)
async def get_video(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    text = 'Видео сохранено. Пришлите ссылку на товар.'
    keyboard = inline.back_catalog(category)

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.update_data({'msg_id': msg.message_id, 'file': message.video.file_id, 'is_photo': False})
    await state.set_state(APanelState.order_url)


@router.message(APanelState.order_url, AdminFilter(), BlockFilter(), F.text)
async def save_order(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=data['msg_id'])

    order = Order.create(file=data['file'], is_photo=data['is_photo'], category=data['category'], url=message.text)

    text = ('✅ Товар добавлен в каталог.\n\n'
            'Введите имя товара.')
    keyboard = inline.name_desc_catalog(data['category'], order.id, 'name')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.order_name_c)
    await state.set_data({'msg_id': msg.message_id, 'category': data['category'], 'order': order.id})


@router.message(APanelState.order_name_c, AdminFilter(), BlockFilter(), F.text)
async def order_name_c(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=data['msg_id'])

    order = Order.get(Order.id == data['order'])

    if len(message.text) > 150:
        text = '❌ Имя товара не должно превышать 150 символов.'
        keyboard = inline.name_desc_catalog(data['category'], order.id, 'name')
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    order.name = message.text
    order.save()

    text = '✅ Имя товара сохранено. Введите описание.'
    keyboard = inline.name_desc_catalog(data['category'], order.id, 'desc')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.order_desc_c)
    await state.update_data({'msg_id': msg.message_id})


@router.message(APanelState.order_desc_c, AdminFilter(), BlockFilter(), F.text)
async def order_desc_c(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=data['msg_id'])

    order = Order.get(Order.id == data['order'])

    if len(message.text) > 600:
        text = '❌ Описание товара не должно превышать 600 символов.'
        keyboard = inline.name_desc_catalog(data['category'], order.id, 'desc')
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    order.description = message.text
    order.save()

    text = '✅ Описание товара сохранено.'
    keyboard = inline.back_catalog(order.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(NameDescOrder.filter(F.action == 'name'), AdminFilter(), BlockFilter())
async def skip_name(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    text = 'Имя не задано. Введите описание.'
    keyboard = inline.name_desc_catalog(data['category'], data['order'], 'desc')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.update_data({'msg_id': msg.message_id})
    await state.set_state(APanelState.order_desc_c)


@router.callback_query(NameDescOrder.filter(F.action == 'desc'), AdminFilter(), BlockFilter())
async def skip_desc(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    text = 'Описание не задано. Настройка завершена.'
    keyboard = inline.back_catalog(data['category'])

    await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(F.data == 'APanelVideo', AdminFilter(), BlockFilter())
@router.callback_query(ReturnData.filter(F.action == 'APanelVideo'), AdminFilter(), BlockFilter())
async def get_video_panel_catalog(callback: CallbackQuery):
    categories = VideoCategory.select()

    text = 'Выберите категорию видео или создайте новую.'
    keyboard = inline.video_category(categories, router)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'CreateVideoCategory', AdminFilter(), BlockFilter())
async def get_create_video_category(callback: CallbackQuery, state: FSMContext):
    text = 'Введите имя категории видео.'
    keyboard = inline.return_btn('APanelVideo')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id})
    await state.set_state(APanelState.name_category_video)


@router.message(APanelState.name_category_video, AdminFilter(), BlockFilter(), F.text)
async def save_video_category(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    keyboard = inline.return_btn('APanelVideo')

    select = VideoCategory.get_or_none(VideoCategory.name == message.text)
    if select:
        text = '❌ Категория видео с таким именем уже существует.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.set_data({'msg_id': msg.message_id})
        return

    VideoCategory.create(name=message.text)

    text = '✅ Категория видео добавлена.'

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(APVideoCategory.filter(), AdminFilter(), BlockFilter())
async def get_video_list(callback: CallbackQuery, callback_data: APVideoCategory, state: FSMContext):
    videos = Video.select().where(Video.category == callback_data.id)
    if videos.count() == 0:
        text = 'Видео не найдено.'
        keyboard = inline.video(callback_data.id)
        await callback.message.edit_text(text=text, reply_markup=keyboard)
        return

    video_list = []
    for video in videos:
        data = {
            'id': video.id,
            'name': video.name,
            'description': video.description,
            'file': video.file,
            'is_photo': video.is_photo
        }
        video_list.append(data)

    first_video = video_list[0]
    text = '<b>Информация о видео</b>'
    file = first_video['file']
    if first_video['name']:
        text += f'\n\n<b>Имя:</b> {first_video["name"]}'
    if first_video['description']:
        text += f'\n<b>Описание:</b> {first_video["description"]}'

    keyboard = inline.video(callback_data.id, first_video['id'], 1, videos.count())

    await callback.message.delete()

    if first_video['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.set_data({'videos': video_list, 'index': 0})


@router.callback_query(EditVideo.filter(F.action == 'back'), AdminFilter(), BlockFilter())
async def get_video_back(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    video = Video.get(Video.id == callback_data.id)
    data = await state.get_data()
    videos = data['videos']
    index = data['index']
    if index == 0:
        new_index = len(videos) - 1
    else:
        new_index = index - 1

    current_video = videos[new_index]
    text = '<b>Информация о видео</b>'
    file = current_video['file']
    if current_video['name']:
        text += f'\n\n<b>Имя:</b> {current_video["name"]}'
    if current_video['description']:
        text += f'\n<b>Описание:</b> {current_video["description"]}'

    keyboard = inline.video(video.category.id, current_video['id'], new_index + 1, len(videos))

    await callback.message.delete()

    if current_video['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(EditVideo.filter(F.action == 'next'), AdminFilter(), BlockFilter())
async def get_video_next(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    video = Video.get(Video.id == callback_data.id)
    data = await state.get_data()
    videos = data['videos']
    index = data['index']
    if index + 1 == len(videos):
        new_index = 0
    else:
        new_index = index + 1

    current_video = videos[new_index]
    text = '<b>Информация о видео</b>'
    file = current_video['file']
    if current_video['name']:
        text += f'\n\n<b>Имя:</b> {current_video["name"]}'
    if current_video['description']:
        text += f'\n<b>Описание:</b> {current_video["description"]}'

    keyboard = inline.video(video.category.id, current_video['id'], new_index + 1, len(videos))

    await callback.message.delete()

    if current_video['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(EditVideo.filter(F.action == 'page'), AdminFilter(), BlockFilter())
async def get_video_page(callback: CallbackQuery):
    await callback.answer()


@router.callback_query(EditVideo.filter(F.action == 'delete_video'), AdminFilter(), BlockFilter())
async def delete_video(callback: CallbackQuery, callback_data: EditVideo):
    video = Video.get(Video.id == callback_data.id)

    text = 'Вы действительно хотите удалить видео?'
    keyboard = inline.success_delete_video_video(video.id, video.category.id)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(EditVideo.filter(F.action == 'rename_category'), AdminFilter(), BlockFilter())
async def get_video_delete(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    text = 'Введите новое имя категории.'
    keyboard = inline.back_video(callback_data.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.rename_category_video)
    await state.set_data({'category': callback_data.id, 'msg_id': msg.message_id})


@router.message(APanelState.rename_category_video, AdminFilter(), BlockFilter())
async def save_category_name(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    keyboard = inline.back_video(category)

    select = VideoCategory.get_or_none(VideoCategory.name == message.text)
    if select:
        text = '❌ Категория с таким именем уже есть в базе данных.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.set_data({'msg_id': msg.message_id})
        return

    category = VideoCategory.get(VideoCategory.id == category)
    category.name = message.text
    category.save()

    text = '✅ Имя категории изменено.'

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditVideo.filter(F.action == 'delete_category'), AdminFilter(), BlockFilter())
async def delete_video_category(callback: CallbackQuery, callback_data: EditVideo):
    category = VideoCategory.get_or_none(VideoCategory.id == callback_data.id)

    text = 'Вы действительно хотите удалить категорию?'
    keyboard = inline.success_delete_video_category(category.id)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(EditVideo.filter(F.action == 'name_video'), AdminFilter(), BlockFilter())
async def edit_video_name(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    text = 'Введите новое имя для видео.'
    video = Video.get(Video.id == callback_data.id)
    keyboard = inline.back_video(video.category.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'video': callback_data.id})
    await state.set_state(APanelState.video_name)


@router.message(APanelState.video_name, AdminFilter(), BlockFilter(), F.text)
async def save_video_name(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    video_id = (await state.get_data())['video']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    video = Video.get(Video.id == video_id)

    if len(message.text) > 150:
        text = '❌ Имя видео не должно превышать 150 символов.'
        keyboard = inline.back_video(video.category.id)
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    video.name = message.text
    video.save()

    text = '✅ Имя видео сохранено.'
    keyboard = inline.back_video(video.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditVideo.filter(F.action == 'desc_video'), AdminFilter(), BlockFilter())
async def edit_video_description(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    text = 'Введите новое описание для видео.'
    video = Video.get(Video.id == callback_data.id)
    keyboard = inline.back_video(video.category.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'video': callback_data.id})
    await state.set_state(APanelState.video_desc)


@router.message(APanelState.video_desc, AdminFilter(), BlockFilter(), F.text)
async def save_video_description(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    video_id = (await state.get_data())['video']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    video = Video.get(Video.id == video_id)

    if len(message.text) > 600:
        text = '❌ Описание видео не должно превышать 600 символов.'
        keyboard = inline.back_video(video.category.id)
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    video.description = message.text
    video.save()

    text = '✅ Описание видео сохранено.'
    keyboard = inline.back_video(video.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditVideo.filter(F.action == 'add_video'), AdminFilter(), BlockFilter())
async def get_video_create(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    text = 'Пришлите видео (фото).'
    keyboard = inline.back_catalog(callback_data.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'category': callback_data.id})
    await state.set_state(APanelState.video_video)


@router.message(APanelState.video_video, AdminFilter(), BlockFilter(), F.video)
async def get_video(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    video = Video.create(file=message.video.file_id, category=category, is_photo=False)

    text = '✅ Видео добавлено в каталог. Введите имя для видео.'
    keyboard = inline.name_desc_video(category, video.id, 'name')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.video_name_c)
    await state.set_data({'msg_id': msg.message_id, 'category': category, 'video': video.id})


@router.message(APanelState.video_video, AdminFilter(), BlockFilter(), F.photo)
async def get_video(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    video = Video.create(file=message.photo[-1].file_id, category=category, is_photo=True)

    text = '✅ Фото добавлено в каталог. Введите имя для видео.'
    keyboard = inline.name_desc_video(category, video.id, 'name')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.video_name_c)
    await state.set_data({'msg_id': msg.message_id, 'category': category, 'video': video.id})


@router.message(APanelState.video_name_c, AdminFilter(), BlockFilter(), F.text)
async def video_name_c(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=data['msg_id'])

    video = Video.get(Video.id == data['video'])

    if len(message.text) > 150:
        text = '❌ Имя не должно превышать 150 символов.'
        keyboard = inline.name_desc_video(data['category'], video.id, 'name')
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    video.name = message.text
    video.save()

    text = '✅ Имя сохранено. Введите описание.'
    keyboard = inline.name_desc_video(data['category'], video.id, 'desc')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.video_desc_c)
    await state.update_data({'msg_id': msg.message_id})


@router.message(APanelState.video_desc_c, AdminFilter(), BlockFilter(), F.text)
async def video_desc_c(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=data['msg_id'])

    video = Video.get(Video.id == data['video'])

    if len(message.text) > 600:
        text = '❌ Описание не должно превышать 600 символов.'
        keyboard = inline.name_desc_video(data['category'], video.id, 'desc')
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    video.description = message.text
    video.save()

    text = '✅ Описание товара сохранено.'
    keyboard = inline.back_video(video.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(NameDescVideo.filter(F.action == 'name'), AdminFilter(), BlockFilter())
async def skip_name(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    text = 'Имя не задано. Введите описание.'
    keyboard = inline.name_desc_video(data['category'], data['order'], 'desc')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.update_data({'msg_id': msg.message_id})
    await state.set_state(APanelState.video_desc_c)


@router.callback_query(NameDescVideo.filter(F.action == 'desc'), AdminFilter(), BlockFilter())
async def skip_desc(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    text = 'Описание не задано. Настройка завершена.'
    keyboard = inline.back_video(data['category'])

    await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(F.data == 'APanelRecipes', AdminFilter(), BlockFilter())
@router.callback_query(ReturnData.filter(F.action == 'APanelRecipes'), AdminFilter(), BlockFilter())
async def get_recipes_panel_catalog(callback: CallbackQuery):
    categories = RecipesCategory.select()

    text = 'Выберите категорию или создайте новую.'
    keyboard = inline.recipes_category(categories, router)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(F.data == 'CreateRecipesCategory', AdminFilter(), BlockFilter())
async def get_create_recipes_category(callback: CallbackQuery, state: FSMContext):
    text = 'Введите имя категории.'
    keyboard = inline.return_btn('APanelRecipes')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id})
    await state.set_state(APanelState.name_category_recipes)


@router.message(APanelState.name_category_recipes, AdminFilter(), BlockFilter(), F.text)
async def save_recipe_category(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    keyboard = inline.return_btn('APanelRecipes')

    select = RecipesCategory.get_or_none(RecipesCategory.name == message.text)
    if select:
        text = '❌ Категория с таким именем уже существует.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.set_data({'msg_id': msg.message_id})
        return

    RecipesCategory.create(name=message.text)

    text = '✅ Категория добавлена.'

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(APRecipesCategory.filter(), AdminFilter(), BlockFilter())
async def get_recipes_list(callback: CallbackQuery, callback_data: APRecipesCategory, state: FSMContext):
    recipes = Recipes.select().where(Recipes.category == callback_data.id)
    if recipes.count() == 0:
        text = 'Рецептов не найдено.'
        keyboard = inline.recipes(callback_data.id)
        await callback.message.edit_text(text=text, reply_markup=keyboard)
        return

    recipes_list = []
    for recipe in recipes:
        data = {
            'id': recipe.id,
            'name': recipe.name,
            'description': recipe.description,
            'file': recipe.file,
            'is_photo': recipe.is_photo
        }
        recipes_list.append(data)

    first_recipe = recipes_list[0]
    text = '<b>Информация о рецепте</b>'
    file = first_recipe['file']
    if first_recipe['name']:
        text += f'\n\n<b>Имя:</b> {first_recipe["name"]}'
    if first_recipe['description']:
        text += f'\n<b>Описание:</b> {first_recipe["description"]}'

    keyboard = inline.recipes(callback_data.id, first_recipe['id'], 1, recipes.count())

    await callback.message.delete()

    if first_recipe['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.set_data({'recipes': recipes_list, 'index': 0})


@router.callback_query(EditRecipes.filter(F.action == 'back'), AdminFilter(), BlockFilter())
async def get_recipes_back(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    recipe = Recipes.get(Recipes.id == callback_data.id)
    data = await state.get_data()
    recipes = data['recipes']
    index = data['index']
    if index == 0:
        new_index = len(recipes) - 1
    else:
        new_index = index - 1

    current_recipe = recipes[new_index]
    text = '<b>Информация о рецепте</b>'
    file = current_recipe['file']
    if current_recipe['name']:
        text += f'\n\n<b>Имя:</b> {current_recipe["name"]}'
    if current_recipe['description']:
        text += f'\n<b>Описание:</b> {current_recipe["description"]}'

    keyboard = inline.recipes(recipe.category.id, current_recipe['id'], new_index + 1, len(recipes))

    await callback.message.delete()

    if current_recipe['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(EditRecipes.filter(F.action == 'next'), AdminFilter(), BlockFilter())
async def get_recipes_next(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    recipe = Recipes.get(Recipes.id == callback_data.id)
    data = await state.get_data()
    recipes = data['recipes']
    index = data['index']
    if index + 1 == len(recipes):
        new_index = 0
    else:
        new_index = index + 1

    current_recipe = recipes[new_index]
    text = '<b>Информация о рецепте</b>'
    file = current_recipe['file']
    if current_recipe['name']:
        text += f'\n\n<b>Имя:</b> {current_recipe["name"]}'
    if current_recipe['description']:
        text += f'\n<b>Описание:</b> {current_recipe["description"]}'

    keyboard = inline.recipes(recipe.category.id, current_recipe['id'], new_index + 1, len(recipes))

    await callback.message.delete()

    if current_recipe['is_photo']:
        await callback.message.answer_photo(photo=file, caption=text, reply_markup=keyboard)
    else:
        await callback.message.answer_video(video=file, caption=text, reply_markup=keyboard)

    await state.update_data({'index': new_index})


@router.callback_query(EditRecipes.filter(F.action == 'page'), AdminFilter(), BlockFilter())
async def get_recipe_page(callback: CallbackQuery):
    await callback.answer()


@router.callback_query(EditRecipes.filter(F.action == 'delete_recipe'), AdminFilter(), BlockFilter())
async def delete_recipe(callback: CallbackQuery, callback_data: EditVideo):
    recipe = Recipes.get(Recipes.id == callback_data.id)

    text = 'Вы действительно хотите удалить рецепт?'
    keyboard = inline.success_delete_recipe_recipe(recipe.id, recipe.category.id)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(EditRecipes.filter(F.action == 'delete_category'), AdminFilter(), BlockFilter())
async def delete_recipe_category(callback: CallbackQuery, callback_data: EditVideo):
    category = RecipesCategory.get_or_none(RecipesCategory.id == callback_data.id)

    text = 'Вы действительно хотите удалить категорию?'
    keyboard = inline.success_delete_recipe_category(category.id)

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(EditRecipes.filter(F.action == 'rename_category'), AdminFilter(), BlockFilter())
async def get_video_delete(callback: CallbackQuery, callback_data: EditRecipes, state: FSMContext):
    text = 'Введите новое имя категории.'
    keyboard = inline.back_recipe(callback_data.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.rename_category_recipe)
    await state.set_data({'category': callback_data.id, 'msg_id': msg.message_id})


@router.message(APanelState.rename_category_recipe, AdminFilter(), BlockFilter())
async def save_category_name(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    keyboard = inline.back_recipe(category)

    select = RecipesCategory.get_or_none(RecipesCategory.name == message.text)
    if select:
        text = '❌ Категория с таким именем уже есть в базе данных.'
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.set_data({'msg_id': msg.message_id})
        return

    category = RecipesCategory.get(RecipesCategory.id == category)
    category.name = message.text
    category.save()

    text = '✅ Имя категории изменено.'

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditRecipes.filter(F.action == 'name_recipe'), AdminFilter(), BlockFilter())
async def edit_recipe_name(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    text = 'Введите новое имя для рецепта.'
    recipe = Recipes.get(Recipes.id == callback_data.id)
    keyboard = inline.back_video(recipe.category.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'recipe': callback_data.id})
    await state.set_state(APanelState.recipe_name)


@router.message(APanelState.recipe_name, AdminFilter(), BlockFilter(), F.text)
async def save_recipe_name(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    recipe_id = (await state.get_data())['recipe']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    recipe = Recipes.get(Recipes.id == recipe_id)

    if len(message.text) > 150:
        text = '❌ Имя рецепта не должно превышать 150 символов.'
        keyboard = inline.back_recipe(recipe.category.id)
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    recipe.name = message.text
    recipe.save()

    text = '✅ Имя рецепта сохранено.'
    keyboard = inline.back_recipe(recipe.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditRecipes.filter(F.action == 'desc_recipe'), AdminFilter(), BlockFilter())
async def edit_recipe_description(callback: CallbackQuery, callback_data: EditVideo, state: FSMContext):
    text = 'Введите новое описание для рецепта.'
    recipe = Recipes.get(Recipes.id == callback_data.id)
    keyboard = inline.back_video(recipe.category.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'recipe': callback_data.id})
    await state.set_state(APanelState.recipe_desc)


@router.message(APanelState.recipe_desc, AdminFilter(), BlockFilter(), F.text)
async def save_recipe_description(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    recipe_id = (await state.get_data())['recipe']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    recipe = Recipes.get(Recipes.id == recipe_id)

    if len(message.text) > 600:
        text = '❌ Описание рецепта не должно превышать 600 символов.'
        keyboard = inline.back_recipe(recipe.category.id)
        msg = await message.answer(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    recipe.description = message.text
    recipe.save()

    text = '✅ Описание рецепта сохранено.'
    keyboard = inline.back_recipe(recipe.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditRecipes.filter(F.action == 'add_recipe'), AdminFilter(), BlockFilter())
async def get_recipe_create(callback: CallbackQuery, callback_data: EditCatalog, state: FSMContext):
    text = 'Пришлите видео-обложку.'
    keyboard = inline.back_recipe(callback_data.id)

    await callback.message.delete()
    msg = await callback.message.answer(text=text, reply_markup=keyboard)
    await state.set_data({'msg_id': msg.message_id, 'category': callback_data.id})
    await state.set_state(APanelState.recipe_video)


@router.message(APanelState.recipe_video, AdminFilter(), BlockFilter(), F.video)
async def get_recipe(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    recipe = Recipes.create(file=message.video.file_id, category=category, is_photo=False)

    text = '✅ Рецепт добавлен в каталог. Введите имя.'
    keyboard = inline.name_desc_recipe(category, recipe.id, 'name')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.recipe_name_c)
    await state.set_data({'msg_id': msg.message_id, 'category': category, 'recipe': recipe.id})


@router.message(APanelState.recipe_video, AdminFilter(), BlockFilter(), F.photo)
async def get_recipe(message: Message, state: FSMContext):
    msg_id = (await state.get_data())['msg_id']
    category = (await state.get_data())['category']
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=msg_id)

    recipe = Recipes.create(file=message.photo[-1].file_id, category=category, is_photo=True)

    text = '✅ Рецепт добавлен в каталог. Введите имя.'
    keyboard = inline.name_desc_recipe(category, recipe.id, 'name')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.recipe_name_c)
    await state.set_data({'msg_id': msg.message_id, 'category': category, 'recipe': recipe.id})


@router.message(APanelState.recipe_name_c, AdminFilter(), BlockFilter(), F.text)
async def recipe_name_c(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=data['msg_id'])

    recipe = Recipes.get(Recipes.id == data['recipe'])

    if len(message.text) > 150:
        text = '❌ Имя не должно превышать 150 символов.'
        keyboard = inline.name_desc_recipe(data['category'], recipe.id, 'name')
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    recipe.name = message.text
    recipe.save()

    text = '✅ Имя сохранено. Введите описание.'
    keyboard = inline.name_desc_recipe(data['category'], recipe.id, 'desc')

    msg = await message.answer(text=text, reply_markup=keyboard)
    await state.set_state(APanelState.recipe_desc_c)
    await state.update_data({'msg_id': msg.message_id})


@router.message(APanelState.recipe_desc_c, AdminFilter(), BlockFilter(), F.text)
async def recipe_desc_c(message: Message, state: FSMContext):
    data = await state.get_data()
    await message.bot.edit_message_reply_markup(chat_id=message.from_user.id, message_id=data['msg_id'])

    recipe = Recipes.get(Recipes.id == data['recipe'])

    if len(message.text) > 600:
        text = '❌ Описание не должно превышать 600 символов.'
        keyboard = inline.name_desc_recipe(data['category'], recipe.id, 'desc')
        msg = message.add_text(text=text, reply_markup=keyboard)
        await state.update_data({'msg_id': msg.message_id})
        return

    recipe.description = message.text
    recipe.save()

    text = '✅ Описание сохранено.'
    keyboard = inline.back_recipe(recipe.category.id)

    await message.answer(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(NameDescRecipe.filter(F.action == 'name'), AdminFilter(), BlockFilter())
async def skip_name(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    text = 'Имя не задано. Введите описание.'
    keyboard = inline.name_desc_recipe(data['category'], data['order'], 'desc')

    msg = await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.update_data({'msg_id': msg.message_id})
    await state.set_state(APanelState.recipe_desc_c)


@router.callback_query(NameDescRecipe.filter(F.action == 'desc'), AdminFilter(), BlockFilter())
async def skip_desc(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()

    text = 'Описание не задано. Настройка завершена.'
    keyboard = inline.back_recipe(data['category'])

    await callback.message.edit_text(text=text, reply_markup=keyboard)
    await state.clear()


@router.callback_query(EditCatalog.filter(F.action == 'edit_position'), AdminFilter(), BlockFilter())
async def select_position(callback: CallbackQuery, callback_data: EditCatalog):
    text = 'Выберите новую позицию категории.'

    all_category = OrderCategory.select()
    data = []
    for cat in all_category:
        data.append(cat.id)

    keyboard = inline.category_pos_order(data, callback_data.id, 'order')

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(PositionData.filter(F.type == 'order'), AdminFilter(), BlockFilter())
async def save_position(callback: CallbackQuery, callback_data: PositionData):
    if callback_data.old_id == callback_data.new_id:
        text = '❌ Категория и так на данной позиции'
        await callback.answer(text=text, show_alert=True)
        return

    OrderCategory.update(id=-1).where(OrderCategory.id == callback_data.new_id).execute()
    OrderCategory.update(id=callback_data.new_id).where(OrderCategory.id == callback_data.old_id).execute()

    OrderCategory.update(id=callback_data.old_id).where(OrderCategory.id == -1).execute()

    Order.update(category=-1).where(Order.category == callback_data.new_id).execute()
    Order.update(category=callback_data.new_id).where(Order.category == callback_data.old_id).execute()
    Order.update(category=callback_data.old_id).where(Order.category == -1).execute()

    text = '✅ Позиция категории изменена.'
    keyboard = inline.back_catalog(callback_data.new_id)

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(EditVideo.filter(F.action == 'edit_position'), AdminFilter(), BlockFilter())
async def select_position(callback: CallbackQuery, callback_data:  EditVideo):
    text = 'Выберите новую позицию категории.'

    all_category = VideoCategory.select()
    data = []
    for cat in all_category:
        data.append(cat.id)

    keyboard = inline.category_pos_order(data, callback_data.id, 'video')

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(PositionData.filter(F.type == 'video'), AdminFilter(), BlockFilter())
async def save_position(callback: CallbackQuery, callback_data: PositionData):
    if callback_data.old_id == callback_data.new_id:
        text = '❌ Категория и так на данной позиции'
        await callback.answer(text=text, show_alert=True)
        return

    VideoCategory.update(id=-1).where(VideoCategory.id == callback_data.new_id).execute()
    VideoCategory.update(id=callback_data.new_id).where(VideoCategory.id == callback_data.old_id).execute()

    VideoCategory.update(id=callback_data.old_id).where(VideoCategory.id == -1).execute()

    Video.update(category=-1).where(Video.category == callback_data.new_id).execute()
    Video.update(category=callback_data.new_id).where(Video.category == callback_data.old_id).execute()
    Video.update(category=callback_data.old_id).where(Video.category == -1).execute()

    text = '✅ Позиция категории изменена.'
    keyboard = inline.back_video(callback_data.new_id)

    await callback.message.edit_text(text=text, reply_markup=keyboard)


@router.callback_query(EditRecipes.filter(F.action == 'edit_position'), AdminFilter(), BlockFilter())
async def select_position(callback: CallbackQuery, callback_data:  EditVideo):
    text = 'Выберите новую позицию категории.'

    all_category = RecipesCategory.select()
    data = []
    for cat in all_category:
        data.append(cat.id)

    keyboard = inline.category_pos_order(data, callback_data.id, 'recipe')

    await callback.message.delete()
    await callback.message.answer(text=text, reply_markup=keyboard)


@router.callback_query(PositionData.filter(F.type == 'recipe'), AdminFilter(), BlockFilter())
async def save_position(callback: CallbackQuery, callback_data: PositionData):
    if callback_data.old_id == callback_data.new_id:
        text = '❌ Категория и так на данной позиции'
        await callback.answer(text=text, show_alert=True)
        return

    RecipesCategory.update(id=-1).where(RecipesCategory.id == callback_data.new_id).execute()
    RecipesCategory.update(id=callback_data.new_id).where(RecipesCategory.id == callback_data.old_id).execute()

    RecipesCategory.update(id=callback_data.old_id).where(RecipesCategory.id == -1).execute()

    Recipes.update(category=-1).where(Recipes.category == callback_data.new_id).execute()
    Recipes.update(category=callback_data.new_id).where(Recipes.category == callback_data.old_id).execute()
    Recipes.update(category=callback_data.old_id).where(Recipes.category == -1).execute()

    text = '✅ Позиция категории изменена.'
    keyboard = inline.back_recipe(callback_data.new_id)

    await callback.message.edit_text(text=text, reply_markup=keyboard)
