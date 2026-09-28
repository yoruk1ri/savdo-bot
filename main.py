import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from config import BOT_TOKEN
from database import init_db
from handlers import admin, user, subscription

logging.basicConfig(level=logging.INFO)


async def main():
    bot = Bot(token=BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    dp.include_router(subscription.router)
    dp.include_router(admin.router)
    dp.include_router(user.router)

    dp.message.middleware(subscription.SubscriptionMiddleware())
    dp.callback_query.middleware(subscription.SubscriptionMiddleware())

    init_db()
    print("Bot ishga tushdi...")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
