import asyncio
import logging
from aiogram import Bot, Dispatcher
from .settings import load_settings
from .logger_setup import setup_logging
from .fsm_storage import JsonFSMStorage
from .repo import JsonRepo
from .handlers import router
async def main():
    setup_logging()
    s = load_settings()
    repo = JsonRepo(s.data_dir)
    bot = Bot(token=s.token)
    dp = Dispatcher(storage=JsonFSMStorage(s.data_dir / "fsm"))
    dp["repo"] = repo
    dp.include_router(router)
    logging.info("bot_started")
    await dp.start_polling(bot)
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен.")