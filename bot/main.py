import asyncio
import logging
import os

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from .claude_client import ClaudeClient
from .handlers import setup
from .history import HistoryManager

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)


async def main() -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    api_key = os.environ["ANTHROPIC_API_KEY"]
    redis_url = os.environ.get("REDIS_URL", "redis://localhost:6379")
    model = os.environ.get("CLAUDE_MODEL", "claude-haiku-4-5-20251001")
    system_prompt = os.environ.get("SYSTEM_PROMPT", "You are a helpful assistant. Respond concisely.")
    max_history = int(os.environ.get("MAX_HISTORY", "20"))

    history = HistoryManager(redis_url, max_history)
    claude = ClaudeClient(api_key, model, system_prompt)

    bot = Bot(token=token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(setup(claude, history))

    log.info("Bot started")
    try:
        await dp.start_polling(bot)
    finally:
        await history.close()
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
