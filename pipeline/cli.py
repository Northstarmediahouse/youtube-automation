"""Command line: python -m pipeline <command>

  doctor                         check tools, keys and configs
  new <channel> "<topic>"        create a video folder
  list [channel]                 show every video and its status
  approve <channel> <NNN> <name> mark a script human-reviewed (unlocks voicing)
  research <channel> [--count N] [--no-youtube]   find outliers, rank new ideas
  pick <channel> <n> [<n> ...]   turn ideas from the latest research into video folders
"""
from __future__ import annotations

import argparse
import shutil
import subprocess

from . import video
from .config import REQUIRED_KEYS, all_channels, client_secret_path, env, load_channel


def cmd_doctor(_):
    ok = True
    print("Tools")
    for tool in ("ffmpeg", "ffprobe"):
        found = shutil.which(tool)
        ok &= bool(found)
        print(f"  {'OK ' if found else 'MISSING'} {tool}")
    try:
        import faster_whisper  # noqa: F401
        print("  OK  faster-whisper")
    except ImportError:
        ok = False
        print("  MISSING faster-whisper (pip install -r requirements.txt)")

    print("API keys")
    for key, stages in REQUIRED_KEYS.items():
        have = bool(env(key, required=False))
        print(f"  {'OK ' if have else '-- '} {key:<20} needed for: {', '.join(stages)}")
    cs = client_secret_path()
    print(f"  {'OK ' if cs.exists() else '-- '} {'OAuth client':<20} needed for: upload ({cs.name})")

    print("Channels")
    for ch in all_channels():
        missing = [k for k in ("name", "handle") if ch.cfg.get(k) in (None, "TBD")]
        if ch.cfg["voice"].get("voice_id") in (None, "TBD"):
            missing.append("voice_id")
        n = len(video.list_videos(ch))
        status = "ready" if not missing else "TBD: " + ", ".join(missing)
        print(f"  {ch.id:<22} {n} videos  ({status})")
    print("\nTools ready." if ok else "\nSome tools are missing.")


def cmd_new(a):
    d = video.create_video(load_channel(a.channel), a.topic)
    print(f"Created {d}")


def cmd_list(a):
    chans = [load_channel(a.channel)] if a.channel else all_channels()
    for ch in chans:
        print(f"[{ch.id}]")
        for d in video.list_videos(ch):
            m = video.read_meta(d)
            print(f"  {d.name:<50} {m['status']:<10} {m.get('publish_at') or ''}")


def cmd_approve(a):
    ch = load_channel(a.channel)
    match = [d for d in video.list_videos(ch) if d.name.startswith(f"{int(a.number):03d}-")]
    if not match:
        raise SystemExit("No such video")
    d = match[0]
    if not (d / "script.md").exists():
        raise SystemExit("No script.md to approve yet")
    m = video.read_meta(d)
    m.update(status="approved", reviewed_by=a.reviewer)
    video.write_meta(d, m)
    print(f"Approved {d.name} (reviewed by {a.reviewer})")


def cmd_research(a):
    from .stages import research
    from .llm import LLMError
    try:
        out, ideas, quota = research.run(load_channel(a.channel), count=a.count,
                                         use_youtube=not a.no_youtube)
    except (LLMError, RuntimeError) as e:
        raise SystemExit(f"Research failed: {e}")
    print(f"{len(ideas)} ideas -> {out / 'ideas.md'}  (YouTube quota used: {quota} units)")
    for n, i in enumerate(ideas[:10], 1):
        print(f"  {n:>2}. [{i['score']}] {i['titles'][0]}")


def cmd_pick(a):
    from .stages import research
    for d in research.pick(load_channel(a.channel), a.numbers):
        print(f"Created {d.name}")


def main():
    p = argparse.ArgumentParser(prog="pipeline")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(fn=cmd_doctor)
    n = sub.add_parser("new"); n.add_argument("channel"); n.add_argument("topic"); n.set_defaults(fn=cmd_new)
    l = sub.add_parser("list"); l.add_argument("channel", nargs="?"); l.set_defaults(fn=cmd_list)
    ap = sub.add_parser("approve"); ap.add_argument("channel"); ap.add_argument("number"); ap.add_argument("reviewer")
    ap.set_defaults(fn=cmd_approve)
    r = sub.add_parser("research"); r.add_argument("channel")
    r.add_argument("--count", type=int, default=30)
    r.add_argument("--no-youtube", action="store_true", help="skip live YouTube data (no quota used)")
    r.set_defaults(fn=cmd_research)
    pk = sub.add_parser("pick"); pk.add_argument("channel"); pk.add_argument("numbers", type=int, nargs="+")
    pk.set_defaults(fn=cmd_pick)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
