"""Command line: python -m pipeline <command>

  doctor                         check tools, keys and configs
  new <channel> "<topic>"        create a video folder
  list [channel]                 show every video and its status
  approve <channel> <NNN> <name> mark a script human-reviewed (unlocks voicing)
  research <channel> [--count N] [--no-youtube]   find outliers, rank new ideas
  pick <channel> <n> [<n> ...]   turn ideas from the latest research into video folders
  script <channel> <NNN> [--minutes M] [--no-factcheck] [--force]   write + fact-check a script
  voice <channel> <NNN> [--provider openai]   voice the approved script.md
  visuals <channel> <NNN>        fetch/generate an image or clip for every visual cue
  assemble <channel> <NNN> [--no-shorts]   render final.mp4 + Shorts with captions and music
  thumbnail <channel> <NNN> [--text "..." x3] [--from-video]   3 thumbnail versions (A/B/C)
  voices                         list ElevenLabs voices on your account
  voice-samples <channel> <voice_id> [...]    same passage in each voice, to compare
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
    d = video.find_video(ch, a.number)
    if not (d / "script.md").exists():
        raise SystemExit("No script.md to approve yet")
    m = video.read_meta(d)
    need = ch.cfg.get("fact_check", {}).get("min_sources", 0)
    if len(m.get("sources") or []) < need:
        print(f"WARNING: only {len(m.get('sources') or [])} supported sources (channel wants {need}). "
              "Add sources to video.yaml before publishing.")
    if isinstance(m.get("factcheck"), dict) and m["factcheck"].get("contested"):
        print(f"NOTE: {m['factcheck']['contested']} contested claims. See factcheck.md.")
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


def cmd_script(a):
    from .stages import script
    from .llm import LLMError
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    try:
        m = script.run(ch, d, minutes=a.minutes, check=not a.no_factcheck, force=a.force)
    except LLMError as e:
        raise SystemExit(f"Script failed: {e}")
    print(f"Wrote {d.name}/script.md: {m['words']} words, about {m['est_minutes']} min")
    print(f"Fact-check: {m['factcheck']}")
    print(f"Next: review and edit script.md, then: python -m pipeline approve {ch.id} {a.number} <your-name>")


def cmd_voice(a):
    from .stages import voice
    from .tts import TTSError
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    try:
        r = voice.run(ch, d, provider=a.provider)
    except (TTSError, RuntimeError) as e:
        raise SystemExit(f"Voice failed: {e}")
    print(f"Voiced {d.name}: {r['duration'] / 60:.1f} min + {r['shorts']} Shorts "
          f"({r['chars_billed']:,} new characters billed; unchanged paragraphs reused)")


def cmd_voices(a):
    from . import tts
    for v in tts.list_elevenlabs_voices():
        labels = ", ".join(f"{k}: {x}" for k, x in v["labels"].items())
        print(f"{v['voice_id']}  {v['name']:<24} {labels}")


def cmd_voice_samples(a):
    from .stages import voice
    for p in voice.samples(load_channel(a.channel), a.voice_ids):
        print(f"Saved {p}")


def cmd_visuals(a):
    from .stages import visuals
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    r = visuals.run(ch, d)
    print(f"{d.name}: {r['shots']} shots, {r['ai_made']} AI images made, "
          f"{r['missing']} missing, {r['errors']} source errors -> see assets/REVIEW.md")


def cmd_assemble(a):
    from .stages import assemble
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    r = assemble.run(ch, d, shorts=not a.no_shorts)
    print(f"{d.name}: final.mp4 {r['long']['seconds'] / 60:.1f} min, {len(r['shorts'])} Shorts, "
          f"music: {r['music'] or 'none'} -> see render/REPORT.md")


def cmd_thumbnail(a):
    from .stages import thumbnail
    from .llm import LLMError
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    try:
        r = thumbnail.run(ch, d, texts=a.text, from_video=a.from_video)
    except LLMError as e:
        raise SystemExit(f"Thumbnail text failed: {e}. Pass your own with --text \"...\"")
    for k, t in r["thumbnails"].items():
        print(f"  {k}: {t['text']}  -> {t['file']}")
    for e in r["errors"]:
        print(f"  note: {e}")
    print(f"Compare at phone size: {d.name}/thumbnails/preview.jpg")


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
    sc = sub.add_parser("script"); sc.add_argument("channel"); sc.add_argument("number")
    sc.add_argument("--minutes", type=float)
    sc.add_argument("--no-factcheck", action="store_true")
    sc.add_argument("--force", action="store_true", help="rewrite an approved script (clears approval)")
    sc.set_defaults(fn=cmd_script)
    vo = sub.add_parser("voice"); vo.add_argument("channel"); vo.add_argument("number")
    vo.add_argument("--provider", choices=["elevenlabs", "openai"],
                    help="override the channel voice (whole video only; never mixed)")
    vo.set_defaults(fn=cmd_voice)
    sub.add_parser("voices").set_defaults(fn=cmd_voices)
    th = sub.add_parser("thumbnail"); th.add_argument("channel"); th.add_argument("number")
    th.add_argument("--text", action="append", help="your own thumbnail text (repeat up to 3 times)")
    th.add_argument("--from-video", action="store_true", help="use a picture from the video, not AI")
    th.set_defaults(fn=cmd_thumbnail)
    asm = sub.add_parser("assemble"); asm.add_argument("channel"); asm.add_argument("number")
    asm.add_argument("--no-shorts", action="store_true")
    asm.set_defaults(fn=cmd_assemble)
    vi = sub.add_parser("visuals"); vi.add_argument("channel"); vi.add_argument("number")
    vi.set_defaults(fn=cmd_visuals)
    vs = sub.add_parser("voice-samples"); vs.add_argument("channel"); vs.add_argument("voice_ids", nargs="+")
    vs.set_defaults(fn=cmd_voice_samples)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
