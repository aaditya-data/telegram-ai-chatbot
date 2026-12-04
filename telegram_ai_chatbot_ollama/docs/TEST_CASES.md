# Test Cases — Ollama Local Edition

Execute each test and record the actual outcome. Do not mark tests passed before running them.

| ID | Test | Steps | Expected result |
|---|---|---|---|
| TC-01 | Start command | Send `/start` | Welcome message appears |
| TC-02 | Help command | Send `/help` | Usage and privacy notes appear |
| TC-03 | Local model status | Send `/status` while Ollama is running and model is installed | Ollama-ready message appears |
| TC-04 | Basic chat | Ask “Explain Python simply” | Model-generated answer appears |
| TC-05 | Context | Ask a follow-up question about the previous answer | Bot uses recent context |
| TC-06 | Reset | Send `/reset`, then ask about old topic | Old stored context is cleared |
| TC-07 | User isolation | Two Telegram users chat separately | Histories are not mixed |
| TC-08 | Persistence | Chat, restart Python bot, then ask a follow-up | SQLite history remains available |
| TC-09 | Ollama stopped | Stop Ollama and send a message | Friendly local-engine connection error appears |
| TC-10 | Model missing | Configure a model not installed, then send `/status` | Bot explains the `ollama pull` command |
| TC-11 | Long answer | Ask for a detailed response | Long response is split into Telegram messages |
| TC-12 | Long input | Send more than 12,000 characters | Bot asks user to shorten the message |

## Test execution record

| Test ID | Actual result | Pass/Fail | Date |
|---|---|---|---|
| TC-01 | Not run | Pending | |
| TC-02 | Not run | Pending | |
| TC-03 | Not run | Pending | |
| TC-04 | Not run | Pending | |
| TC-05 | Not run | Pending | |
| TC-06 | Not run | Pending | |
| TC-07 | Not run | Pending | |
| TC-08 | Not run | Pending | |
| TC-09 | Not run | Pending | |
| TC-10 | Not run | Pending | |
| TC-11 | Not run | Pending | |
| TC-12 | Not run | Pending | |
