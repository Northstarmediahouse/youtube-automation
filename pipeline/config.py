"""Loads channel configs and API keys."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

CHANNEL_DIRS = {
    "african-history": ROOT / "channel-1-african-history",
    "business-money-docs": ROOT / "channel-2-business-money-docs",
}

# Which stage needs which key. Used by `doctor` to say what is ready.
REQUIRED_KEYS = {
    "ANTHROPIC_API_KEY": ["research", "script"],
    "ELEVENLABS_API_KEY": ["voice"],
    "OPENAI_API_KEY": ["visuals (AI images)", "voice (backup)"],
    "PEXELS_API_KEY": ["visuals (stock)"],
    "YOUTUBE_API_KEY": ["research"],
}


@dataclass
class Channel:
    id: str
    dir: Path
    cfg: dict

    @property
    def videos_dir(self) -> Path:
        return self.dir / "videos"


def load_channel(channel_id: str) -> Channel:
    if channel_id not in CHANNEL_DIRS:
        raise SystemExit(f"Unknown channel '{channel_id}'. Choose: {', '.join(CHANNEL_DIRS)}")
    d = CHANNEL_DIRS[channel_id]
    cfg = yaml.safe_load((d / "channel.yaml").read_text())
    return Channel(id=channel_id, dir=d, cfg=cfg)


def all_channels() -> list[Channel]:
    return [load_channel(c) for c in CHANNEL_DIRS]


def env(name: str, required: bool = True) -> str | None:
    val = os.getenv(name) or None
    if required and not val:
        raise SystemExit(f"Missing {name}. Add it to .env (see .env.example).")
    return val


def client_secret_path() -> Path:
    return ROOT / (os.getenv("YOUTUBE_CLIENT_SECRET_FILE") or "secrets/client_secret.json")
