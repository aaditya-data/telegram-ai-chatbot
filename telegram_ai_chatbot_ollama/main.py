"""Run the Telegram chatbot using a local Ollama model."""
import logging
import os
import sys

from dotenv import load_dotenv

load_dotenv()

from telegram.ext import Application, CommandHandler, MessageHandler, filters

from bot.database import initialize_database
from bot.handlers import (
    start_command, help_command, reset_command, status_command, handle_text
)

def main():
    telegram_token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not telegram_token or telegram_token.startswith("replace_"):
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN in your .env file.")

    logging.basicConfig(
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        level=logging.INFO,
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("bot.log", encoding="utf-8"),
        ],
    )

    initialize_database()
    app = Application.builder().token(telegram_token).build()
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("reset", reset_command))
    app.add_handler(CommandHandler("status", status_command))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))

    logging.info("Telegram bot is starting. AI engine: local Ollama.")
    app.run_polling(allowed_updates=["message"])

if __name__ == "__main__":
    main()
