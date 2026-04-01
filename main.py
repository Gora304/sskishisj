from mistralai.client import Mistral
import asyncio
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.methods import DeleteWebhook
from aiogram.types import Message
from aiogram.types import ReplayKeyboardMarkup, KeyboardButton
mistral_api_key="8fdrHDxEIALzkFL7VYWXrRwfBLgPs7Gw"
TOKEN = '8361571039:AAH-l2AlrnAojU7RazOHSrRqsv0P-GxSzXI'

keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Очистить память")],
        [KeyboardButton(text="Показать историю")]

    ],
    resize_keyboard=True
)

model="mistral-large-latest"
client = Mistral(api_key=mistral_api_key)

logging.basicConfig(level=logging.INFO)
bot=Bot(TOKEN)
dp=Dispatcher()

chat_history={}

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer('Привет! Я - бот с подключённой нейросетью, отправь свой запрос!', reply_markup=keyboard)

@dp.message(Command("clear"))
async def clear_history(message: Message):
    chat_id = message.chat.id
    if chat_id in chat_history:
        del chat_history[chat_id]
    await message.answer("История диалога очищена.")


@dp.message(Command("memory"))
async def show_memory(message: Message):
    chat_id = message.chat.id
    if chat_id not in chat_history: await message.answer("История пуста.")
    history_text=""
    for msg in chat_history[chat_id]:
        history_text+=f"{msg['role']}: {msg['content']}\n"
    await message.answer(history_text)
@dp.message(F.text)
async def filter_messages(message: Message):
    chat_id=message.chat.id
    text=message.text
    if text=="Очистить память":
        chat_history.pop(chat_id, None)
        await message.answer("Память очищена.")
        return
    if text=="Показать историю":
        history=chat_history.get[chat_id, []]
        if not history:
            await message.answer("История пуста.")
            return
        history_text=""
        for msg in history:
            history_text+=f"{msg['role']}: {msg['content']}\n"
        await message.answer(history_text)
        return
    if chat_id not in chat_history:
        chat_history[chat_id]=[
            {
                "role":"system",
                "content":"Ты полезный ассисент, отвечай кратко и по делу."
            }
        ]
    chat_history[chat_id].append({
        "role":"user",
        "content":message.text
    })
    chat_response = client.chat.complete(
        model=model,
        messages=chat_history[chat_id]
    )
    response_text = chat_response.choices[0].message.content
    chat_history[chat_id].append({
        "role":"assistant",
        "content":response_text
    })
    if len(chat_history[chat_id])>10:
        chat_history[chat_id]=[chat_history[chat_id][0]] + chat_history[chat_id][-9:]
    await message.answer(response_text, parse_mode="Markdown")
async def main():
    await bot(DeleteWebhook(drop_pending_updates=True))
    await dp.start_polling(bot)
if __name__ == '__main__':
    asyncio.run(main())