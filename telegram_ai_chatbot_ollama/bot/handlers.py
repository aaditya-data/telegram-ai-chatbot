"""Telegram command and message handlers."""
import asyncio
import logging
import os

import httpx
from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import ContextTypes

from bot.ai import generate_reply, OLLAMA_BASE_URL, OLLAMA_MODEL
from bot.database import add_message, clear_user_history, get_recent_messages

logger = logging.getLogger(__name__)
BOT_NAME = os.getenv("BOT_NAME", "Nova")
try:
    HISTORY_LIMIT = int(os.getenv("CHAT_HISTORY_LIMIT", "20"))
except ValueError:
    logger.warning("Invalid CHAT_HISTORY_LIMIT; using 20")
    HISTORY_LIMIT = 20
TELEGRAM_MAX_LENGTH = 4000
_user_locks: dict[int, asyncio.Lock] = {}

def get_user_lock(user_id: int) -> asyncio.Lock:
    if user_id not in _user_locks:
        _user_locks[user_id] = asyncio.Lock()
    return _user_locks[user_id]

async def check_ollama() -> tuple[bool, str]:
    """Check whether Ollama is reachable and the configured model is installed."""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{OLLAMA_BASE_URL}/api/tags")
            response.raise_for_status()
            payload = response.json()
        models = payload.get("models", []) if isinstance(payload, dict) else []
        names = {
            model.get("name", "")
            for model in models
            if isinstance(model, dict)
        }
        if OLLAMA_MODEL not in names and not any(
            name.split(":")[0] == OLLAMA_MODEL.split(":")[0] for name in names
        ):
            return False, f"Model '{OLLAMA_MODEL}' is not installed. Run: ollama pull {OLLAMA_MODEL}"
        return True, "Ollama is ready."
    except Exception as exc:
        return False, f"Cannot reach Ollama at {OLLAMA_BASE_URL}. Start Ollama and try again. Details: {exc}"

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name or "there"
    await update.effective_message.reply_text(
        f"Hi {name}! 👋 I'm {BOT_NAME}, your local AI chat assistant.\n\n"
        "Send me a message and I'll reply using an AI model running on the bot owner's laptop.\n\n"
        "Commands:\n/start - Start chatting\n/help - How to use me\n/reset - Clear your chat history\n/status - Check the local AI connection"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "Just send a normal text message to chat with me.\n\n"
        "/reset clears your saved conversation history.\n"
        "/status checks whether the local Ollama model is available.\n\n"
        "Privacy note: messages are stored in the bot owner's local SQLite database "
        "and sent over the internet to Telegram. AI generation runs locally through Ollama."
    )

async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    clear_user_history(update.effective_user.id)
    await update.effective_message.reply_text("Your conversation history has been cleared. Let's start fresh! 🧹")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ok, details = await check_ollama()
    await update.effective_message.reply_text(("✅ " if ok else "⚠️ ") + details)

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.effective_message
    if not user or not message or not message.text:
        return

    user_id = user.id
    user_text = message.text.strip()
    if not user_text:
        await message.reply_text("Please send a text message.")
        return
    if len(user_text) > 12000:
        await message.reply_text("That message is too long. Please keep it under 12,000 characters.")
        return

    async with get_user_lock(user_id):
        try:
            await context.bot.send_chat_action(chat_id=message.chat_id, action=ChatAction.TYPING)
            add_message(user_id, "user", user_text)
            history = get_recent_messages(user_id, limit=HISTORY_LIMIT)
            answer = await generate_reply(history)
            add_message(user_id, "assistant", answer)

            for start in range(0, len(answer), TELEGRAM_MAX_LENGTH):
                await message.reply_text(answer[start:start + TELEGRAM_MAX_LENGTH])
        except httpx.ConnectError:
            logger.exception("Cannot connect to local Ollama")
            await message.reply_text(
                "I can't reach the local AI engine. Please make sure Ollama is running "
                "on the bot owner's laptop, then try again."
            )
        except httpx.TimeoutException:
            logger.exception("Local Ollama timed out")
            await message.reply_text(
                "The local AI engine took too long to respond. Please try again."
            )
        except httpx.HTTPStatusError as exc:
            logger.exception("Ollama returned an HTTP error")
            await message.reply_text(
                f"The local AI engine returned an error (HTTP {exc.response.status_code}). "
                "Check that the model is installed and try again."
            )
        except Exception:
            logger.exception("Failed to process a message for Telegram user %s", user_id)
            await message.reply_text("Sorry, something went wrong. Please try again.")
