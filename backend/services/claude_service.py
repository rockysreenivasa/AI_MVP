"""
Claude service — wraps the Anthropic async client.
Provides two modes:
  - stream()  : yields text chunks (for explanations)
  - complete() : returns full text (for JSON outputs)
"""

import json
import re
from typing import AsyncIterator

import anthropic

from backend.core.config import settings

MODEL = "claude-sonnet-4-6"
MAX_TOKENS = 1024

_client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)


async def stream(system: str, user: str) -> AsyncIterator[str]:
    """Stream response chunks — used for explanation endpoint."""
    async with _client.messages.stream(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": user}],
    ) as stream:
        async for text in stream.text_stream:
            yield text


async def complete(system: str, user: str, max_tokens: int = MAX_TOKENS) -> str:
    """Return full response text — used for JSON-output endpoints."""
    message = await _client.messages.create(
        model=MODEL,
        max_tokens=max_tokens,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return message.content[0].text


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
