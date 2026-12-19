"""Stage: visuals. Turns every '> VISUAL:' cue in the voiced timeline into a real file.

Per cue kind, tried in order until one works:
  any kind -> an AI clip in clips/ (see below), if you made one for that shot
  archival -> Wikimedia Commons -> AI image
  map      -> Wikimedia Commons ("map ...") -> AI map
  stock    -> Pexels video -> Pexels photo -> AI image
  ai       -> AI image
  clip     -> AI image until you make the clip by hand
  text     -> nothing to fetch (the assembly stage draws it)

AI clips are made outside the pipeline, with the tool in style.ai_clip (HappyWan in vidIQ):
  clips/CLIPS_TODO.md  shots worth a clip, the file name, length, shape and prompt for each
  clips/clips.csv      one row per clip: tool, plan, date, prompt, and whether you checked
                       that the tool's terms allow commercial use on that plan. A clip with no
                       complete row, or without commercial_use = yes, is not used.
  AI clips count as AI imagery for the upload's AI-content disclosure.

Writes in assets/:
  shots.json     every shot with start/end time, file and source (assembly reads this)
  licences.csv   licence and credit for every file
  credits.txt    credit lines to paste into the video description
  REVIEW.md      what to look at: AI fallbacks, missing shots, errors
Same cue text = same file (reused, not downloaded twice). A file already used for one cue
is not picked again for a different cue in the same video.
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import shutil
from pathlib import Path

from .. import sources, video
from ..config import Channel

EXT = {"image": ".jpg", "video": ".mp4"}
CLIP_EXTS = (".mp4", ".mov", ".webm")
CLIP_COLUMNS = ["file", "tool", "plan", "commercial_use", "made_on", "prompt", "notes"]
KEY_RE = re.compile(r"([0-9a-f]{12})$")


def shot_key(kind: str, query: str) -> str:
    return hashlib.sha256(f"{kind}|{query.strip().lower()}".encode()).hexdigest()[:12]


def clip_name(query: str, key: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", query.lower()).strip("-")[:40].rstrip("-")
    return f"{slug}-{key}.mp4" if slug else f"{key}.mp4"


def load_clips(clips: Path) -> tuple[dict[str, dict], list[str]]:
    """AI clips that are ready to use, by shot key, and the problems with the rest."""
    clips.mkdir(exist_ok=True)
    sheet = clips / "clips.csv"
    if not sheet.exists():
        with open(sheet, "w", newline="") as f:
            csv.writer(f).writerow(CLIP_COLUMNS)
    with open(sheet, newline="") as f:
        rows = {(r.get("file") or "").strip(): r for r in csv.DictReader(f)}
    ready, problems = {}, []
    for path in sorted(clips.iterdir()):
        if path.suffix.lower() not in CLIP_EXTS:
            continue
        m = KEY_RE.search(path.stem)
        row = rows.get(path.name)
        if not m:
            problems.append(f"{path.name}: name does not end in a shot code; use the name from CLIPS_TODO.md")
        elif not row:
            problems.append(f"{path.name}: no row in clips.csv, so it is not used")
        elif not all((row.get(c) or "").strip() for c in ("tool", "plan", "made_on")):
            problems.append(f"{path.name}: fill in tool, plan and made_on in clips.csv")
        elif (row.get("commercial_use") or "").strip().lower() != "yes":
            problems.append(f"{path.name}: commercial_use is not 'yes'; check the tool's terms for "
                            f"your plan, then write yes (not used until then)")
        else:
            ready[m.group(1)] = {"path": path, **{c: (row.get(c) or "").strip() for c in CLIP_COLUMNS}}
    return ready, problems


def split_beats(beats: list[dict]) -> list[dict]:
    """Each paragraph's time is shared evenly by its visual cues (at least one shot each)."""
    shots = []
    for i, b in enumerate(beats):
        cues = b.get("visuals") or [{"kind": "ai", "query": b["text"][:200], "on_screen": ""}]
        span = (b["end"] - b["start"]) / len(cues)
        for j, c in enumerate(cues):
            end = b["end"] if j == len(cues) - 1 else b["start"] + span * (j + 1)
            shots.append({"beat": i, "section": b.get("section", ""), "kind": c["kind"],
                          "query": c["query"], "on_screen": c.get("on_screen", ""),
                          "start": round(b["start"] + span * j, 3), "end": round(end, 3)})
    return shots


class Finder:
    def __init__(self, ch: Channel, assets: Path, clips: dict[str, dict] | None = None):
        self.style = ch.cfg["style"].get("ai_image_style", "")
        self.model = ch.cfg["style"].get("ai_image_model", "gpt-image-1")
        self.clip_tool = ch.cfg["style"].get("ai_clip") or {}
        self.assets = assets
        self.used_ids: set[str] = set()
        self.by_key: dict[str, dict] = {}
        self.errors: list[str] = []
        self.ai_count = 0
        self.clips = clips or {}
        self.clips_used: set[str] = set()

    def _first_unused(self, results: list[dict]) -> dict | None:
        for r in results:
            if r["id"] not in self.used_ids:
                return r
        return None

    def _save(self, key: str, found: dict, data: bytes) -> dict:
        path = self.assets / f"{key}{EXT[found['media_type']]}"
        path.write_bytes(data)
        self.used_ids.add(found["id"])
        return {**found, "file": path.name}

    def _try_search(self, key: str, search, query: str) -> dict | None:
        try:
            found = self._first_unused(search(query))
            if found:
                return self._save(key, found, sources.download(found["download_url"]))
        except Exception as e:  # one failing source must not stop the video
            self.errors.append(f"{search.__name__}('{query}'): {e}")
        return None

    def _ai(self, key: str, prompt: str) -> dict | None:
        full = f"{prompt}. {self.style}".strip()
        try:
            data = sources.ai_image(full, self.model)
        except Exception as e:
            self.errors.append(f"ai_image('{prompt[:60]}'): {e}")
            return None
        self.ai_count += 1
        found = {"source": "ai", "media_type": "image", "id": f"ai-{key}", "title": prompt[:120],
                 "download_url": "", "page_url": "", "author": f"AI ({self.model})",
                 "licence": "AI-generated", "licence_url": "", "attribution": "", "prompt": full}
        return self._save(key, found, data)

    def _clip(self, key: str) -> dict:
        c = self.clips[key]
        dest = self.assets / f"{key}{c['path'].suffix.lower()}"
        if not dest.exists() or dest.stat().st_size != c["path"].stat().st_size:
            shutil.copyfile(c["path"], dest)
        self.clips_used.add(key)
        self.used_ids.add(f"clip-{c['file']}")
        return {"source": "hand_clip", "media_type": "video", "id": f"clip-{c['file']}",
                "title": (c["prompt"] or c["file"])[:120], "download_url": "", "page_url": "",
                "author": f"AI ({c['tool']})",
                "licence": f"AI-generated with {c['tool']} ({c['plan']} plan, {c['made_on']}); "
                           f"commercial use checked",
                "licence_url": "", "attribution": "", "ai_generated": True, "file": dest.name,
                "tool": c["tool"], "plan": c["plan"], "made_on": c["made_on"], "prompt": c["prompt"]}

    def find(self, kind: str, query: str) -> dict | None:
        key = shot_key(kind, query)
        if key in self.by_key:
            return self.by_key[key]
        cached = self.assets / "_index.json"
        index = json.loads(cached.read_text()) if cached.exists() else {}
        if kind != "text" and key in self.clips:
            result = {**self._clip(key), "fell_back_to_ai": False}
            index[key] = result
            cached.write_text(json.dumps(index, indent=2, ensure_ascii=False))
            self.by_key[key] = result
            return result
        if (index.get(key) or {}).get("source") == "hand_clip":
            del index[key]       # its clips.csv row is gone or incomplete: find another picture
        existing = next(iter(self.assets.glob(f"{key}.*")), None) if kind != "text" else None
        if existing and key in index:
            self.used_ids.add(index[key]["id"])
            self.by_key[key] = index[key]
            return index[key]

        result = None
        if kind == "text":
            result = {"source": "none", "media_type": "text", "id": f"text-{key}", "file": None}
        elif kind == "archival":
            result = self._try_search(key, sources.commons_search, query) or self._ai(key, query)
        elif kind == "map":
            result = (self._try_search(key, sources.commons_search, f"map {query}")
                      or self._ai(key, f"Illustrated historical map of {query}, labelled regions"))
        elif kind == "stock":
            result = (self._try_search(key, sources.pexels_videos, query)
                      or self._try_search(key, sources.pexels_photos, query) or self._ai(key, query))
        else:            # ai, and clip until one is made by hand
            result = self._ai(key, query)
        if result:
            if kind != "text":
                result["fell_back_to_ai"] = result["source"] == "ai" and kind != "ai"
                index[key] = result
                cached.write_text(json.dumps(index, indent=2, ensure_ascii=False))
            self.by_key[key] = result
        return result


def attach(shots: list[dict], finder: Finder) -> list[dict]:
    for n, s in enumerate(shots):
        found = finder.find(s["kind"], s["query"])
        s["id"] = n
        s["asset"] = found
    return shots


def write_clips_todo(clips: Path, long_shots: list[dict], shorts: list[list[dict]], finder: Finder,
                     problems: list[str]) -> int:
    """List the shots worth an AI clip: 'clip' cues first, then shots that are AI stills."""
    todo, seen = [], set()
    short_ids = {id(x) for sh in shorts for x in sh}
    for s in long_shots + [x for sh in shorts for x in sh]:
        a = s.get("asset") or {}
        key = shot_key(s["kind"], s["query"])
        if s["kind"] == "text" or key in seen or a.get("source") == "hand_clip":
            continue
        if s["kind"] == "clip" or a.get("source") == "ai" or not a:
            seen.add(key)
            todo.append((s["kind"] != "clip", s, key, id(s) in short_ids))
    todo.sort(key=lambda t: t[0])
    ct = finder.clip_tool
    tool = ct.get("tool") or "your video tool"
    where = f"{tool} in {ct['service']}" if ct.get("service") else tool
    settings = ", ".join(x for x in (f"model {ct['model']}" if ct.get("model") else "",
                                     ct.get("resolution", "")) if x)
    out = ["# AI clips", "",
           f"Make these shots as moving footage with {where}" + (f" ({settings})." if settings else "."),
           "Claude can make them for you through vidIQ, or you can make them yourself. For each clip:", "",
           "1. Use the prompt, length and shape shown. The clip's own sound is removed at assembly.",
           "2. Save it in this folder with the exact file name shown.",
           f"3. Add a row to clips.csv: file, tool ({tool}), plan, commercial_use, made_on (YYYY-MM-DD), prompt.",
           *([f"   Terms: {ct['commercial_terms']} allow commercial use (monetised YouTube)."]
             if ct.get("commercial_terms") else
             ["   Check that the tool's terms allow commercial use (monetised YouTube) on your plan."]),
           "   Then watch the clip, and write commercial_use = yes only if it does not look like a",
           "   real person, show a logo or brand, or copy someone else's work. The video's",
           "   altered or synthetic content label is turned on at upload.",
           "4. Run the visuals stage again. Shots without a clip keep their current picture.", ""]
    if problems:
        out += ["## Clips not used yet", ""] + [f"- {p}" for p in problems] + [""]
    unmatched = sorted(c["file"] for k, c in finder.clips.items() if k not in finder.clips_used)
    if unmatched:
        out += ["## Clips that match no shot (the cue changed? save under the new name)", ""]
        out += [f"- {f}" for f in unmatched] + [""]
    if finder.clips_used:
        out += [f"Clips in use: {len(finder.clips_used)}", ""]
    if todo:
        cues = [t for t in todo if not t[0]]
        rate = ct.get("credits_per_10s")
        if cues and rate:
            secs = sum(clip_seconds(t[1]) for t in cues)
            out += [f"The {len(cues)} clip cue(s) come to {secs} seconds, about {round(secs * rate / 10)} "
                    f"{ct.get('service', '')} credits at {rate} per 10 seconds (check today's price "
                    "before making them). AI-still shots below are optional.".replace("  ", " "), ""]
        out += ["## Shots worth a clip", ""]
        for is_still, s, key, in_short in todo:
            why = "AI still now" if is_still else "clip cue"
            shape = "9:16" if in_short else "16:9"
            secs = clip_seconds(s)
            prompt = f"{s['query']}. {finder.style}".strip().rstrip(".") + f". Cinematic, {shape}, no text."
            out += [f"### {s['start']:.1f}s ({why}{', Short' if in_short else ''})",
                    f"- Save as: `{clip_name(s['query'], key)}`",
                    f"- Length: {secs} s · Shape: {shape}", f"- Prompt: {prompt}", ""]
    else:
        out += ["Nothing to make: every shot has a real image, footage or a clip.", ""]
    (clips / "CLIPS_TODO.md").write_text("\n".join(out))
    return len(todo)


def clip_seconds(s: dict) -> int:
    """Clip length to ask for: the shot's time rounded up, at least 4 and at most 15 seconds."""
    return max(4, min(15, math.ceil(s["end"] - s["start"])))


def write_reports(assets: Path, long_shots: list[dict], shorts: list[list[dict]], finder: Finder,
                  clip_problems: list[str] | None = None):
    all_assets = {s["asset"]["id"]: s["asset"] for s in long_shots + [x for sh in shorts for x in sh]
                  if s.get("asset") and s["asset"].get("file")}
    with open(assets / "licences.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "source", "title", "author", "licence", "licence_url", "page_url", "attribution"])
        for a in all_assets.values():
            w.writerow([a["file"], a["source"], a["title"], a["author"], a["licence"],
                        a["licence_url"], a["page_url"], a["attribution"]])
    credits = sorted({a["attribution"] for a in all_assets.values() if a["attribution"]})
    (assets / "credits.txt").write_text("Image and footage credits:\n" + "\n".join(credits) + "\n")

    missing = [s for s in long_shots if not s.get("asset")]
    fallbacks = [s for s in long_shots if (s.get("asset") or {}).get("fell_back_to_ai")]
    out = ["# Visuals review", "",
           f"- Shots: {len(long_shots)} (+ {sum(len(x) for x in shorts)} in Shorts)",
           f"- AI images made this run: {finder.ai_count}",
           f"- AI clips used: {len(finder.clips_used)} (see clips/CLIPS_TODO.md)",
           f"- Missing: {len(missing)}", f"- Fell back to AI: {len(fallbacks)}", ""]
    if missing:
        out += ["## Missing (fix the cue in script.md or add a file by hand)", ""]
        out += [f"- {s['start']:.1f}s {s['kind']}: {s['query']}" for s in missing] + [""]
    if fallbacks:
        out += ["## No real image found, AI used instead (check accuracy)", ""]
        out += [f"- {s['start']:.1f}s {s['kind']}: {s['query']}" for s in fallbacks] + [""]
    if clip_problems:
        out += ["## AI clips not used (fix clips/clips.csv)", ""]
        out += [f"- {p}" for p in clip_problems] + [""]
    if finder.errors:
        out += ["## Errors", ""] + [f"- {e}" for e in finder.errors] + [""]
    (assets / "REVIEW.md").write_text("\n".join(out))
    return missing


def run(channel: Channel, video_dir: Path, **_):
    tl_path = video_dir / "audio" / "timeline.json"
    if not tl_path.exists():
        raise SystemExit(f"{video_dir.name}: no audio/timeline.json yet. Run the voice stage first.")
    tl = json.loads(tl_path.read_text())
    assets = video_dir / "assets"
    assets.mkdir(exist_ok=True)
    clips_dir = video_dir / "clips"
    clips, clip_problems = load_clips(clips_dir)
    finder = Finder(channel, assets, clips)

    long_shots = attach(split_beats(tl["beats"]), finder)
    shorts = [attach(split_beats(sh["timeline"]), finder) for sh in tl.get("shorts", [])]
    (assets / "shots.json").write_text(json.dumps(
        {"long": long_shots, "shorts": shorts}, indent=2, ensure_ascii=False))
    missing = write_reports(assets, long_shots, shorts, finder, clip_problems)
    clip_todo = write_clips_todo(clips_dir, long_shots, shorts, finder, clip_problems)

    uses_ai = any((s.get("asset") or {}).get("source") == "ai" or (s.get("asset") or {}).get("ai_generated")
                  for s in long_shots + [x for sh in shorts for x in sh])
    if missing:
        m = video.read_meta(video_dir)
        m["ai_imagery_realistic"] = uses_ai
        video.write_meta(video_dir, m)
    else:
        video.set_status(video_dir, "visuals", ai_imagery_realistic=uses_ai)
    return {"shots": len(long_shots), "missing": len(missing), "ai_made": finder.ai_count,
            "errors": len(finder.errors), "clips_used": len(finder.clips_used),
            "clip_todo": clip_todo, "clip_problems": len(clip_problems)}
