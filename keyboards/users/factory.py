from aiogram.filters.callback_data import CallbackData


class CatalogCategory(CallbackData, prefix='catalog_cat'):
    id: int


class VideoCategoryS(CallbackData, prefix='video_cat'):
    id: int


class RecipesCategoryS(CallbackData, prefix='recipes_cat'):
    id: int


class Gender(CallbackData, prefix='gen_cat'):
    name: str


class Action(CallbackData, prefix='action_cat'):
    number: int


class Purpose(CallbackData, prefix='purpose_cat'):
    number: int
