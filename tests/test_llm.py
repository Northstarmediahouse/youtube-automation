"""FreeLLMAPI switch: which tasks may use it, JSON parsing, and falling back to Claude."""
import json

import pytest
import requests

from pipeline import llm

SCHEMA = {
    "type": "object",
    "properties": {"options": {"type": "array", "items": {
        "type": "object",
        "properties": {"text": {"type": "string"}, "accent_word": {"type": "string"}},
        "required": ["text", "accent_word"]}}},
    "required": ["options"],
}
GOOD = {"options": [{"text": "Gold Broke Cairo", "accent_word": "Gold"}]}


class Resp:
    def __init__(self, status=200, content="", headers=None):
        self.status_code = status
        self.headers = headers or {"x-routed-via": "groq/llama-x"}
        self._content = content
        self.text = content if isinstance(content, str) else ""

    def json(self):
        return {"choices": [{"message": {"content": self._content}}]}


@pytest.fixture
def free_on(monkeypatch):
    monkeypatch.setenv("FREELLMAPI_KEY", "freellmapi-test")
    monkeypatch.setenv("FREELLMAPI_TASKS", "thumbnail, metadata, script")
    monkeypatch.delenv("FREELLMAPI_URL", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)


def test_off_without_key(monkeypatch):
    monkeypatch.delenv("FREELLMAPI_KEY", raising=False)
    monkeypatch.setenv("FREELLMAPI_TASKS", "metadata")
    assert llm.free_tasks() == set()
    assert not llm.uses_free("metadata")


def test_only_allowed_tasks_switch(free_on):
    assert llm.free_tasks() == {"thumbnail", "metadata"}      # "script" is never free
    assert not llm.uses_free("script")
    assert not llm.uses_free(None)
    assert llm.can_write("metadata")
    assert not llm.can_write("script")                         # no Claude key in this test


def test_free_answer_used(free_on, monkeypatch):
    sent = {}

    def post(url, json, headers, timeout):
        sent.update(url=url, body=json, headers=headers)
        return Resp(content="```json\n" + __import__("json").dumps(GOOD) + "\n```")

    monkeypatch.setattr(llm.requests, "post", post)
    monkeypatch.setattr(llm, "_client", lambda: pytest.fail("Claude should not be called"))
    assert llm.generate_json("sys", "prompt", SCHEMA, task="thumbnail") == GOOD
    assert sent["url"] == "http://127.0.0.1:31415/v1/chat/completions"
    assert sent["headers"]["Authorization"] == "Bearer freellmapi-test"
    assert sent["body"]["model"] == "auto"
    assert "JSON Schema" in sent["body"]["messages"][0]["content"]


def test_json_inside_extra_text():
    assert llm._parse_json('Sure! Here it is: {"a": 1} Hope that helps.') == {"a": 1}
    with pytest.raises(llm.LLMError):
        llm._parse_json("no json here")


def test_schema_check():
    assert llm._matches(SCHEMA, GOOD)
    assert not llm._matches(SCHEMA, {"options": [{"text": "x"}]})          # missing accent_word
    assert not llm._matches(SCHEMA, {"options": "not a list"})


@pytest.mark.parametrize("post", [
    lambda *a, **k: (_ for _ in ()).throw(requests.ConnectionError("app closed")),
    lambda *a, **k: Resp(status=401),
    lambda *a, **k: Resp(content='{"options": [{"text": "x"}]}'),           # missing a field
])
def test_falls_back_to_claude(free_on, monkeypatch, post):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-test")
    monkeypatch.setattr(llm.requests, "post", post)
    claude = {"options": [{"text": "From Claude", "accent_word": "Claude"}]}

    class Stream:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

        def get_final_message(self):
            block = type("B", (), {"type": "text", "text": json.dumps(claude)})()
            return type("M", (), {"stop_reason": "end_turn", "content": [block]})()

    fake = type("C", (), {})()
    fake.beta = type("Beta", (), {})()
    fake.beta.messages = type("Msgs", (), {"stream": lambda self, **k: Stream()})()
    monkeypatch.setattr(llm, "_client", lambda: fake)
    assert llm.generate_json("sys", "prompt", SCHEMA, task="thumbnail") == claude


def test_no_claude_key_raises(free_on, monkeypatch):
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: Resp(status=500, content="down"))
    with pytest.raises(llm.LLMError, match="FreeLLMAPI error 500"):
        llm.generate_json("sys", "prompt", SCHEMA, task="metadata")


def test_untouched_tasks_stay_on_claude(free_on, monkeypatch):
    monkeypatch.setattr(llm.requests, "post", lambda *a, **k: pytest.fail("FreeLLMAPI used"))
    monkeypatch.setattr(llm, "_client", lambda: (_ for _ in ()).throw(llm.LLMError("claude")))
    with pytest.raises(llm.LLMError, match="claude"):
        llm.generate_json("sys", "prompt", SCHEMA)                          # no task: Claude
