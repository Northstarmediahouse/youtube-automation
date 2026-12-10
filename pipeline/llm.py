"""Thin wrapper around the Claude API for JSON-shaped answers."""
from __future__ import annotations

import json
import os

import anthropic

from .config import env

MODEL = os.getenv("CLAUDE_MODEL") or "claude-opus-5-5"


class LLMError(RuntimeError):
    pass


def _client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=env("ANTHROPIC_API_KEY"))


def generate_json(system: str, prompt: str, schema: dict, effort: str = "high") -> dict:
    """Ask Claude for an answer that must match `schema` (JSON Schema)."""
    try:
        with _client().beta.messages.stream(
            model=MODEL,
            max_tokens=64000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",          # if a safety check declines, retry on a fallback model
            thinking={"type": "adaptive"},
            output_config={"effort": effort, "format": {"type": "json_schema", "schema": schema}},
            system=system,
            messages=[{"role": "user", "content": prompt}],
        ) as stream:
            msg = stream.get_final_message()
    except anthropic.AuthenticationError as e:
        raise LLMError("Claude API key was rejected. Check ANTHROPIC_API_KEY.") from e
    except anthropic.RateLimitError as e:
        raise LLMError("Claude API rate limit hit after retries. Try again in a minute.") from e
    except anthropic.APIStatusError as e:
        raise LLMError(f"Claude API error {e.status_code}: {e.message}") from e
    except anthropic.APIConnectionError as e:
        raise LLMError("Could not reach the Claude API (network).") from e

    if msg.stop_reason == "refusal":
        raise LLMError("Claude declined this request.")
    if msg.stop_reason == "max_tokens":
        raise LLMError("Answer was cut off (max_tokens). Ask for fewer items.")
    text = next((b.text for b in msg.content if b.type == "text"), None)
    if not text:
        raise LLMError("Claude returned no text.")
    return json.loads(text)
