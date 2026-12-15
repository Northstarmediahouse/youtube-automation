"""Thin wrapper around the Claude API for JSON-shaped answers.

Optional FreeLLMAPI switch: a few low-stakes writing tasks (listed in FREE_TASKS) can go to a
FreeLLMAPI router running on your own computer instead of Claude. It is off unless
FREELLMAPI_KEY and FREELLMAPI_TASKS are set in .env. Research, fact-checks and scripts always
use Claude: free models can't search the web and get facts wrong more often.
"""
from __future__ import annotations

import json
import os
import re

import anthropic
import requests

from .config import env

MODEL = os.getenv("CLAUDE_MODEL") or "claude-opus-5-5"
FREE_URL_DEFAULT = "http://127.0.0.1:31415/v1"   # FreeLLMAPI desktop app; Docker installs use :3001

# Tasks that may use FreeLLMAPI. Anything else named in FREELLMAPI_TASKS is ignored.
FREE_TASKS = {
    "metadata": "upload: YouTube description, chapter names, tags, hashtags, Short descriptions",
    "thumbnail": "thumbnail: the 3 thumbnail text options",
}


class LLMError(RuntimeError):
    pass


def free_tasks_asked() -> set[str]:
    raw = os.getenv("FREELLMAPI_TASKS") or ""
    return {t.strip().lower() for t in raw.split(",") if t.strip()}


def free_tasks() -> set[str]:
    """Tasks switched to FreeLLMAPI: needs a key, and only FREE_TASKS can be switched."""
    if not os.getenv("FREELLMAPI_KEY"):
        return set()
    return free_tasks_asked() & set(FREE_TASKS)


def uses_free(task: str | None) -> bool:
    return bool(task) and task in free_tasks()


def can_write(task: str | None) -> bool:
    """True if some model is configured for this task (Claude, or FreeLLMAPI for it)."""
    return bool(env("ANTHROPIC_API_KEY", required=False)) or uses_free(task)


def _parse_json(text: str) -> dict:
    """Free models sometimes wrap JSON in ``` fences or add a sentence around it."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(t)
    except json.JSONDecodeError:
        a, b = t.find("{"), t.rfind("}")
        if a != -1 and b > a:
            try:
                return json.loads(t[a:b + 1])
            except json.JSONDecodeError:
                pass
    raise LLMError("FreeLLMAPI answer was not valid JSON.")


def _matches(schema: dict, value) -> bool:
    """Light check of the parts of JSON Schema the pipeline uses: types, required keys, items."""
    kind = schema.get("type")
    if kind == "object":
        if not isinstance(value, dict):
            return False
        props = schema.get("properties", {})
        return all(k in value for k in schema.get("required", [])) and all(
            _matches(props[k], v) for k, v in value.items() if k in props)
    if kind == "array":
        return isinstance(value, list) and all(_matches(schema.get("items", {}), v) for v in value)
    if kind == "string":
        return isinstance(value, str)
    if kind == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if kind == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if kind == "boolean":
        return isinstance(value, bool)
    return True


def free_json(system: str, prompt: str, schema: dict) -> dict:
    """Ask the FreeLLMAPI router (OpenAI-compatible) for JSON matching `schema`."""
    url = (os.getenv("FREELLMAPI_URL") or FREE_URL_DEFAULT).rstrip("/")
    body = {
        "model": os.getenv("FREELLMAPI_MODEL") or "auto",
        "messages": [
            {"role": "system", "content": system + "\n\nReply with only one JSON object that "
             "matches this JSON Schema, with no other text:\n" + json.dumps(schema)},
            {"role": "user", "content": prompt}],
        "response_format": {"type": "json_schema",
                            "json_schema": {"name": "answer", "schema": schema, "strict": True}},
    }
    try:
        r = requests.post(f"{url}/chat/completions", json=body, timeout=180,
                          headers={"Authorization": f"Bearer {os.getenv('FREELLMAPI_KEY')}"})
    except requests.RequestException as e:
        raise LLMError(f"Could not reach FreeLLMAPI at {url}. Is the app running?") from e
    if r.status_code in (401, 403):
        raise LLMError("FreeLLMAPI rejected the key. Check FREELLMAPI_KEY.")
    if r.status_code != 200:
        raise LLMError(f"FreeLLMAPI error {r.status_code}: {r.text[:200]}")
    try:
        text = r.json()["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise LLMError("FreeLLMAPI returned an answer in an unexpected shape.") from e
    out = _parse_json(text)
    if not _matches(schema, out):
        raise LLMError("FreeLLMAPI answer was missing fields.")
    print(f"  (written by a free model via FreeLLMAPI: {r.headers.get('x-routed-via', 'auto')})")
    return out


def _client() -> anthropic.Anthropic:
    return anthropic.Anthropic(api_key=env("ANTHROPIC_API_KEY"))


def generate_json(system: str, prompt: str, schema: dict, effort: str = "high",
                  task: str | None = None) -> dict:
    """Ask Claude for an answer that must match `schema` (JSON Schema).

    If `task` is switched to FreeLLMAPI, try it first; if that fails, fall back to Claude when
    there is a Claude key, else raise.
    """
    if uses_free(task):
        try:
            return free_json(system, prompt, schema)
        except LLMError as e:
            if not env("ANTHROPIC_API_KEY", required=False):
                raise
            print(f"  FreeLLMAPI failed ({e}); using Claude instead")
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


def research_with_web(system: str, prompt: str, max_searches: int = 8) -> tuple[str, list[dict]]:
    """Let Claude search the web, then answer in prose.

    Returns (answer_text, sources) where sources are the pages the searches returned.
    """
    client = _client()
    tools = [{"type": "web_search_20260318", "name": "web_search", "max_uses": max_searches}]
    messages = [{"role": "user", "content": prompt}]
    container = None
    sources: dict[str, str] = {}
    try:
        for _ in range(6):  # first request + up to 5 resumes after pause_turn
            kwargs = dict(model=MODEL, max_tokens=16000, betas=["server-side-fallback-2026-07-01"],
                          fallbacks="default", thinking={"type": "adaptive"},
                          output_config={"effort": "high"}, system=system,
                          messages=messages, tools=tools)
            if container:
                kwargs["container"] = container
            msg = client.beta.messages.create(**kwargs)
            if getattr(msg, "container", None):
                container = msg.container.id
            for b in msg.content:
                if b.type == "web_search_tool_result" and isinstance(b.content, list):
                    for r in b.content:
                        sources.setdefault(r.url, r.title)
            if msg.stop_reason != "pause_turn":
                break
            messages.append({"role": "assistant", "content": msg.content})
    except anthropic.AuthenticationError as e:
        raise LLMError("Claude API key was rejected. Check ANTHROPIC_API_KEY.") from e
    except anthropic.RateLimitError as e:
        raise LLMError("Claude API rate limit hit after retries. Try again in a minute.") from e
    except anthropic.APIStatusError as e:
        raise LLMError(f"Claude API error {e.status_code}: {e.message}") from e
    except anthropic.APIConnectionError as e:
        raise LLMError("Could not reach the Claude API (network).") from e

    if msg.stop_reason == "pause_turn":
        raise LLMError("Fact-check still paused after 5 resumes.")
    if msg.stop_reason == "refusal":
        raise LLMError("Claude declined this request.")
    text = "\n".join(b.text for b in msg.content if b.type == "text").strip()
    if not text:
        raise LLMError("Fact-check returned no text.")
    return text, [{"url": u, "title": t} for u, t in sources.items()]
