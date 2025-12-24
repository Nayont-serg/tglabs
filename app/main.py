from aiogram import F, Dispatcher, Bot
from aiogram.types import Message
from aiogram.filters import Command
import asyncio

from app.common.settings import settings
from app.system.analytics_handler import AnalyticsHandler
from app.database.setup import check_db_connection
from app.tables import init_db
from app.test_data.get_test_data import run_import

analytics_handler = AnalyticsHandler()

bot = Bot(token=settings.TG_API_TGLABS)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.answer("Бот для аналитики видео")


@dp.message(Command("test"))
async def cmd_test(message: Message):
    try:
        count = await analytics_handler.process_query("Сколько всего видео в системе?")
        await message.answer(f"✅ Тест пройден! Видео в системе: {count}")
    except Exception as e:
        await message.answer(f"❌ Ошибка теста: {e}")


@dp.message(F.text & ~F.command)
async def handle_text(message: Message):
    user_text = message.text.strip()
    print(f"📨 Получен запрос: {user_text}")
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    try:
        result = await analytics_handler.process_query(user_text)
        await message.answer(result)
    except Exception as e:
        await message.answer("0")


async def main():
    try:
        await check_db_connection(str(settings.ASYNC_POSTGRES_DSN))
        await init_db(str(settings.ASYNC_POSTGRES_DSN))
        await run_import()
        await dp.start_polling(bot)
    except Exception as e:
        print(f"❌ Критическая ошибка при запуске: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
