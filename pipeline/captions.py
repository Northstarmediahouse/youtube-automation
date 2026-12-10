"""Captions from the narration audio (faster-whisper word timings).

Writes an .srt (to upload to YouTube, which helps search) and an .ass file (styled
captions burned into the video).
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import numpy as np

_MODEL = None


def _load_audio_16k(path: Path) -> np.ndarray:
    # Decode with ffmpeg ourselves: the PyAV build here is too old for faster-whisper's reader.
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1",
                          "-ar", "16000", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768.0


def transcribe(path: Path, hint: str = "") -> list[dict]:
    """Word timings: [{"word", "start", "end"}]. `hint` biases spelling of names."""
    global _MODEL
    from faster_whisper import WhisperModel
    if _MODEL is None:
        _MODEL = WhisperModel("small", device="cpu", compute_type="int8")
    segments, _ = _MODEL.transcribe(_load_audio_16k(path), language="en", word_timestamps=True,
                                    initial_prompt=hint[:800] or None, vad_filter=False)
    return [{"word": w.word.strip(), "start": w.start, "end": w.end}
            for s in segments for w in (s.words or []) if w.word.strip()]


def names_hint(texts: list[str]) -> str:
    """Capitalised words from the script, so Whisper spells names the way we do."""
    names = re.findall(r"\b[A-Z][a-zA-Z'\-]{2,}\b", " ".join(texts))
    return ", ".join(dict.fromkeys(names))


def lines(words: list[dict], max_words: int = 6, max_gap: float = 0.6) -> list[dict]:
    """Group words into short caption lines; break at sentence ends and pauses."""
    out, cur = [], []
    for w in words:
        if cur and (len(cur) >= max_words or w["start"] - cur[-1]["end"] > max_gap):
            out.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.!?]$", w["word"]):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return [{"text": " ".join(x["word"] for x in g), "start": g[0]["start"], "end": g[-1]["end"]} for g in out]


def _ts(t: float, sep: str) -> str:
    h, rem = divmod(max(t, 0), 3600)
    m, s = divmod(rem, 60)
    if sep == ",":
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}"
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def write_srt(caps: list[dict], path: Path) -> None:
    path.write_text("\n".join(f"{i}\n{_ts(c['start'], ',')} --> {_ts(c['end'], ',')}\n{c['text']}\n"
                              for i, c in enumerate(caps, 1)))


def write_ass(caps: list[dict], path: Path, w: int, h: int, font: str, accent: str, vertical: bool) -> None:
    size = 78 if vertical else 58
    margin_v = int(h * (0.30 if vertical else 0.07))
    a = accent.lstrip("#")
    accent_bgr = f"&H00{a[4:6]}{a[2:4]}{a[0:2]}"
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {w}
PlayResY: {h}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{font},{size},&H00FFFFFF,{accent_bgr},&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,{5 if vertical else 4},1,2,80,80,{margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    body = "".join(
        f"Dialogue: 0,{_ts(c['start'], '.')},{_ts(c['end'] + 0.05, '.')},Cap,,0,0,0,,"
        f"{c['text'].replace('{', '(').replace('}', ')')}\n" for c in caps)
    path.write_text(head + body)
