"""
LLM service facade.
Supports:
  - Anthropic (cloud)
  - Ollama (open-source local models)
Provides two modes:
  - stream()   : yields text chunks (for explanations)
  - complete() : returns full text (for JSON outputs)
"""

import json
import re
from typing import AsyncIterator

import anthropic
import httpx

from backend.core.config import settings

MAX_TOKENS = settings.llm_max_tokens
TIMEOUT = 300.0

_provider = settings.llm_provider.strip().lower()
_model = settings.llm_model.strip()

if _provider == "anthropic":
    if not settings.anthropic_api_key:
        raise RuntimeError("ANTHROPIC_API_KEY is required when LLM_PROVIDER=anthropic")
    _anthropic_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
else:
    _anthropic_client = None


def _ollama_chat_url() -> str:
    return f"{settings.llm_base_url.rstrip('/')}/api/chat"


async def stream(system: str, user: str) -> AsyncIterator[str]:
    """Stream response chunks — used for explanation endpoint."""
    if _provider == "anthropic":
        async with _anthropic_client.messages.stream(
            model=_model,
            max_tokens=MAX_TOKENS,
            system=system,
            messages=[{"role": "user", "content": user}],
        ) as stream_resp:
            async for text in stream_resp.text_stream:
                yield text
        return

    if _provider == "ollama":
        payload = {
            "model": _model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": True,
            "options": {
                "num_predict": settings.ollama_num_predict,
                "num_ctx": settings.ollama_num_ctx,
            },
        }
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            async with client.stream("POST", _ollama_chat_url(), json=payload) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    obj = json.loads(line)
                    text = obj.get("message", {}).get("content", "")
                    if text:
                        yield text
        return

    raise ValueError(f"Unsupported LLM_PROVIDER: {_provider}")


async def complete(system: str, user: str, max_tokens: int = MAX_TOKENS) -> str:
    """Return full response text — used for JSON-output endpoints."""
    if _provider == "anthropic":
        message = await _anthropic_client.messages.create(
            model=_model,
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return message.content[0].text

    if _provider == "ollama":
        payload = {
            "model": _model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "options": {
                "num_predict": settings.ollama_num_predict,
                "num_ctx": settings.ollama_num_ctx,
            },
        }
        async with httpx.AsyncClient(timeout=TIMEOUT) as client:
            resp = await client.post(_ollama_chat_url(), json=payload)
            resp.raise_for_status()
            data = resp.json()
        return data.get("message", {}).get("content", "")

    raise ValueError(f"Unsupported LLM_PROVIDER: {_provider}")


async def complete_json(system: str, user: str) -> dict | list:
    """
    Return parsed JSON — retries once if the first response is malformed.
    Strips markdown code fences if present.
    """
    for attempt in range(2):
        raw = await complete(system, user)
        # Strip ```json ... ``` fences
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            if attempt == 1:
                raise ValueError(f"Claude returned invalid JSON after 2 attempts: {raw[:200]}")
            # Retry with an explicit reminder
            user = user + "\n\nIMPORTANT: Return ONLY valid JSON. No markdown."
