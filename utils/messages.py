from aiogram.types import Message, CallbackQuery


async def answer_to_edit_message(message: Message | CallbackQuery, text: str, reply_markup=None):
    if isinstance(message, Message):
        msg = await message.answer(text=text, reply_markup=reply_markup)
    else:
        msg = await message.message.edit_text(text=text, reply_markup=reply_markup)

    return msg
