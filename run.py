import os
import asyncio
import logging
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from app.database.models import init_models
from app.handlers.common import common
from app.handlers.income import income
from app.handlers.edit import edit
from app.handlers.stats import stats
from aiogram.fsm.storage.redis import RedisStorage
import redis.asyncio as aioredis


logging.basicConfig(level=logging.INFO)
load_dotenv()


async def main():
    bot = Bot(token=os.getenv('TOKEN'))
    dp = Dispatcher()
    dp.startup.register(startup)
    dp.shutdown.register(shutdown)
    dp.include_router(common)
    dp.include_router(income)
    dp.include_router(edit)
    dp.include_router(stats)
    await dp.start_polling(bot)


async def startup(dispatcher: Dispatcher):
    await init_models()
    print(f"Starting up")


async def shutdown(dispatcher: Dispatcher):
    print(f"Shutdown")


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print('Бот выключен')