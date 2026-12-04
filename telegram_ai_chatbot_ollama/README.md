# Telegram AI Chatbot — Ollama Local Edition (₹0 AI/API/hosting cost)

A Telegram chatbot powered by a model running locally on your computer using Ollama. Python connects Telegram messages to the local Ollama HTTP API. Conversation history is stored in SQLite.

**No OpenAI API key or paid AI API is required.** Telegram bot messaging is free. The bot owner's laptop must stay powered on, connected to the internet, and running the bot for users to receive replies.

## What is free, and what is not?

- Python, this code, Ollama, and SQLite: free.
- Telegram Bot API: free for ordinary bot messaging, subject to Telegram's platform rules and limits.
- AI inference: runs locally; no per-token AI API bill.
- Hardware/electricity/internet: your own costs.
- Model download: free, but uses internet data and disk space.
- This is not 24/7 cloud hosting. If your laptop sleeps, shuts down, loses internet, or the bot process stops, the bot cannot reply.

## Recommended setup for an HP laptop with 16 GB RAM

Start with `qwen2.5:3b`. It is a relatively small instruction model and is a sensible first test on a 16 GB RAM laptop. Model performance and speed depend on your CPU, available memory, and other running apps. Close heavy apps if it runs slowly. The model download requires several GB of disk space.

If it is too slow or your laptop struggles, try a smaller model such as `llama3.2:1b` by changing `OLLAMA_MODEL` in `.env` and pulling that model.

## 1. Install Python

Install Python 3.11 or newer from https://www.python.org/downloads/. On Windows, select **Add Python to PATH**.

## 2. Install Ollama

1. Download Ollama for Windows from https://ollama.com/download.
2. Install it and launch Ollama. It normally runs in the background.
3. Open PowerShell or Command Prompt.
4. Download the model:

   ```powershell
   ollama pull qwen2.5:3b
   ```

5. Test the model locally:

   ```powershell
   ollama run qwen2.5:3b
   ```

   Type a question. To exit the model chat, type `/bye`.

Ollama's local API normally listens at `http://127.0.0.1:11434`. You can check installed models with:

```powershell
ollama list
```

## 3. Create a Telegram bot

1. Open Telegram and contact https://t.me/BotFather.
2. Send `/newbot`.
3. Choose a display name, e.g. `Nova Local AI`.
4. Choose a unique username ending in `bot`.
5. Copy the token BotFather gives you. Keep it secret.

Telegram is still required to deliver messages, so the laptop needs an internet connection even though AI inference is local.

## 4. Set up this Python project

Extract the ZIP. Open a terminal in the `telegram_ai_chatbot_ollama` folder.

Create a virtual environment:

```powershell
py -3.11 -m venv .venv
```

Activate it in PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use Command Prompt:

```cmd
.venv\Scripts\activate.bat
```

Install the packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 5. Configure the bot

Copy `.env.example` to `.env` in the project root. On Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the Telegram token:

```dotenv
TELEGRAM_BOT_TOKEN=paste_your_real_token_here
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:3b
BOT_NAME=Nova
SYSTEM_PROMPT=You are Nova, a friendly, helpful AI assistant. Give accurate, clear, practical answers. If you are unsure, say so.
CHAT_HISTORY_LIMIT=20
```

No OpenAI key is needed. Do not share your Telegram token or upload `.env` to GitHub.

## 6. Start the chatbot

Keep Ollama running. In a second terminal, open the project folder, activate `.venv`, then run:

```powershell
python main.py
```

Open your bot in Telegram and press Start or send `/start`. Try a question such as “Explain SQL joins with an example.” Then ask a follow-up question to test conversation context.

## 7. Commands

| Command | Purpose |
|---|---|
| `/start` | Welcome and instructions |
| `/help` | Usage and privacy information |
| `/reset` | Delete your own saved conversation history |
| `/status` | Check local Ollama connection and model availability |

## 8. Project structure

```text
telegram_ai_chatbot_ollama/
├── bot/
│   ├── __init__.py
│   ├── ai.py
│   ├── database.py
│   └── handlers.py
├── docs/
│   ├── PROJECT_DOCUMENTATION.md
│   └── TEST_CASES.md
├── .env.example
├── .gitignore
├── main.py
└── requirements.txt
```

## 9. How it works

1. Telegram sends a user's message to the bot through long polling.
2. `bot/handlers.py` identifies the Telegram user and stores the message.
3. `bot/database.py` retrieves the latest messages for that user.
4. `bot/ai.py` sends the system prompt and recent conversation to `http://127.0.0.1:11434/api/chat`.
5. Ollama runs the selected model locally and returns generated text.
6. The assistant reply is stored in SQLite and sent to Telegram.

## 10. Troubleshooting

### Bot says it cannot reach Ollama
- Open Ollama from the Windows Start menu.
- In PowerShell, run `ollama list`.
- Check that `OLLAMA_BASE_URL` is `http://127.0.0.1:11434`.
- Try `ollama run qwen2.5:3b` to verify the model works.

### Model not installed
Run:

```powershell
ollama pull qwen2.5:3b
```

The model name in `.env` must match the installed model tag.

### Bot does not respond
- Confirm `python main.py` is still running.
- Confirm the laptop has internet access.
- Send `/status` to the bot.
- Check `bot.log` for errors.
- Ensure you did not start multiple bot processes with the same token.

### Slow responses / high memory use
- First model load can take longer.
- Close unnecessary applications.
- Try `ollama pull llama3.2:1b` and set `OLLAMA_MODEL=llama3.2:1b` in `.env`.
- Smaller models are usually faster but may give less capable answers.

### Telegram token error
Check the token copied from BotFather. If it has been exposed, revoke it using BotFather and configure the replacement in `.env`.

## 11. Privacy and security

- AI inference is local on the bot owner's computer. Messages are still transmitted to Telegram to deliver them.
- Chat messages are stored in `chat_history.db` on the bot owner's laptop.
- Anyone with access to that computer and database may be able to read stored messages.
- Tell users what is stored and how to request deletion.
- `/reset` deletes the requesting Telegram user's stored messages.
- Keep `.env` private and restrict access to the laptop.
- Do not ask users to send passwords, payment details, or other sensitive information.
- This starter project has no rate limiting or moderation layer. Add both before inviting large numbers of strangers.

## 12. Important limitations

- The bot works only while the laptop and bot process are running and online.
- It uses text messages only; voice, images, and PDFs are not implemented.
- Local model answers may be inaccurate and should not be treated as professional advice.
- SQLite is intended for a small prototype. Larger deployments should consider PostgreSQL.
- The model is downloaded to your laptop; it is not streamed from a paid AI service.

## Official references

- Ollama download: https://ollama.com/download
- Ollama documentation: https://docs.ollama.com/
- Ollama API: https://docs.ollama.com/api/chat
- Telegram Bot API: https://core.telegram.org/bots/api
- python-telegram-bot: https://docs.python-telegram-bot.org/
- Python: https://docs.python.org/3/
- SQLite: https://www.sqlite.org/docs.html
