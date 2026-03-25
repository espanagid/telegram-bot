from peewee import Model, SqliteDatabase


database = SqliteDatabase('base.db')


class BaseModel(Model):
    class Meta:
        database = database
