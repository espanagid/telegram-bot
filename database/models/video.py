from peewee import AutoField, CharField, TextField, ForeignKeyField, BooleanField

from database import BaseModel, VideoCategory


class Video(BaseModel):
    id = AutoField()
    category = ForeignKeyField(VideoCategory, backref='video_category', on_delete='CASCADE')
    name = CharField(null=True)
    description = TextField(null=True)
    file = CharField()
    is_photo = BooleanField()

    class Meta:
        table_name = 'video'
