"""One folder per video, with a status lifecycle.

videos/NNN-slug/
  video.yaml     status, title, topic, schedule, sources
  script.md      narration script (human-approved before voicing)
  audio/         voiceover + mixed audio      (git-ignored)
  assets/        images/clips + licences.csv  (git-ignored)
  render/        final mp4, shorts, captions  (git-ignored)
  thumbnail.png
"""
from __future__ import annotations

import re
from datetime import date
from pathlib import Path

import yaml

from .config import Channel

# Order matters. "approved" is the human review gate required by YouTube's
# inauthentic-content policy: nothing gets voiced until a person signs off.
STATUSES = [
    "idea", "scripted", "approved", "voiced", "visuals",
    "rendered", "thumbnail", "scheduled", "published",
]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def list_videos(ch: Channel) -> list[Path]:
    return sorted(p for p in ch.videos_dir.iterdir() if (p / "video.yaml").exists())


def create_video(ch: Channel, topic: str) -> Path:
    # next after the highest number, so a deleted folder's number is never reused
    n = max((int(p.name[:3]) for p in ch.videos_dir.iterdir() if p.name[:3].isdigit()), default=0) + 1
    d = ch.videos_dir / f"{n:03d}-{slugify(topic)}"
    for sub in ("audio", "assets", "render"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    meta = {
        "topic": topic,
        "status": "idea",
        "created": date.today().isoformat(),
        "title": None,
        "title_options": [],
        "hook": None,
        "publish_at": None,
        "youtube_id": None,
        "sources": [],
        "ai_imagery_realistic": False,
        "reviewed_by": None,
    }
    write_meta(d, meta)
    return d


def find_video(ch: Channel, number) -> Path:
    match = [d for d in list_videos(ch) if d.name.startswith(f"{int(number):03d}-")]
    if not match:
        raise SystemExit(f"No video {number} in {ch.id}. See: python -m pipeline list {ch.id}")
    return match[0]


def read_meta(d: Path) -> dict:
    return yaml.safe_load((d / "video.yaml").read_text())


def write_meta(d: Path, meta: dict) -> None:
    (d / "video.yaml").write_text(yaml.safe_dump(meta, sort_keys=False, allow_unicode=True))


def set_status(d: Path, status: str, **extra) -> dict:
    if status not in STATUSES:
        raise ValueError(f"Bad status {status}")
    meta = read_meta(d)
    if STATUSES.index(status) > STATUSES.index("approved") and not meta.get("reviewed_by"):
        raise SystemExit(f"{d.name}: script not approved by a human yet. Run `approve` first.")
    meta.update(status=status, **extra)
    write_meta(d, meta)
    return meta
