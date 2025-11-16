import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize bot and dispatcher
bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
dp = Dispatcher()


@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(
                    text="🐱 Play Gatto Game",
                    web_app=types.WebAppInfo(
                        url=settings.TELEGRAM_MINI_APP_URL or settings.FRONTEND_BASE_URL
                    )
                )
            ]
        ]
    )

    welcome_text = (
        f"👋 Welcome to Gatto Game, {message.from_user.first_name}!\n\n"
        "🐱 Raise virtual pets\n"
        "⚔️ Battle other players\n"
        "🧬 Breed stronger pets\n"
        "🎁 Earn daily rewards\n"
        "💎 Get TON tokens!\n\n"
        "Click the button below to start playing!"
    )

    await message.answer(welcome_text, reply_markup=keyboard)


@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    """Handle /help command"""
    help_text = (
        "🎮 **Gatto Game Commands**\n\n"
        "/start - Launch the game\n"
        "/help - Show this help message\n\n"
        "**How to Play:**\n"
        "1. Create your first pet\n"
        "2. Feed and play with your pets\n"
        "3. Battle other players\n"
        "4. Breed stronger pets\n"
        "5. Claim daily rewards\n\n"
        "Higher rarity pets give better rewards!\n"
        "Legendary and Mythical pets can earn TON tokens!"
    )

    await message.answer(help_text, parse_mode="Markdown")


async def start_bot():
    logger.info("Starting Gatto Game Bot...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(start_bot())
