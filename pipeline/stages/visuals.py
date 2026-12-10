"""Stage: visuals. Turns every '> VISUAL:' cue in the voiced timeline into a real file.

Per cue kind, tried in order until one works:
  archival -> Wikimedia Commons -> AI image
  map      -> Wikimedia Commons ("map ...") -> AI map
  stock    -> Pexels video -> Pexels photo -> AI image
  ai       -> AI image
  text     -> nothing to fetch (the assembly stage draws it)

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
from pathlib import Path

from .. import sources, video
from ..config import Channel

EXT = {"image": ".jpg", "video": ".mp4"}


def shot_key(kind: str, query: str) -> str:
    return hashlib.sha256(f"{kind}|{query.strip().lower()}".encode()).hexdigest()[:12]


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
    def __init__(self, ch: Channel, assets: Path):
        self.style = ch.cfg["style"].get("ai_image_style", "")
        self.model = ch.cfg["style"].get("ai_image_model", "gpt-image-1")
        self.assets = assets
        self.used_ids: set[str] = set()
        self.by_key: dict[str, dict] = {}
        self.errors: list[str] = []
        self.ai_count = 0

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

    def find(self, kind: str, query: str) -> dict | None:
        key = shot_key(kind, query)
        if key in self.by_key:
            return self.by_key[key]
        existing = next(iter(self.assets.glob(f"{key}.*")), None) if kind != "text" else None
        cached = self.assets / "_index.json"
        index = json.loads(cached.read_text()) if cached.exists() else {}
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
        else:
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


def write_reports(assets: Path, long_shots: list[dict], shorts: list[list[dict]], finder: Finder):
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
           f"- Missing: {len(missing)}", f"- Fell back to AI: {len(fallbacks)}", ""]
    if missing:
        out += ["## Missing (fix the cue in script.md or add a file by hand)", ""]
        out += [f"- {s['start']:.1f}s {s['kind']}: {s['query']}" for s in missing] + [""]
    if fallbacks:
        out += ["## No real image found, AI used instead (check accuracy)", ""]
        out += [f"- {s['start']:.1f}s {s['kind']}: {s['query']}" for s in fallbacks] + [""]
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
    finder = Finder(channel, assets)

    long_shots = attach(split_beats(tl["beats"]), finder)
    shorts = [attach(split_beats(sh["timeline"]), finder) for sh in tl.get("shorts", [])]
    (assets / "shots.json").write_text(json.dumps(
        {"long": long_shots, "shorts": shorts}, indent=2, ensure_ascii=False))
    missing = write_reports(assets, long_shots, shorts, finder)

    uses_ai = any((s.get("asset") or {}).get("source") == "ai" for s in long_shots)
    if missing:
        m = video.read_meta(video_dir)
        m["ai_imagery_realistic"] = uses_ai
        video.write_meta(video_dir, m)
    else:
        video.set_status(video_dir, "visuals", ai_imagery_realistic=uses_ai)
    return {"shots": len(long_shots), "missing": len(missing), "ai_made": finder.ai_count,
            "errors": len(finder.errors)}
