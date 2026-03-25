from aiogram.fsm.state import StatesGroup, State


class APanelState(StatesGroup):
    wait_user = State()
    wait_msg = State()
    wait_btn_name = State()
    wait_btn_url = State()
    name_category = State()
    order_video = State()
    order_url = State()
    order_name = State()
    order_desc = State()

    order_name_c = State()
    order_desc_c = State()

    video_name_c = State()
    video_desc_c = State()

    recipe_name_c = State()
    recipe_desc_c = State()

    name_category_video = State()
    video_video = State()
    video_name = State()
    video_desc = State()

    name_category_recipes = State()
    recipe_video = State()
    recipe_name = State()
    recipe_desc = State()

    rename_category_order = State()
    rename_category_video = State()
    rename_category_recipe = State()
