from peewee import AutoField, CharField

from database import BaseModel


class VideoCategory(BaseModel):
    id = AutoField()
    name = CharField()

    class Meta:
        table_name = 'video_category'
