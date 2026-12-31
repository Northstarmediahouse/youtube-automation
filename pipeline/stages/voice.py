"""Stage: voice. Reads the human-approved script.md and turns it into narration audio.

Writes in the video folder:
  audio/narration.wav       the long-form voiceover, paragraphs joined with natural pauses
  audio/short_N.wav         one voiceover per Short
  audio/timeline.json       when each paragraph starts and ends, with its visual cues
  audio/beats/<hash>.*      one cached clip per paragraph (unchanged paragraphs are reused,
                            so re-voicing after an edit only pays for what changed)
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import yaml

from .. import audio, tts, video
from ..config import Channel
from .script import parse_markdown


def pronunciations(ch: Channel) -> dict[str, str]:
    p = ch.dir / "prompts" / "pronunciations.yaml"
    return (yaml.safe_load(p.read_text()) or {}) if p.exists() else {}


def spoken(text: str, prons: dict[str, str]) -> str:
    for word, say in sorted(prons.items(), key=lambda kv: -len(kv[0])):
        text = re.sub(rf"\b{re.escape(word)}\b", say, text)
    return text


_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
         "sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def years_in_words(text: str) -> str:
    """Kokoro reads 1957 as "nineteen hundred fifty-seven" and 1970s as "seventy z", so spell years out."""
    def two(n: int) -> str:
        return _ONES[n] if n < 20 else _TENS[n // 10] + (f"-{_ONES[n % 10]}" if n % 10 else "")

    def year(m: re.Match) -> str:
        hi, lo, s = int(m[1]), int(m[2]), m[3]
        if hi == 20 and lo < 10:
            return "two thousands" if s and not lo else m[0]   # it already says "two thousand eight"
        out = f"{two(hi)} " + ("hundred" if lo == 0 else f"oh {two(lo)}" if lo < 10 else two(lo))
        return (out[:-1] + "ies" if out.endswith("y") else out + "s") if s else out
    # shortcut: any bare 1100-2099 counts as a year, write quantities with a comma (1,500)
    return re.sub(r"(?<![\d,.$£€-])\b(1[1-9]|20)(\d\d)(s?)\b(?![,.]\d|%)", year, text)


class Voice:
    """One locked voice for a channel. Never mixes providers inside one video."""

    def __init__(self, ch: Channel, provider: str | None = None):
        v = ch.cfg["voice"]
        self.provider = provider or v["provider"]
        self.ext, self.free = "mp3", False
        if self.provider == "kokoro":
            k = {"voice": "am_michael", "speed": 1.0, "lang": "en-us", **(v.get("kokoro") or {})}
            self.voice, self.model, self.settings = k["voice"], "kokoro-v1.0", {"speed": k["speed"],
                                                                                 "lang": k["lang"]}
            self.ext, self.free = "wav", True
        elif self.provider == "vidiq":   # same ElevenLabs voice id, made through vidIQ by Claude
            self.voice, self.model, self.settings = v["voice_id"], "vidiq", None
        elif self.provider == "elevenlabs":
            if v.get("voice_id") in (None, "TBD"):
                raise SystemExit("No voice chosen yet: set voice.voice_id in channel.yaml "
                                 "(try: python -m pipeline voice-samples <channel> <voice_id> ...)")
            self.voice, self.model, self.settings = v["voice_id"], v.get("model"), v.get("settings")
        else:
            self.voice, self.model, self.settings = v["backup"]["voice"], "gpt-4o-mini-tts", None
        self.instructions = f"Narrate a documentary. Tone: {ch.cfg['style']['tone']}"

    def key(self, text: str) -> str:
        raw = json.dumps([self.provider, self.voice, self.model, self.settings, text], sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def synth(self, text: str, prev: str = "", nxt: str = "") -> bytes:
        if self.provider == "kokoro":
            return tts.kokoro(text, self.voice, self.settings["speed"], self.settings["lang"])
        if self.provider == "elevenlabs":
            return tts.elevenlabs(text, self.voice, self.model, self.settings, prev, nxt)
        if self.provider == "vidiq":
            raise tts.TTSError("a vidIQ line is missing: run the voice stage again to list it")
        return tts.openai(text, self.voice, self.model, self.instructions)


def render_beats(voice: Voice, texts: list[str], cache: Path) -> tuple[list[Path], int]:
    """Voice each paragraph (or reuse its cached clip). Returns wav paths and chars billed
    (always 0 for a free voice)."""
    cache.mkdir(parents=True, exist_ok=True)
    wavs, billed = [], 0
    for i, text in enumerate(texts):
        k = voice.key(text)
        wav = cache / f"{k}.wav"
        if not wav.exists():
            raw = cache / f"{k}.raw.{voice.ext}"
            if raw.exists():   # made outside the pipeline (vidIQ)
                audio.to_wav(raw, wav)
                billed += 0 if voice.free else len(text)
                wavs.append(wav)
                continue
            prev = texts[i - 1] if i else ""
            nxt = texts[i + 1] if i + 1 < len(texts) else ""
            raw.write_bytes(voice.synth(text, prev, nxt))
            audio.to_wav(raw, wav)   # same sample rate and format whichever voice made it
            if not voice.free:
                billed += len(text)
        wavs.append(wav)
    return wavs, billed


def assemble_track(groups: list[list[dict]], wavs: list[Path], out: Path,
                   pause_beat: float, pause_section: float) -> list[dict]:
    """Join clips: short pause between paragraphs, longer between sections. Returns timeline."""
    tmp = out.parent / "_pauses"
    tmp.mkdir(exist_ok=True)
    p_beat, p_sec = tmp / "beat.wav", tmp / "section.wav"
    audio.silence(pause_beat, p_beat)
    audio.silence(pause_section, p_sec)

    parts, timeline, t, i = [], [], 0.0, 0
    for g, group in enumerate(groups):
        for b, beat in enumerate(group):
            if parts:
                gap = p_sec if b == 0 else p_beat
                parts.append(gap)
                t += pause_section if b == 0 else pause_beat
            d = audio.duration(wavs[i])
            timeline.append({**beat, "start": round(t, 3), "end": round(t + d, 3)})
            parts.append(wavs[i])
            t += d
            i += 1
    audio.concat_wavs(parts, out)
    return timeline


def run(channel: Channel, video_dir: Path, provider: str | None = None, **_):
    meta = video.read_meta(video_dir)
    if not meta.get("reviewed_by"):
        raise SystemExit(f"{video_dir.name}: script not approved yet. Review script.md, then run "
                         f"`python -m pipeline approve {channel.id} <NNN> <your-name>`.")
    script = parse_markdown((video_dir / "script.md").read_text())
    voice = Voice(channel, provider)
    prons = pronunciations(channel)
    vcfg = channel.cfg["voice"]
    out_dir = video_dir / "audio"
    out_dir.mkdir(exist_ok=True)
    total_billed = 0
    if voice.provider == "vidiq":
        texts = [spoken(b["narration"], prons) for s in script["sections"] + script["shorts"]
                 for b in s["beats"]]
        todo = [{"file": f"beats/{voice.key(t)}.raw.mp3", "text": t} for t in dict.fromkeys(texts)
                if not (out_dir / "beats" / f"{voice.key(t)}.wav").exists()
                and not (out_dir / "beats" / f"{voice.key(t)}.raw.mp3").exists()]
        if todo:
            (out_dir / "beats").mkdir(exist_ok=True)
            (out_dir / "vidiq_lines.json").write_text(json.dumps(
                {"voice_id": voice.voice, "lines": todo}, indent=2, ensure_ascii=False))
            raise SystemExit(f"{len(todo)} lines ({sum(len(x['text']) for x in todo):,} characters) "
                             f"need making in vidIQ: see {out_dir / 'vidiq_lines.json'}. "
                             "Save each line's MP3 at its 'file' path, then run this again.")

    def voice_groups(groups_src, out_path):
        nonlocal total_billed
        groups = [[{"section": s["name"], "text": b["narration"], "visuals": b["visuals"]}
                   for b in s["beats"]] for s in groups_src]
        flat = [b for g in groups for b in g]
        lines = [spoken(b["text"], prons) for b in flat]
        if voice.provider == "kokoro":
            lines = [years_in_words(t) for t in lines]
        wavs, billed = render_beats(voice, lines, out_dir / "beats")
        total_billed += billed
        return assemble_track(groups, wavs, out_path, vcfg.get("pause_between_paragraphs", 0.35),
                              vcfg.get("pause_between_sections", 0.8))

    timeline = voice_groups(script["sections"], out_dir / "narration.wav")
    shorts = []
    for n, sh in enumerate(script["shorts"], 1):
        tl = voice_groups([{"name": sh["title"], "beats": sh["beats"]}], out_dir / f"short_{n}.wav")
        shorts.append({"title": sh["title"], "file": f"short_{n}.wav", "timeline": tl})

    length = timeline[-1]["end"] if timeline else 0
    (out_dir / "timeline.json").write_text(json.dumps(
        {"title": script["title"], "voice": {"provider": voice.provider, "voice": voice.voice},
         "duration": length, "beats": timeline, "shorts": shorts}, indent=2, ensure_ascii=False))
    video.set_status(video_dir, "voiced", duration_seconds=round(length, 1),
                     voice_provider=voice.provider)
    return {"duration": length, "chars_billed": total_billed, "shorts": len(shorts)}


def samples(channel: Channel, voice_ids: list[str], text: str | None = None,
            provider: str = "elevenlabs") -> list[Path]:
    """Render the same passage in several voices so you can compare them by ear.
    provider "kokoro" uses free Kokoro voices (e.g. am_michael, bm_george) instead."""
    text = text or (f"{channel.cfg.get('name')}. In 1324, a king left his capital with "
                    "sixty thousand people, and so much gold that a city's economy would feel it "
                    "for a decade. But the gold is not the strangest part of this story.")
    out = channel.dir / "brand" / "voice_samples"
    out.mkdir(parents=True, exist_ok=True)
    made = []
    for vid in voice_ids:
        if provider == "kokoro":
            k = channel.cfg["voice"].get("kokoro") or {}
            p = out / f"kokoro_{vid}.wav"
            p.write_bytes(tts.kokoro(text, vid, k.get("speed", 1.0), k.get("lang", "en-us")))
            made.append(p)
            continue
        p = out / f"{vid}.mp3"
        p.write_bytes(tts.elevenlabs(text, vid, channel.cfg["voice"].get("model", "eleven_multilingual_v2"),
                                     channel.cfg["voice"].get("settings")))
        made.append(p)
    return made
