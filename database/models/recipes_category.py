from peewee import AutoField, CharField

from database import BaseModel


class RecipesCategory(BaseModel):
    id = AutoField()
    name = CharField()

    class Meta:
        table_name = 'recipes_category'
