# Project Documentation
## Design and Development of a Telegram AI Chatbot Using Python and Local Ollama

### 1. Abstract
This project implements a conversational chatbot inside Telegram. A Python application receives Telegram messages, retrieves the user's recent conversation history from SQLite, and sends the conversation to a locally running Ollama model. Ollama performs AI inference on the bot owner's computer and returns a response that the bot sends back through Telegram. This avoids paid AI API usage, although internet access is still required for Telegram messaging and the model must first be downloaded.

### 2. Problem statement
Traditional command-based bots usually return fixed responses and cannot handle varied natural-language conversations. This project integrates a local language model with Telegram so users can ask questions and receive context-aware replies without a per-token cloud AI API charge.

### 3. Objectives
1. Create a Telegram bot using BotFather.
2. Accept natural-language text messages.
3. Generate responses using a local Ollama model.
4. Maintain separate recent conversation histories for Telegram users.
5. Store messages persistently using SQLite.
6. Implement `/start`, `/help`, `/reset`, and `/status`.
7. Handle common connectivity and model errors.
8. Keep credentials outside the source code.

### 4. Scope
**Included:** Telegram text chat, local AI inference, recent context, SQLite storage, basic commands, and logging.

**Not included:** voice, images, PDF question answering, web search, payments, admin dashboard, and 24/7 cloud hosting. These can be future enhancements.

### 5. Technology stack

| Technology | Purpose |
|---|---|
| Python 3.11+ | Application code |
| Telegram Bot API | Messaging platform |
| python-telegram-bot 22.x | Telegram polling and handlers |
| Ollama | Local model runtime |
| Qwen 2.5 3B (default) | Local instruction-following model |
| HTTPX | Asynchronous HTTP requests to Ollama |
| SQLite | Conversation persistence |
| python-dotenv | Configuration loading |
| Python logging | Diagnostics |

### 6. System architecture
The project has four layers:

1. **Messaging layer:** Telegram delivers incoming messages and receives bot replies.
2. **Application layer:** Python handlers process commands and normal text.
3. **AI layer:** Ollama runs a model locally and exposes a local HTTP API.
4. **Data layer:** SQLite stores user and assistant messages.

### 7. Message workflow
1. A Telegram user sends a text message.
2. Telegram delivers the update to the Python bot through long polling.
3. The handler reads the sender's Telegram user ID.
4. The user's message is stored in SQLite.
5. The latest configured number of messages are retrieved.
6. The system prompt and history are sent to the local Ollama `/api/chat` endpoint.
7. Ollama generates a response on the local machine.
8. The response is stored in SQLite.
9. The bot sends the response to Telegram.

### 8. Modules

**`main.py`**: Loads `.env`, validates the Telegram token, initializes the database, registers handlers, and starts polling.

**`bot/handlers.py`**: Handles `/start`, `/help`, `/reset`, `/status`, and normal text messages. It sends typing status, uses per-user locks to reduce message-order races, and splits long responses.

**`bot/ai.py`**: Calls the local Ollama HTTP API asynchronously using HTTPX. It sends system instructions and conversation messages and extracts the model response.

**`bot/database.py`**: Creates the SQLite message table and index, inserts messages, retrieves recent history in chronological order, and clears an individual user's history.

**`.env`**: Stores the Telegram token and local model configuration. It must not be committed to source control.

### 9. Database design

Table: `messages`

| Field | Type | Description |
|---|---|---|
| `id` | INTEGER PRIMARY KEY AUTOINCREMENT | Unique row |
| `telegram_user_id` | INTEGER | Telegram sender ID |
| `role` | TEXT | `user` or `assistant` |
| `content` | TEXT | Message content |
| `created_at` | TIMESTAMP | Record timestamp |

One Telegram user can have many message rows. A user ID separates each user's context.

### 10. Functional requirements
- FR-01: Respond to `/start`.
- FR-02: Display help for `/help`.
- FR-03: Delete the requesting user's history for `/reset`.
- FR-04: Check local Ollama availability for `/status`.
- FR-05: Accept ordinary text messages.
- FR-06: Generate answers using local Ollama.
- FR-07: Keep user conversation histories separate.
- FR-08: Preserve stored messages after application restart.
- FR-09: Handle common AI connection and HTTP errors.

### 11. Non-functional requirements
- **Usability:** Normal language is sufficient to use the bot.
- **Maintainability:** Code is divided into focused modules.
- **Security:** Credentials are stored in environment variables.
- **Privacy:** Users are informed about Telegram transmission and local database storage.
- **Performance:** The bot sends only a bounded recent history to the model.
- **Availability:** The laptop, internet connection, Ollama, and bot process must be running.

### 12. Hardware and software requirements

**Suggested hardware:** Windows laptop with 16 GB RAM and enough free disk space for the model. A smaller model may be necessary on lower-spec systems. Performance varies by CPU and available memory.

**Software:** Windows 10/11, Python 3.11+, Ollama for Windows, Telegram account, and internet access.

### 13. Installation summary
1. Install Python and Ollama.
2. Download a model using `ollama pull qwen2.5:3b`.
3. Create a bot with Telegram BotFather.
4. Create and activate a Python virtual environment.
5. Install `requirements.txt`.
6. Copy `.env.example` to `.env` and add the Telegram token.
7. Run `python main.py`.
8. Open the Telegram bot and send `/start`.

### 14. Testing
Use the test cases in `TEST_CASES.md`. Record actual results; do not claim tests passed until executed on the target laptop.

### 15. Security and privacy
The AI model runs locally, but Telegram messages travel through Telegram's servers. Conversation text is stored in the local SQLite database. Keep the Telegram token secret, restrict access to the computer and database, tell users about storage, and implement retention and abuse-prevention policies before public release.

### 16. Limitations
- Laptop must remain powered on and connected to the internet.
- First model download requires internet data and disk space.
- Response speed depends on local hardware.
- Model output may be incorrect.
- Only text messages are supported in this version.
- There is no built-in rate limiting or admin dashboard.
- This is a local prototype, not a managed 24/7 service.

### 17. Future enhancements
Voice transcription and replies, image understanding, PDF retrieval, web search, PostgreSQL, admin dashboard, multilingual controls, rate limiting, moderation, Docker packaging, and automated tests.

### 18. Conclusion
The project demonstrates a practical integration of Telegram, Python, SQLite, and locally hosted AI inference. It provides a zero-AI-API-cost learning prototype and a foundation for a more advanced conversational assistant.

### 19. References
- Ollama documentation: https://docs.ollama.com/
- Ollama Chat API: https://docs.ollama.com/api/chat
- Telegram Bot API: https://core.telegram.org/bots/api
- python-telegram-bot: https://docs.python-telegram-bot.org/
- Python: https://docs.python.org/3/
- SQLite: https://www.sqlite.org/docs.html
