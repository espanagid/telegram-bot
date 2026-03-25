from aiogram.filters.callback_data import CallbackData


class UserData(CallbackData, prefix='UserData'):
    uid: int
    action: str


class ReturnData(CallbackData, prefix='ReturnData'):
    action: str


class APCatalogCategory(CallbackData, prefix='ap_catalog_cat'):
    id: int


class NameDescOrder(CallbackData, prefix='name_desc_order'):
    id: int
    action: str


class NameDescVideo(CallbackData, prefix='name_desc_video'):
    id: int
    action: str


class NameDescRecipe(CallbackData, prefix='name_desc_recipe'):
    id: int
    action: str


class DeleteCatalogOrder(CallbackData, prefix='delete_catalog_order'):
    id: int


class DeleteCatalogCategory(CallbackData, prefix='delete_catalog_cat'):
    id: int


class DeleteVideoVideo(CallbackData, prefix='delete_video_video'):
    id: int


class DeleteVideoCategory(CallbackData, prefix='delete_video_cat'):
    id: int


class DeleteRecipeRecipe(CallbackData, prefix='delete_recipe_recipe'):
    id: int


class DeleteRecipeCategory(CallbackData, prefix='delete_recipe_cat'):
    id: int


class EditCatalog(CallbackData, prefix='edit_catalog'):
    id: int
    action: str


class APVideoCategory(CallbackData, prefix='ap_video_cat'):
    id: int


class EditVideo(CallbackData, prefix='edit_video'):
    id: int
    action: str


class APRecipesCategory(CallbackData, prefix='ap_recipe_cat'):
    id: int


class EditRecipes(CallbackData, prefix='edit_recipe'):
    id: int
    action: str


class PositionData(CallbackData, prefix='position_data'):
    old_id: int
    new_id: int
    type: str
