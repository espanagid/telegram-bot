from peewee import AutoField, CharField, TextField, ForeignKeyField, BooleanField

from database import BaseModel, RecipesCategory


class Recipes(BaseModel):
    id = AutoField()
    category = ForeignKeyField(RecipesCategory, backref='recipes_category', on_delete='CASCADE')
    name = CharField(null=True)
    description = TextField(null=True)
    file = CharField()
    is_photo = BooleanField()

    class Meta:
        table_name = 'recipes'
