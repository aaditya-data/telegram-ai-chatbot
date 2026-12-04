# AI-Powered Telegram Chatbot Using Python and Ollama

## 1. Project Overview

### What the project is

This project is a text-based Telegram chatbot. A Python program receives Telegram updates, saves users' messages in a local SQLite database, and asks a locally running Ollama language model to generate a response. The Python bot then sends that response back to Telegram.

The configured model name is `qwen2.5:3b`. The project can use another Ollama model by changing `OLLAMA_MODEL` in the local `.env` file and installing that model in Ollama.

### Problem it addresses

A basic command-based chatbot usually responds with fixed text. This project lets a Telegram user ask varied questions in natural language and receive generated responses. It keeps a limited amount of recent conversation history for each Telegram user so that follow-up questions can include context.

### Why it was developed

The project demonstrates how to connect a messaging platform to a locally run AI model. The AI generation does not require a paid, hosted AI API. Telegram messaging still requires an internet connection, and the laptop must run the bot and Ollama.

### Objectives and implemented features

- Receive Telegram updates using long polling.
- Respond to `/start`, `/help`, `/reset`, and `/status`.
- Accept ordinary text messages.
- Generate replies through Ollama's local chat API.
- Save user and assistant messages to SQLite.
- Retrieve a configurable number of recent messages for context.
- Keep histories separated by Telegram user ID.
- Handle common Ollama connection, timeout, and HTTP errors.
- Split long AI responses into Telegram-sized messages.
- Keep configuration such as the bot token outside Python source code.

This is a prototype application. It does not provide voice or image processing, web search, a moderation system, rate limiting, an admin dashboard, or cloud hosting.

## 2. Technologies Used

| Technology | What it does in this project | Why it is used |
|---|---|---|
| Python | Runs the bot, processes updates, calls Ollama, and manages database operations. | It has mature Telegram, HTTP, and SQLite support and is suitable for a small asynchronous application. |
| Telegram Bot API | Carries user messages to the bot and delivers bot replies. | It provides the messaging interface used by the project. |
| `python-telegram-bot` 22.x | Provides Telegram's `Application`, command and message handlers, update types, and polling. | It provides a Python interface to the Telegram Bot API and supports asynchronous handlers. |
| Ollama | Runs a language model on the bot owner's computer and exposes a local HTTP API. | It enables local inference instead of sending prompts to a paid AI inference API. |
| Qwen 2.5 3B | The configured default model (`qwen2.5:3b`) that generates text responses through Ollama. | It is a relatively small local model selected in the project configuration. Actual availability depends on whether it has been downloaded into Ollama. |
| SQLite | Stores each user's conversation messages in `chat_history.db`. | It is file-based and does not require a separate database server. |
| HTTPX | Makes asynchronous HTTP requests to Ollama's `/api/chat` and `/api/tags` endpoints. | It integrates with asynchronous Python handlers and supports request timeouts and HTTP error checks. |
| `python-dotenv` | Loads values from the root `.env` file into process environment variables. | It lets the project configure a Telegram token and Ollama settings without hard-coding them in Python. |
| Python `asyncio` | Provides asynchronous execution and per-user locks. | It helps the bot handle network operations without blocking its event loop and serializes each user's message handling. |
| Python `sqlite3` and `pathlib` | Create SQLite connections and resolve the database file path. | Both are part of Python's standard library. |
| Python `logging` | Writes startup and error messages to the console and `bot.log`. | It helps diagnose bot, Ollama, and message-processing problems. |
| Python `os` and `sys` | Read environment variables and direct console logging to standard output. | They are standard-library utilities used for configuration and process logging. |

### Dependencies declared by the project

The root `requirements.txt` declares:

- `python-telegram-bot>=22.0,<23.0`
- `httpx>=0.27.0,<1.0`
- `python-dotenv>=1.0.0,<2.0`

SQLite, `asyncio`, `logging`, `os`, `sys`, and `pathlib` are included with Python and are not listed as pip dependencies.

## 3. How the Project Works

### Startup and message workflow

1. The owner starts `main.py`. It loads `.env` with `python-dotenv`.
2. The program checks that `TELEGRAM_BOT_TOKEN` exists and is not the example placeholder.
3. It configures logging and initializes the SQLite table and index.
4. It builds a `python-telegram-bot` application using the token.
5. It registers the four command handlers and a handler for text messages that are not commands.
6. `run_polling()` repeatedly checks Telegram for new message updates.
7. When a user sends ordinary text, Telegram delivers the update to the running Python bot.
8. The text handler checks that the update has a user, message, and non-empty text. It rejects messages over 12,000 characters.
9. A per-user asynchronous lock prevents two messages from the same user being processed simultaneously by this bot process.
10. The bot sends a typing indicator and saves the user's message in SQLite.
11. It retrieves that user's most recent messages, up to `CHAT_HISTORY_LIMIT` (20 if the setting is absent or invalid; the provided `.env.example` currently specifies 30).
12. The AI module puts the system prompt before the conversation history and sends it to Ollama's `/api/chat` endpoint. The request asks Ollama for a complete, non-streamed response.
13. Ollama runs the configured model locally and returns a response. The AI module extracts and validates the response text.
14. The bot saves the assistant response in SQLite and replies to Telegram. Responses are divided into chunks of at most 4,000 characters.

The user message is saved before AI generation. If generation fails, that user message remains in history, but no assistant message is added for that failed attempt. The assistant answer is saved before it is sent to Telegram.

### Message flowchart

```text
User sends text in Telegram
            |
            v
Telegram Bot API delivers update
            |
            v
main.py polling -> bot/handlers.py validates text
            |
            v
Acquire lock for this Telegram user
            |
            v
Save user message in SQLite
            |
            v
Read this user's recent messages from SQLite
            |
            v
Add system prompt and call Ollama /api/chat
            |
            v
Ollama runs configured local model and returns text
            |
            v
Save assistant message in SQLite
            |
            v
Send response (split into chunks) through Telegram
```

## 4. Project Structure

The main project files and directories are:

```text
telegram_ai_chatbot_ollama/
├── .env                         # Local settings and Telegram token; private
├── .env.example                 # Example configuration file
├── .gitignore                   # Lists local files to exclude from Git
├── .venv/                       # Locally created Python virtual environment
├── README.md                    # Setup and user-facing instructions
├── PROJECT_DOCUMENTATION.md     # This detailed project guide
├── main.py                      # Application startup and handler registration
├── requirements.txt             # Third-party Python dependencies
├── bot/
│   ├── __init__.py              # Marks bot as a Python package
│   ├── ai.py                    # Ollama request and response processing
│   ├── database.py              # SQLite schema and history operations
│   └── handlers.py              # Telegram commands and text-chat flow
├── docs/
│   ├── PROJECT_DOCUMENTATION.md # Earlier project overview document
│   └── TEST_CASES.md            # Manual test cases and pending test record
├── chat_history.db              # Created at runtime to store messages
├── bot.log                      # Created at runtime for log output
└── __pycache__/                 # Generated Python bytecode cache, if present
```

Some runtime or generated items, such as `.venv`, `chat_history.db`, `bot.log`, and `__pycache__`, may not exist until the project is run or set up. The `.venv` directory contains installed interpreter packages; its internal files are generated and are not application source code. The exact local directory contents can vary.

### How the files work together

- `main.py` loads settings, initializes the database and Telegram application, then connects Telegram updates to functions in `bot/handlers.py`.
- `bot/handlers.py` manages commands and normal text. For a normal message it calls `bot/database.py` to store and read history, then calls `bot/ai.py` for an answer.
- `bot/ai.py` sends the prompt and messages to Ollama and returns the generated text.
- `bot/database.py` reads and writes `chat_history.db`.
- `.env` provides local configuration; `.env.example` documents the settings to configure.
- `requirements.txt` lets pip install the external packages used by the Python files.
- `README.md` gives a quick setup guide. `docs/TEST_CASES.md` lists manual tests; its execution table should be updated only after tests are actually run.
- `.gitignore` excludes `.env`, `.venv/`, Python caches, database files, and `bot.log` from Git.
- `bot/__init__.py` is empty and makes `bot` importable as a package.

The root `PROJECT_DOCUMENTATION.md` is the detailed guide requested for project study and presentation. A separate earlier document with the same filename exists under `docs/`.

## 5. Code Explanation

### `main.py` — application entry point

#### Imports and configuration

- `logging` configures diagnostic messages.
- `os` reads `TELEGRAM_BOT_TOKEN`.
- `sys` provides `sys.stdout` as a logging destination.
- `load_dotenv()` reads `.env` before the project handler and AI modules are imported. Those modules read their settings when they are imported.
- `Application`, `CommandHandler`, `MessageHandler`, and `filters` come from `python-telegram-bot`.
- `initialize_database` creates the database schema.
- Handler functions are imported from `bot.handlers`.

#### `main()`

1. Reads `TELEGRAM_BOT_TOKEN`. If it is missing or starts with `replace_`, startup stops with a `RuntimeError`.
2. Configures logging with a timestamp, severity, logger name, and message. Logs are written to the terminal and `bot.log`.
3. Calls `initialize_database()` before the bot begins handling updates.
4. Builds the Telegram application with `Application.builder().token(...).build()`.
5. Registers `/start`, `/help`, `/reset`, and `/status`.
6. Registers `handle_text` for `filters.TEXT & ~filters.COMMAND`: text messages are processed, while command messages are not treated as ordinary chat.
7. Calls `run_polling(allowed_updates=["message"])` to run the bot and receive message updates.

The `if __name__ == "__main__":` guard calls `main()` when this file is executed directly with Python.

### `bot/handlers.py` — Telegram commands and chat messages

#### Important settings and shared state

- `BOT_NAME` comes from `BOT_NAME`; it defaults to `Nova`.
- `HISTORY_LIMIT` reads `CHAT_HISTORY_LIMIT`, defaulting to `20`. If it cannot be converted to an integer, the code logs a warning and uses `20`.
- `TELEGRAM_MAX_LENGTH = 4000` is the chunk length used when sending model answers.
- `_user_locks` stores an `asyncio.Lock` for each Telegram user ID handled by this process.

#### `get_user_lock(user_id)`

Returns the lock associated with a user. A lock is created the first time that user is seen. `handle_text` uses it so messages from the same user are handled one at a time within this bot process.

#### `check_ollama()`

Makes an HTTP GET request to `{OLLAMA_BASE_URL}/api/tags` with a five-second timeout. It reads the names of installed models and compares them with `OLLAMA_MODEL`. It accepts an exact model name or a name with the same base before a colon (for example, a base model name with a different tag). It returns `(True, details)` when reachable and installed, or `(False, details)` for a missing model or request/parsing problem.

`/status` uses this function. This check is a status check, not a model-generation test: it checks the tags endpoint and configured model name.

#### Command handlers

- `start_command(...)` greets the Telegram user's first name when available, introduces the bot, and lists its commands.
- `help_command(...)` explains ordinary text chat, reset and status commands, and notes that messages are sent to Telegram and saved locally.
- `reset_command(...)` deletes stored rows for the requesting Telegram user ID and confirms the reset.
- `status_command(...)` calls `check_ollama()` and sends a success or warning symbol with the result.

#### `handle_text(...)`

This asynchronous function handles normal text:

1. Gets the Telegram user and message from the update. If either is missing, or the update has no text, it returns without processing.
2. Strips whitespace from the text. Empty text gets a prompt to send text.
3. Rejects input longer than 12,000 characters.
4. Acquires the user's lock.
5. Sends Telegram's typing action.
6. Calls `add_message(user_id, "user", user_text)`.
7. Calls `get_recent_messages(...)` using `HISTORY_LIMIT`.
8. Awaits `generate_reply(history)`.
9. Saves the response with role `assistant`.
10. Sends the response in successive 4,000-character chunks.

The exception handling distinguishes:

- `httpx.ConnectError`: Ollama is unreachable.
- `httpx.TimeoutException`: Ollama did not respond before the request timeout.
- `httpx.HTTPStatusError`: Ollama returned an unsuccessful HTTP status.
- Other exceptions: logged with the Telegram user ID and reported with a general retry message.

These are user-facing error messages; the full exception details are logged for diagnosis.

### `bot/ai.py` — Ollama integration

#### Module settings

- `OLLAMA_BASE_URL` defaults to `http://127.0.0.1:11434` and has trailing slashes removed.
- `OLLAMA_MODEL` defaults to `qwen2.5:3b`.
- `SYSTEM_PROMPT` defaults to a short instruction to be friendly, helpful, accurate, and clear.
- `TIMEOUT_SECONDS` is `180.0`.

The environment can override these settings. The system prompt is sent to the model as the `system` message.

#### `generate_reply(history)`

This asynchronous function:

1. Creates a message list with the system prompt as the first entry.
2. Appends the supplied conversation history. Each history entry has a `role` and `content`.
3. Creates an `httpx.AsyncClient` with the 180-second timeout.
4. Sends a POST request to `{OLLAMA_BASE_URL}/api/chat`.
5. Includes the configured model, messages, `"stream": False`, temperature `0.7`, and context size `4096`.
6. Calls `raise_for_status()` so an unsuccessful HTTP response becomes an HTTPX exception.
7. Extracts and strips `message.content` from the JSON response.
8. Raises `RuntimeError` if Ollama returns no usable answer; otherwise returns the answer string.

`stream: False` means the bot waits for the completed response instead of forwarding incremental tokens.

### `bot/database.py` — SQLite storage

#### `DB_PATH`

The path is calculated from the location of `database.py`: its parent is `bot/`, and the parent's parent is the project root. The database is therefore stored as `chat_history.db` in the project root.

#### `connect()`

Opens a SQLite connection and sets `row_factory` to `sqlite3.Row`, which allows retrieved fields to be accessed by column name.

#### `initialize_database()`

Creates the `messages` table if it does not exist and creates an index on `(telegram_user_id, id)` to assist per-user, chronological message lookups.

#### `add_message(user_id, role, content)`

Inserts one message using SQL placeholders (`?`) and a tuple of values. Parameterized values help avoid treating message text as SQL code.

#### `get_recent_messages(user_id, limit=20)`

Selects rows for one user. The inner query sorts newest-first and limits the number of rows. The outer query restores chronological order so the model sees the selected conversation from oldest to newest. It returns a list such as:

```python
[
    {"role": "user", "content": "What is a variable?"},
    {"role": "assistant", "content": "A variable is a named place to store a value."}
]
```

The limit counts individual messages, not conversation turns. For example, a limit of 20 means at most 20 database rows, which may represent fewer than 20 user/assistant exchanges.

#### `clear_user_history(user_id)`

Deletes all rows belonging to the supplied Telegram user ID. It does not delete other users' histories or remove the database file itself.

Database operations use SQLite connection context managers, which commit successful changes and close the connection when the block finishes.

## 6. Database Explanation

SQLite is a relational database included with Python. In this application it stores data in a local file instead of requiring a separate database server. The database file is created in the project root when the code first connects and initializes the schema.

### Actual schema

The project creates this table:

| Column | SQLite definition | Meaning |
|---|---|---|
| `id` | `INTEGER PRIMARY KEY AUTOINCREMENT` | Unique, increasing identifier for each message row. |
| `telegram_user_id` | `INTEGER NOT NULL` | Telegram ID of the user who sent or received the message. Used to keep histories separate. |
| `role` | `TEXT NOT NULL CHECK(role IN ('user', 'assistant'))` | Whether the row is a user's message or the assistant's response. The constraint allows only these two values. |
| `content` | `TEXT NOT NULL` | Message text. |
| `created_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | Time SQLite inserted the row, unless another value is supplied. |

It also creates the index `idx_messages_user_id_id` over `telegram_user_id` and `id`.

### Example message records

If a user asks “Hi” and the assistant answers “Hello!”, the table contains separate rows:

| id | telegram_user_id | role | content |
|---:|---:|---|---|
| 1 | Example user ID | user | Hi |
| 2 | Example user ID | assistant | Hello! |

The example ID is illustrative, not a real user's ID.

### Save, retrieve, and reset behavior

- Each accepted user message is inserted before calling Ollama.
- The assistant response is inserted after successful generation and before Telegram delivery.
- Recent rows are filtered by `telegram_user_id`, which prevents one user's stored messages from being included in another user's prompt.
- `/reset` deletes all rows for the requesting user's ID.
- The SQLite database persists across bot restarts unless the file is manually removed.

The code does not define automatic expiration or retention cleanup. The `/reset` command is the implemented way for a user to clear their own stored conversation.

## 7. Bot Commands and Features

| Command or feature | Implemented behavior |
|---|---|
| `/start` | Sends a greeting, a short description, and the command list. |
| `/help` | Explains how to chat, use reset/status, and gives a privacy note. |
| `/reset` | Deletes the requesting Telegram user's messages from SQLite. |
| `/status` | Checks whether Ollama's tags endpoint is reachable and whether the configured model appears installed. |
| Normal text message | Saves the message, loads recent history, requests an Ollama response, saves the answer, and sends it to Telegram. |
| Conversation context | Supplies up to the configured number of latest message rows for the same Telegram user to Ollama. |
| Long input guard | Rejects a message whose stripped text has more than 12,000 characters. |
| Long response handling | Splits a generated answer into chunks of up to 4,000 characters. |
| Typing indicator | Sends Telegram's typing action while processing a normal message. |
| Per-user processing lock | Serializes message processing per user in the current bot process. |
| Error handling | Gives friendly messages for common connection, timeout, and HTTP errors and logs exceptions. |

The registered ordinary-message handler is for text and excludes Telegram commands. Voice, photo, document, and other non-text messages do not have a dedicated handler in this project.

## 8. Installation and Execution on Windows

### Prerequisites

- Windows computer.
- Python 3.11 or newer. The exact interpreter must be compatible with the project's dependencies.
- Ollama installed and running locally.
- The required Ollama model downloaded. The configured default is `qwen2.5:3b`.
- A Telegram bot token created using BotFather.
- Internet access for Telegram messaging and initially downloading dependencies/model files.

AI inference is local, but Telegram messages still pass through Telegram's service. The computer must remain powered on with the bot process running, and Ollama must be available.

### Open PowerShell in the project root

The project root is the folder containing `main.py`, `requirements.txt`, and `.env.example`. For the current project location:

```powershell
cd "C:\Users\AADITYAPRASAD\Downloads\telegram_ai_chatbot_ollama_free\telegram_ai_chatbot_ollama"
```

If PowerShell is already in this folder, do not `cd` into `telegram_ai_chatbot_ollama` again; that would try to enter a nested folder that does not exist.

### Create a virtual environment and install dependencies

Run these commands from the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell blocks activation scripts, either use a process-only policy change for that PowerShell window:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Or avoid activation and explicitly use the virtual environment's interpreter:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Install and verify the Ollama model

Start Ollama, then run:

```powershell
ollama pull qwen2.5:3b
ollama list
```

`ollama pull` downloads the model. `ollama list` displays locally available models. The configured name must match an installed model name or compatible tag for `/status` to report it as available.

### Configure `.env`

Create `.env` from `.env.example` if needed:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and set your own Telegram BotFather token and desired settings. For example:

```dotenv
TELEGRAM_BOT_TOKEN=replace_with_your_private_bot_token
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=qwen2.5:3b
BOT_NAME=Nova
SYSTEM_PROMPT=You are Nova, a friendly, helpful AI assistant. Give accurate and clear answers.
CHAT_HISTORY_LIMIT=20
```

Do not paste a real token into documentation, upload it to GitHub, or share it in screenshots or messages. `.gitignore` excludes `.env`, but secrets should still be kept private. The current `.env.example` in this project folder appears to contain a populated token rather than a placeholder; before sharing or publishing the project, replace that value with a dummy placeholder and revoke/replace any real token that has been exposed.

`load_dotenv()` reads the root `.env` when `main.py` starts. The Python modules use defaults when optional settings are absent. `CHAT_HISTORY_LIMIT` defaults to 20 in `bot/handlers.py`; the supplied `.env.example` currently sets it to 30. The value in the actual `.env` takes precedence in normal setup.

### Start the bot

Keep Ollama running. From the project root, run either:

```powershell
.\.venv\Scripts\python.exe main.py
```

Or, after activating the environment:

```powershell
python main.py
```

The application logs a startup message. A successful Telegram connection can be confirmed in the logs when the bot authenticates and begins polling. Then open the bot in Telegram and send `/start`.

### Stop the bot

In the terminal running the bot, press:

```text
Ctrl+C
```

The bot process stops. Ollama is a separate application and may remain running.

### Useful troubleshooting checks

- `ModuleNotFoundError: No module named 'dotenv'`: run the command using `.\.venv\Scripts\python.exe`, or activate `.venv` before running `python main.py`; install dependencies into that environment with `python -m pip install -r requirements.txt`.
- Telegram token error: verify that `.env` is in the same project root as `main.py` and that the token is valid.
- Ollama connection error: start Ollama and check `OLLAMA_BASE_URL`.
- Missing-model status: run `ollama pull qwen2.5:3b` or install the model configured in `OLLAMA_MODEL`.
- Wrong working directory: change to the directory containing `main.py` before running it.
- More information: inspect `bot.log` and the terminal output.

## 9. Project Architecture

### Component architecture

```text
+-------------------+         Telegram Bot API         +------------------------+
| Telegram user     | <-------------------------------> | Python application     |
| Telegram app      |    messages and bot responses     | main.py + handlers.py  |
+-------------------+                                    +-----------+------------+
                                                                     |
                                              +----------------------+----------------------+
                                              |                                             |
                                              v                                             v
                                   +----------------------+                    +---------------------+
                                   | SQLite               |                    | ai.py / HTTPX       |
                                   | chat_history.db      |                    | Local HTTP request  |
                                   +----------------------+                    +----------+----------+
                                                                                           |
                                                                                           v
                                                                                +---------------------+
                                                                                | Ollama              |
                                                                                | Qwen 2.5 3B model   |
                                                                                | runs on this PC     |
                                                                                +---------------------+
```

### Communication boundaries

- **Telegram user to Python bot:** User messages travel through Telegram's servers. The Python application receives updates using polling.
- **Python bot to Ollama:** `bot/ai.py` sends JSON over HTTP to the configured local Ollama URL, normally `http://127.0.0.1:11434`.
- **Ollama to Qwen:** Ollama loads and runs the configured model locally. The model generates the response text.
- **Python bot to SQLite:** `bot/database.py` uses Python's SQLite driver to store and retrieve message rows from the local database file.
- **Python bot to Telegram:** The handler sends the completed response using the Telegram library.

The diagram describes the configured architecture. It does not mean the model's installation or availability has been verified on every machine.

## 10. Advantages and Limitations

### Advantages

- **Local AI inference:** Prompts are sent to the configured local Ollama service for model generation rather than to a paid AI-generation API.
- **No separate database server:** SQLite stores data in a local file.
- **Conversation context:** Recent message rows are included in each AI request.
- **User separation:** Database queries filter by Telegram user ID.
- **Modular code:** Telegram handlers, AI requests, and database operations are separated into files.
- **Simple user interface:** Users interact through Telegram text messages.
- **Explicit error handling:** Common Ollama failures produce user-facing messages and diagnostic logs.

### Limitations and operational requirements

- **Internet is still required:** Telegram delivers messages over the internet. Internet is also needed to download Python packages and Ollama models.
- **The owner's computer must stay available:** The bot only replies while the computer is on, connected, Ollama is running, and the Python bot process is running.
- **Local hardware affects speed:** Generation time and memory use depend on the machine and model. The code allows up to 180 seconds for the Ollama chat request.
- **Model output can be inaccurate:** Generated content should be checked, especially for important decisions.
- **Only text chat is implemented:** There is no voice, image, or document processing.
- **History is bounded per request, not automatically deleted:** The database persists until the user resets their history or its file is removed. There is no automatic expiration policy.
- **Per-user lock is process-local:** It coordinates handlers within one running bot process. It is not a distributed lock for multiple bot instances.
- **No rate limiting or moderation:** The code does not limit request frequency or filter harmful content.
- **No cloud hosting or high-availability setup:** The application is a local prototype; it has no deployment, monitoring, or failover service.
- **SQLite is suitable for this small application:** A larger multi-instance service may require a server database and additional synchronization.
- **Telegram remains a third party:** User messages are transmitted through Telegram even though AI inference is local.

### Future improvements (not currently implemented)

Potential additions include automated unit/integration tests, rate limiting, moderation, retention controls, admin tools, voice/image/document support, web search, deployment automation, and a server database for a larger deployment. These are ideas only; they are not features of the current code.

## 11. Conclusion

This project combines Python, Telegram, Ollama, a local language model, HTTPX, and SQLite to create a conversational text bot. It demonstrates how to receive messages through a messaging platform, process them with asynchronous handlers, add stored conversation context, call a local AI model, and return a response.

For a BCA presentation, the main concepts to explain are:

1. **Integration:** Telegram updates are connected to Python handlers using `python-telegram-bot`.
2. **Local AI:** Python sends a prompt to Ollama's local HTTP chat API, and Ollama runs the configured model.
3. **Persistence:** SQLite stores messages and retrieves recent history by Telegram user ID.
4. **Asynchronous processing:** The code awaits network operations and uses a per-user lock to serialize that user's messages.
5. **Configuration and privacy:** Environment variables keep deployment settings separate from application code, while the bot token and local message database require careful protection.

The project is a practical learning prototype, not a fully hosted production service. Its documented behavior is based on the source code and configuration files; the manual test checklist in `docs/TEST_CASES.md` should be run on the target machine before claiming those scenarios have passed.
