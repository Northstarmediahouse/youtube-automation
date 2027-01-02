"""Text-to-speech providers. ElevenLabs is the main voice; OpenAI is the backup;
Kokoro is the free one (open source, runs on your own computer, no key, no GPU needed)."""
from __future__ import annotations

import io
import os
import wave
from pathlib import Path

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


# --- Kokoro: free, open-source voice (model Apache 2.0, kokoro-onnx MIT) ------------------
KOKORO_RELEASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
KOKORO_MODELS = ("kokoro-v1.0.int8.onnx", "kokoro-v1.0.onnx")   # small (~90 MB) first, then full
KOKORO_VOICES = "voices-v1.0.bin"
_kokoro = None


def kokoro_dir() -> Path:
    return Path(os.environ.get("KOKORO_MODEL_DIR") or Path.home() / ".cache" / "kokoro")


def kokoro_files() -> tuple[Path, Path] | None:
    """(model, voices) if downloaded, else None."""
    d = kokoro_dir()
    voices = d / KOKORO_VOICES
    for name in KOKORO_MODELS:
        if (d / name).exists() and voices.exists():
            return d / name, voices
    return None


def kokoro_download() -> list[Path]:
    """Fetch the small model and the voices file (about 120 MB, once)."""
    d = kokoro_dir()
    d.mkdir(parents=True, exist_ok=True)
    got = []
    for name in (KOKORO_MODELS[0], KOKORO_VOICES):
        dst = d / name
        if not dst.exists():
            with requests.get(f"{KOKORO_RELEASE}/{name}", stream=True, timeout=60) as r:
                if not r.ok:
                    raise TTSError(f"Kokoro download failed ({r.status_code}) for {name}")
                tmp = dst.with_suffix(dst.suffix + ".part")
                with open(tmp, "wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                tmp.rename(dst)
        got.append(dst)
    return got


def _kokoro_engine():
    global _kokoro
    if _kokoro is None:
        try:
            from kokoro_onnx import Kokoro
        except ImportError:
            raise TTSError("Kokoro isn't installed. Run: pip install kokoro-onnx") from None
        files = kokoro_files()
        if not files:
            raise TTSError("Kokoro model not downloaded yet. Run: python -m pipeline kokoro-setup")
        _kokoro = Kokoro(str(files[0]), str(files[1]))
    return _kokoro


def kokoro_voices() -> list[str]:
    return sorted(_kokoro_engine().get_voices())


# Words Kokoro stresses wrongly whatever the spelling: its own sounds -> the right ones.
KOKORO_SOUNDS = {"ɛnɹˈɑːn": "ˈɛnɹɑːn",        # Enron: EN-rahn, not en-RAHN
                 "ˈɔːɡʌstəs": "ɔːɡˈʌstəs"}    # Augustus: aw-GUS-tus


def kokoro(text: str, voice: str = "am_michael", speed: float = 1.0, lang: str = "en-us") -> bytes:
    """Speak text with Kokoro on this computer. Returns WAV bytes. Free: nothing is billed."""
    engine = _kokoro_engine()
    if voice not in engine.get_voices():
        raise TTSError(f"Unknown Kokoro voice '{voice}'. Try: python -m pipeline voices --provider kokoro")
    sounds = engine.tokenizer.phonemize(text, lang)
    fixed = sounds
    for wrong, right in KOKORO_SOUNDS.items():
        fixed = fixed.replace(wrong, right)
    samples, rate = engine.create(fixed if fixed != sounds else text, voice=voice, speed=speed, lang=lang,
                                  is_phonemes=fixed != sounds)
    pcm = (samples.clip(-1, 1) * 32767).astype("<i2").tobytes()
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)
    return buf.getvalue()
