from aiogram import Router, F, Bot
from aiogram.types import Message
from aiogram.filters import CommandStart
from openai import AsyncOpenAI

from app.common.settings import settings
from app.system import analytics_handler

bot = Bot(token=settings.TG_API_TGLABS)
ai = AsyncOpenAI(api_key=settings.LLM_API_KEY)

system_router = Router()


@system_router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(f"Привет, {message.from_user.full_name}!")


@system_router.message(F.text & ~F.command)
async def handle_text(message: Message):
    user_text = message.text.strip()
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    try:
        result = await analytics_handler.process_query(user_text)
        await message.answer(result)
    except Exception:
        await message.answer("0")
