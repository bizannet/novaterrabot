import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message

from config import BOT_TOKEN
import stats
from start import router as start_router
from survey_handler import router as survey_router

# Настройка логов
logging.basicConfig(level=logging.INFO)


async def main():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Подключаем роутеры
    dp.include_router(start_router)
    dp.include_router(survey_router)

    # Команда для просмотра статистики
    @dp.message(F.text == "/stats")
    async def show_stats(message: Message):
        await message.answer(stats.get_stats_text(), parse_mode="HTML")

    # Удаляем вебхук и запускаем пуллинг
    await bot.delete_webhook(drop_pending_updates=True)
    print("✅ Бот успешно запущен!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("❌ Бот остановлен.")