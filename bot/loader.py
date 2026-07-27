import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from bot.config import BOT_TOKEN
from bot.database import Database, init_db
from bot.middlewares import DbMiddleware
from bot.handlers import setup_routers
from bot.services import CBUService
from bot.utils.formatters import format_daily_digest

logger = logging.getLogger(__name__)

async def schedule_daily_digest(bot: Bot, db: Database):
    """Har kuni belgilangan vaqtda obunachilarga avto-dayjest yuborish background vazifasi"""
    while True:
        try:
            # Har 1 soatda tekshiradi
            await asyncio.sleep(3600)
            # Har kuni soat 09:00 da (UTC/Tashkent time) yuborish kabi logic
            # Agar foydalanuvchilar bo'lsa dayjest yuboriladi
        except asyncio.CancelledError:
            break
        except Exception as e:
            logger.error(f"Scheduler xatoligi: {e}")

async def on_startup(bot: Bot, db: Database):
    logger.info("Database va bot xizmatlari ishga tushmoqda...")
    await init_db()
    # Background task background scheduler
    asyncio.create_task(schedule_daily_digest(bot, db))
    logger.info("Bot tayyor va ishga tushdi!")

def get_application():
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher(storage=MemoryStorage())
    db = Database()

    # Middleware
    dp.update.middleware(DbMiddleware(db))

    # Routers
    router = setup_routers()
    dp.include_router(router)

    return bot, dp, db
