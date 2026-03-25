from peewee import AutoField, BigIntegerField, BooleanField

from database import BaseModel


class Code(BaseModel):
    id = AutoField()
    code = BigIntegerField()

    is_activate = BooleanField(default=False)

    class Meta:
        table_name = 'codes'
