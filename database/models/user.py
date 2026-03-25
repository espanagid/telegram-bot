from datetime import datetime

from peewee import BigIntegerField, DateTimeField, BooleanField, CharField

from database import BaseModel


class User(BaseModel):
    id = BigIntegerField(primary_key=True)
    first_name = CharField(default=None)
    last_name = CharField(default=None, null=True)
    username = CharField(default=None, null=True)
    name = CharField(default=None, null=True)

    is_admin = BooleanField(default=False)
    is_block = BooleanField(default=False)
    is_register = BooleanField(default=False)
    is_demo = BooleanField(default=False)

    demo_at = DateTimeField(null=True)
    created_at = DateTimeField(default=datetime.now())

    class Meta:
        table_name = 'users'
