from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from .claude_client import ClaudeClient
from .history import HistoryManager

router = Router()


def setup(claude: ClaudeClient, history: HistoryManager) -> Router:
    @router.message(CommandStart())
    async def cmd_start(message: Message) -> None:
        await message.answer(
            "Привет! Я Claude-бот. Пиши мне что угодно.\n"
            "/clear — очистить историю диалога"
        )

    @router.message(Command("clear"))
    async def cmd_clear(message: Message) -> None:
        await history.clear(message.from_user.id)
        await message.answer("История очищена.")

    @router.message(F.text)
    async def handle_message(message: Message) -> None:
        user_id = message.from_user.id
        user_text = message.text

        await history.append(user_id, "user", user_text)
        messages = await history.get(user_id)

        thinking = await message.answer("...")
        try:
            reply = await claude.chat(messages)
        except Exception as e:
            await thinking.edit_text(f"Ошибка: {e}")
            await history.clear(user_id)
            return

        await history.append(user_id, "assistant", reply)
        await thinking.edit_text(reply)

    return router
