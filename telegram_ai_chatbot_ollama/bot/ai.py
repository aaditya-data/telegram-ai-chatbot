"""Local Ollama chat integration. No paid AI API is used."""
import os
import httpx

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "You are a friendly, helpful AI assistant. Be accurate and clear.",
)
TIMEOUT_SECONDS = 180.0

async def generate_reply(history: list[dict[str, str]]) -> str:
    """Send chat history to the local Ollama server and return its reply."""
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(history)

    async with httpx.AsyncClient(timeout=TIMEOUT_SECONDS) as client:
        response = await client.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json={
                "model": OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": 0.7,
                    "num_ctx": 4096
                }
            },
        )
        response.raise_for_status()
        data = response.json()

    answer = data.get("message", {}).get("content", "").strip()
    if not answer:
        raise RuntimeError("Ollama returned an empty response.")
    return answer
