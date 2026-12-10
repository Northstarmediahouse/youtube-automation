"""Text-to-speech providers. ElevenLabs is the main voice; OpenAI is the backup."""
from __future__ import annotations

import requests

from .config import env


class TTSError(RuntimeError):
    pass


def _key(name: str) -> str:
    # In the cloud environment a key can be a Network secret: the proxy fills in the header.
    return env(name, required=False) or "filled-in-by-network-secret"


def elevenlabs(text: str, voice_id: str, model: str = "eleven_multilingual_v2",
               settings: dict | None = None, previous_text: str = "", next_text: str = "") -> bytes:
    body = {
        "text": text,
        "model_id": model,
        "voice_settings": settings or {"stability": 0.5, "similarity_boost": 0.75,
                                       "style": 0.0, "use_speaker_boost": True},
    }
    # Neighbouring text keeps intonation natural across paragraph boundaries.
    if previous_text:
        body["previous_text"] = previous_text
    if next_text:
        body["next_text"] = next_text
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
                      params={"output_format": "mp3_44100_128"}, json=body,
                      headers={"xi-api-key": _key("ELEVENLABS_API_KEY")}, timeout=120)
    if r.status_code == 401:
        raise TTSError("ElevenLabs key missing or invalid (ELEVENLABS_API_KEY).")
    if r.status_code == 429:
        raise TTSError("ElevenLabs rate limit or character quota reached.")
    if not r.ok:
        raise TTSError(f"ElevenLabs error {r.status_code}: {r.text[:300]}")
    return r.content


def openai(text: str, voice: str = "onyx", model: str = "gpt-4o-mini-tts", instructions: str = "") -> bytes:
    body = {"model": model, "voice": voice, "input": text, "response_format": "mp3"}
    if instructions:
        body["instructions"] = instructions
    r = requests.post("https://api.openai.com/v1/audio/speech", json=body,
                      headers={"Authorization": f"Bearer {_key('OPENAI_API_KEY')}"}, timeout=120)
    if not r.ok:
        raise TTSError(f"OpenAI TTS error {r.status_code}: {r.text[:300]}")
    return r.content


def list_elevenlabs_voices() -> list[dict]:
    r = requests.get("https://api.elevenlabs.io/v1/voices",
                     headers={"xi-api-key": _key("ELEVENLABS_API_KEY")}, timeout=30)
    if not r.ok:
        raise TTSError(f"ElevenLabs error {r.status_code}: {r.text[:300]}")
    return [{"voice_id": v["voice_id"], "name": v["name"],
             "labels": v.get("labels", {}), "preview_url": v.get("preview_url")}
            for v in r.json().get("voices", [])]
