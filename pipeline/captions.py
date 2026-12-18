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


def _norm(w: str) -> str:
    return re.sub(r"[^a-z0-9]", "", w.lower())


def _spread(tokens: list[str], start: float, end: float) -> list[dict]:
    """Give tokens times across [start, end], in proportion to their length."""
    end = max(end, start + 0.05 * len(tokens))
    weights = [max(len(t), 1) for t in tokens]
    total, t, out = sum(weights), start, []
    for tok, wt in zip(tokens, weights):
        d = (end - start) * wt / total
        out.append({"word": tok, "start": t, "end": t + d})
        t += d
    return out


def align_to_script(words: list[dict], texts: list[str]) -> list[dict]:
    """Caption words come from the script; Whisper supplies only the timing.

    Whisper mishears names (Torit -> "Torret", Khartoum -> "Cartoon"), splits numbers
    ("98 .83 %") and sometimes skips a phrase. The script is what the narrator read, so we
    align Whisper's words to the script's words and show the script's spelling. Script words
    Whisper missed get times spread across the gap where they belong.
    """
    from difflib import SequenceMatcher
    script = re.findall(r"\S+", " ".join(texts))
    if not words or not script:
        return words
    a, b = [_norm(w["word"]) for w in words], [_norm(t) for t in script]
    out: list[dict] = []
    for op, i1, i2, j1, j2 in SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        toks = script[j1:j2]
        if op == "equal":
            out += [{"word": t, "start": w["start"], "end": w["end"]} for t, w in zip(toks, words[i1:i2])]
        elif op == "replace":
            out += _spread(toks, words[i1]["start"], words[i2 - 1]["end"])
        elif op == "insert":
            start = out[-1]["end"] if out else words[0]["start"]
            end = words[i1]["start"] if i1 < len(words) else start + 0.35 * len(toks)
            out += _spread(toks, start, end)
        # "delete": words Whisper heard that are not in the script are dropped
    for prev, cur in zip(out, out[1:]):  # keep times in order where Whisper's overlap
        cur["start"] = max(cur["start"], prev["start"])
        cur["end"] = max(cur["end"], cur["start"])
    return out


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
    size = 84 if vertical else 64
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
    # A line stays up to 0.05 s past its last word, but never past the next line's start:
    # two lines on screen at once stack on top of each other.
    ends = [min(c["end"] + 0.05, nxt["start"]) for c, nxt in zip(caps, caps[1:])]
    ends += [c["end"] + 0.05 for c in caps[-1:]]
    body = "".join(
        f"Dialogue: 0,{_ts(c['start'], '.')},{_ts(e, '.')},Cap,,0,0,0,,"
        f"{c['text'].replace('{', '(').replace('}', ')')}\n" for c, e in zip(caps, ends))
    path.write_text(head + body)
