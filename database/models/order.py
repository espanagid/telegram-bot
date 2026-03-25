from peewee import AutoField, CharField, TextField, ForeignKeyField, BooleanField

from database import BaseModel, OrderCategory


class Order(BaseModel):
    id = AutoField()
    category = ForeignKeyField(OrderCategory, backref='order_category', on_delete='CASCADE')
    name = CharField(null=True)
    description = TextField(null=True)
    file = CharField()
    is_photo = BooleanField()
    url = CharField()

    class Meta:
        table_name = 'order'
