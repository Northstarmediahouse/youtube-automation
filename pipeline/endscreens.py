"""End screens and cards: the plan in each video.yaml, its times, and docs/END_SCREENS.md.

video.yaml holds:
  end_screen: {launch: "<channel> <N>", later: [{from: date, video: "<channel> <N>", why: ...}]}
  cards: [{anchor: words the narrator says, video: "<channel> <N>", teaser: <=30 chars, from: date}]

YouTube's API cannot set end screens or cards, so they are added by hand in Studio. A card or
end screen can only point to a public video, so docs/END_SCREENS.md lists each one on the day
it can be added.
"""
from __future__ import annotations

import json
import re
from datetime import date
from pathlib import Path

from . import video
from .config import ROOT, load_channel

WPM = 145
TEASER_MAX = 30
END_LAYOUT = ("Subscribe button (channel logo), Video: the one named below, "
              "Video: Best for viewer. Use the whole end screen, about 20 seconds.")


def norm(text: str) -> str:
    text = text.lower().replace("’", "'")
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text)).strip()


def resolve(ref: str) -> dict:
    """'<channel> <N>' -> title and publish date of that video (planned title if not written yet)."""
    chname, n = ref.rsplit(" ", 1)
    ch = load_channel(chname)
    d = video.find_video(ch, int(n))
    m = video.read_meta(d)
    return {"ref": ref, "title": m.get("title") or m.get("planned_title") or d.name,
            "publish_at": str(m.get("publish_at") or "")[:10], "dir": d}


def _srt_entries(srt: str) -> list[tuple[float, str]]:
    out = []
    for block in re.split(r"\n\s*\n", srt.strip()):
        lines = block.strip().splitlines()
        if len(lines) >= 3 and "-->" in lines[1]:
            h, m, s = lines[1].split("-->")[0].strip().replace(",", ".").split(":")
            out.append((int(h) * 3600 + int(m) * 60 + float(s), " ".join(lines[2:])))
    return out


def time_in_srt(srt: str, anchor: str) -> float | None:
    """When the narrator starts saying the anchor words, from the video's captions."""
    entries = _srt_entries(srt)
    joined, starts = "", []
    for t, text in entries:
        piece = norm(text)
        starts.append((len(joined), t))
        joined += piece + " "
    pos = joined.find(norm(anchor))
    if pos < 0:
        return None
    return max(t for at, t in starts if at <= pos)


def time_in_script(script: dict, anchor: str) -> float | None:
    """Estimate from the script's word count, before there is a render."""
    words = " ".join(b["narration"] for s in script["sections"] for b in s["beats"])
    text = norm(words)
    pos = text.find(norm(anchor))
    return None if pos < 0 else len(text[:pos].split()) / WPM * 60


def stamp(sec: float) -> str:
    return f"{int(sec) // 60}:{int(sec) % 60:02d}"


def card_rows(video_dir: Path, meta: dict) -> list[dict]:
    srt = video_dir / "render" / "final.srt"
    sj = video_dir / "script.json"
    rows = []
    for c in meta.get("cards") or []:
        t, how = None, "estimated"
        if srt.exists():
            t, how = time_in_srt(srt.read_text(), c["anchor"]), "from the captions"
        if t is None and sj.exists():
            t, how = time_in_script(json.loads(sj.read_text()), c["anchor"]), "estimated"
        target = resolve(c["video"])
        rows.append(dict(c, time=t, how=how, target=target, live=c.get("from") or target["publish_at"]))
    return rows


def studio_section(video_dir: Path, meta: dict) -> list[str]:
    """Lines for STUDIO.md: what to add when the video is uploaded."""
    es, rows = meta.get("end_screen"), card_rows(video_dir, meta)
    if not es and not rows:
        return []
    out = ["## End screen and cards", "",
           "Add in Studio → the video → Editor (YouTube's API cannot set these).", ""]
    own, today = str(meta.get("publish_at") or "")[:10], date.today().isoformat()

    def when_note(target_day: str) -> str:
        day = max(own, target_day)
        return f" Add on {day}, once both videos are public." if day > today else ""
    if es:
        t = resolve(es["launch"])
        out += [f"- **End screen:** {END_LAYOUT}",
                f"  Video element: **{t['title']}**.{when_note(t['publish_at'])}"]
        for later in es.get("later") or []:
            lt = resolve(later["video"])
            out.append(f"  On {later['from']}: change it to **{lt['title']}** ({later.get('why', '')}).")
    for r in rows:
        when = stamp(r["time"]) if r["time"] is not None else "find the moment"
        out.append(f"- **Card at {when}** ({r['how']}, when the narrator says \"{r['anchor']}\"): "
                   f"video **{r['target']['title']}**, teaser \"{r['teaser']}\".{when_note(r['live'])}")
    return out + [""]


def problems(meta: dict) -> list[str]:
    out = []
    cards = meta.get("cards") or []
    if len(cards) > 5:
        out.append("YouTube allows at most 5 cards")
    for c in cards:
        if len(c.get("teaser", "")) > TEASER_MAX:
            out.append(f"card teaser over {TEASER_MAX} characters: {c['teaser']}")
    return out


def write_doc(channels: list[str]) -> Path:
    """docs/END_SCREENS.md: every end screen and card, on the day it can be added."""
    todo, per_video = [], []
    for chname in channels:
        ch = load_channel(chname)
        per_video += [f"## {ch.cfg.get('name')}", ""]
        for d in sorted((ch.dir / "videos").iterdir()):
            if not (d / "video.yaml").exists():
                continue
            m = video.read_meta(d)
            if not (m.get("end_screen") or m.get("cards")):
                continue
            title, pub = m.get("title") or d.name, str(m.get("publish_at") or "")[:10]
            per_video += [f"### {title} (goes live {pub})" if pub else f"### {title} (no publish date yet: not on the to-do list)", ""]
            add = todo.append if pub else (lambda item: None)   # an undated video can't be scheduled yet
            es = m.get("end_screen")
            if es:
                t = resolve(es["launch"])
                day = max(pub, t["publish_at"])
                add((day, f"**{title}**: add the end screen, video element **{t['title']}**"))
                per_video.append(f"- {day}: end screen → **{t['title']}**")
                for later in es.get("later") or []:
                    lt = resolve(later["video"])
                    add((later["from"], f"**{title}**: change the end screen video to **{lt['title']}**"))
                    per_video.append(f"- {later['from']}: end screen → **{lt['title']}** ({later.get('why', '')})")
            for r in card_rows(d, m):
                when = stamp(r["time"]) if r["time"] is not None else "?"
                day = max(pub, r["live"])
                add((day, f"**{title}**: card at about {when} → **{r['target']['title']}**, "
                                  f"teaser \"{r['teaser']}\""))
                per_video.append(f"- {day}: card at about {when} (\"{r['anchor']}\") → "
                                 f"**{r['target']['title']}**, teaser \"{r['teaser']}\"")
            per_video.append("")
    today = date.today().isoformat()
    lines = ["# End screens and cards", "",
             "Generated by `python -m pipeline endscreens` from `end_screen` and `cards` in each "
             "video.yaml. YouTube's API cannot set them, so they are added by hand in Studio "
             "(the video → Editor). An end screen or card can only point to a public video, and the "
             "launch videos are all scheduled before any goes live, so each one is added on the day "
             "its target is public.", "",
             f"**Every end screen:** {END_LAYOUT} Long videos end with a 20-second brand-colour hold "
             "so nothing important is covered.", "",
             "**Card times** are estimates from the script until the video is rendered; "
             "`upload/STUDIO.md` then gives exact times from the captions. Cards appear as a small "
             "teaser at the top right, so they sit at the moment the narrator mentions the related story.", "",
             "## To do, by date", ""]
    for day, text in sorted(todo):
        lines.append(f"- [ ] {day}{' (past)' if day < today else ''}: {text}")
    lines += ["", "## By video", ""] + per_video
    out = ROOT / "docs" / "END_SCREENS.md"
    out.write_text("\n".join(lines).rstrip() + "\n")
    return out
