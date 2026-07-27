import asyncio
import logging
import sys
from bot.loader import get_application, on_startup

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

async def main():
    bot, dp, db = get_application()
    
    # Startup tasks
    await on_startup(bot, db)
    
    # Drop pending updates & start polling
    await bot.delete_webhook(drop_pending_updates=True)
    logger = logging.getLogger(__name__)
    logger.info("Bot Polling rejimida ish boshladi...")
    
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot to'xtatildi.")
