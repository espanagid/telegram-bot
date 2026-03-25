from peewee import AutoField, CharField

from database import BaseModel


class OrderCategory(BaseModel):
    id = AutoField()
    name = CharField()

    class Meta:
        table_name = 'order_category'
