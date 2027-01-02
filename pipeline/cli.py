"""Command line: python -m pipeline <command>

  doctor                         check tools, keys and configs
  new <channel> "<topic>"        create a video folder
  list [channel]                 show every video and its status
  approve <channel> <NNN> <name> mark a script human-reviewed (unlocks voicing)
  research <channel> [--count N] [--no-youtube]   find outliers, rank new ideas
  pick <channel> <n> [<n> ...]   turn ideas from the latest research into video folders
  script <channel> <NNN> [--minutes M] [--no-factcheck] [--force]   write + fact-check a script
  voice <channel> <NNN> [--provider vidiq|openai|kokoro]   voice the approved script.md (kokoro: free)
  visuals <channel> <NNN>        fetch/generate an image or clip for every visual cue
  assemble <channel> <NNN> [--no-shorts]   render final.mp4 + Shorts with captions and music
  thumbnail <channel> <NNN> [--text "..." x3] [--from-video] [--draft]   3 thumbnail versions (A/B/C)
  endscreens                     docs/END_SCREENS.md: end screens and cards, with updates by date
  upload <channel> <NNN> [--at WHEN] [--private] [--prepare-only] [--refresh-text] [--thumb B]
                                 video + Shorts + thumbnail + captions to YouTube (resumable);
                                 always writes upload/STUDIO.md for uploading by hand
  youtube-login <channel> [--no-browser]   sign in to the channel (run on your own computer)
  youtube-test <channel> [--check ID]   upload a 10-second unlisted clip and see if YouTube keeps it
                                 unlisted (--check looks at an earlier test again)
  calendar [--create <channel>|all]   30-day plan: progress + deadlines, writes docs/CALENDAR.md;
                                 --create makes video folders (with publish dates) from the plan
  voices [--provider kokoro]     list ElevenLabs voices on your account (or the free Kokoro voices)
  voice-samples <channel> <voice_id> [...] [--provider kokoro]   same passage in each voice, to compare
  kokoro-setup                   download the free Kokoro voice model (~120 MB, once)
"""
from __future__ import annotations

import argparse
import os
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

    from . import tts
    try:
        import kokoro_onnx  # noqa: F401
        k_inst = True
    except ImportError:
        k_inst = False
    if k_inst and tts.kokoro_files():
        print("  OK  Kokoro (free voice)")
    else:
        need = "pip install kokoro-onnx, then " if not k_inst else ""
        print(f"  --  Kokoro (free voice): optional. {need}python -m pipeline kokoro-setup")

    print("API keys")
    for key, stages in REQUIRED_KEYS.items():
        have = bool(env(key, required=False))
        print(f"  {'OK ' if have else '-- '} {key:<20} needed for: {', '.join(stages)}")
    cs = client_secret_path()
    print(f"  {'OK ' if cs.exists() else '-- '} {'OAuth client':<20} needed for: youtube-login ({cs.name})")
    from . import llm
    on, asked = llm.free_tasks(), llm.free_tasks_asked()
    if on:
        print(f"  ON  {'FreeLLMAPI':<20} used for: {', '.join(sorted(on))} "
              f"({os.getenv('FREELLMAPI_URL') or llm.FREE_URL_DEFAULT}); the app must be running")
    elif asked:
        print(f"  -- {'FreeLLMAPI':<20} FREELLMAPI_TASKS is set but FREELLMAPI_KEY is missing: off")
    else:
        print(f"  -- {'FreeLLMAPI':<20} optional, off: free models for {', '.join(llm.FREE_TASKS)}")
    for t in sorted(asked - set(llm.FREE_TASKS)):
        print(f"  !! FREELLMAPI_TASKS: '{t}' can't use free models (allowed: "
              f"{', '.join(llm.FREE_TASKS)}); it stays on Claude")
    from .stages import upload
    for ch in all_channels():
        signed = bool(env(upload.token_env(ch), required=False)) or upload.token_path(ch).exists()
        audited = ch.cfg.get("upload", {}).get("api_audited")
        print(f"  {'OK ' if signed else '-- '} {'YouTube sign-in':<20} {ch.id}"
              f"{'' if audited else ' (API uploads locked private: run youtube-test, or upload by hand via STUDIO.md)'}")

    print("Channels")
    for ch in all_channels():
        missing = [k for k in ("name", "handle") if ch.cfg.get(k) in (None, "TBD")]
        if ch.cfg["voice"]["provider"] in ("elevenlabs", "vidiq") and ch.cfg["voice"].get("voice_id") in (None, "TBD"):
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
    m["reviewed_by"] = a.reviewer
    if video.STATUSES.index(m["status"]) < video.STATUSES.index("approved"):
        m["status"] = "approved"          # never move a video further along back to "approved"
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
    cost = ("free voice: nothing billed" if (a.provider or ch.cfg["voice"]["provider"]) == "kokoro"
            else f"{r['chars_billed']:,} new characters billed")
    print(f"Voiced {d.name}: {r['duration'] / 60:.1f} min + {r['shorts']} Shorts "
          f"({cost}; unchanged paragraphs reused)")


def cmd_voices(a):
    from . import tts
    if a.provider == "kokoro":
        try:
            names = tts.kokoro_voices()
        except tts.TTSError as e:
            raise SystemExit(str(e))
        print("Free Kokoro voices. a/b = American/British, f/m = female/male (e.g. am_michael):")
        print("  " + "  ".join(n for n in names if n[:2] in ("af", "am", "bf", "bm")))
        return
    for v in tts.list_elevenlabs_voices():
        labels = ", ".join(f"{k}: {x}" for k, x in v["labels"].items())
        print(f"{v['voice_id']}  {v['name']:<24} {labels}")


def cmd_voice_samples(a):
    from .stages import voice
    from .tts import TTSError
    try:
        made = voice.samples(load_channel(a.channel), a.voice_ids, provider=a.provider)
    except TTSError as e:
        raise SystemExit(str(e))
    for p in made:
        print(f"Saved {p}")


def cmd_kokoro_setup(_):
    from . import tts
    print(f"Downloading the Kokoro voice model to {tts.kokoro_dir()} (about 120 MB, once)...")
    for f in tts.kokoro_download():
        print(f"  OK  {f.name}")
    try:
        import kokoro_onnx  # noqa: F401
    except ImportError:
        print("Now install the engine: pip install kokoro-onnx")
        return
    print("Ready. Try: python -m pipeline voices --provider kokoro")


def cmd_visuals(a):
    from .stages import visuals
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    r = visuals.run(ch, d)
    print(f"{d.name}: {r['shots']} shots, {r['ai_made']} AI images made, "
          f"{r['missing']} missing, {r['errors']} source errors -> see assets/REVIEW.md")
    print(f"  AI clips (HappyWan): {r['clips_used']} used, {r['clip_todo']} shots worth one, "
          f"{r['clip_problems']} not usable yet -> see clips/CLIPS_TODO.md")


def cmd_assemble(a):
    from .stages import assemble
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    r = assemble.run(ch, d, shorts=not a.no_shorts, long=not a.shorts_only)
    print(f"{d.name}: final.mp4 {r['long']['seconds'] / 60:.1f} min, {len(r['shorts'])} Shorts, "
          f"music: {r['music'] or 'none'} -> see render/REPORT.md")


def cmd_endscreens(a):
    from . import endscreens
    print(f"Wrote {endscreens.write_doc(['african-history', 'business-money-docs']).relative_to(endscreens.ROOT)}")


def cmd_thumbnail(a):
    from .stages import thumbnail
    from .llm import LLMError
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    try:
        r = thumbnail.run(ch, d, texts=a.text, from_video=a.from_video, draft=a.draft)
    except LLMError as e:
        raise SystemExit(f"Thumbnail text failed: {e}. Pass your own with --text \"...\"")
    for k, t in r["thumbnails"].items():
        print(f"  {k}: {t['text']}  -> {t['file']}")
    for e in r["errors"]:
        print(f"  note: {e}")
    print(f"Compare at phone size: {d.name}/thumbnails/preview.jpg")


def cmd_upload(a):
    from .stages import upload
    ch = load_channel(a.channel)
    d = video.find_video(ch, a.number)
    r = upload.run(ch, d, when=a.at, private=a.private, prepare_only=a.prepare_only,
                   refresh_text=a.refresh_text, thumb=a.thumb, captions=not a.no_captions,
                   shorts=not a.no_shorts)
    for e in r["errors"]:
        print(f"  note: {e}")
    for p in r["problems"]:
        print(f"  FIX: {p}")
    print(f"Text: {d.name}/upload/youtube.yaml (edit freely)  |  By hand: {d.name}/upload/STUDIO.md")
    print(f"Publish: {r['publish_at'] or 'private, not scheduled'}")
    if r["problems"]:
        raise SystemExit("Fix the lines marked FIX in youtube.yaml, then run upload again.")
    if a.prepare_only:
        return
    m = video.read_meta(d)
    up = m.get("upload") or {}
    for f in r["uploaded"]:
        print(f"  uploaded {f}")
    if up.get("video_id"):
        print(f"  Studio: https://studio.youtube.com/video/{up['video_id']}/edit")
    for s in up.get("shorts", []):
        print(f"  Short {s['file']}: https://studio.youtube.com/video/{s['video_id']}/edit  ({s['publish_at']})")
    print(f"YouTube quota used this run: about {r['quota_used']} of 10,000 units/day (shared by both channels)")
    if r["stopped"]:
        raise SystemExit(r["stopped"])
    print("Check in Studio: Test & compare thumbnails B and C, end screen, Shorts 'Related video', "
          "and post + pin the comment in upload/STUDIO.md once the video is live.")


def cmd_youtube_login(a):
    from .stages import upload
    ch = load_channel(a.channel)
    handle = upload.login(ch, open_browser=not a.no_browser)
    print(f"Signed in as {handle}. Token saved to secrets/youtube_token_{ch.id}.json (keep it private).")
    print(f"Cloud sessions: put that file's contents in the {upload.token_env(ch)} environment variable.")


def cmd_youtube_test(a):
    from .stages import upload
    ch = load_channel(a.channel)
    if a.check:
        vid, st = a.check, upload.video_status(upload.service(upload.credentials(ch)), a.check)
    else:
        vid, st = upload.test_upload(ch)
    print(f"Video {vid}: privacy {st.get('privacyStatus', 'not found')}, "
          f"upload {st.get('uploadStatus', 'not found')}")
    if st.get("privacyStatus") == "unlisted" and st.get("uploadStatus") == "processed":
        print("PASS: YouTube kept it unlisted. Look in Studio too, then delete it.")
    elif st.get("privacyStatus") == "private":
        print("LOCKED: YouTube made it private. Keep uploading by hand with STUDIO.md.")
    else:
        print(f"NOT SURE YET: run  python -m pipeline youtube-test {ch.id} --check {vid}")


def cmd_calendar(a):
    from datetime import date
    from . import plan
    chans = all_channels()
    if a.create:
        for ch in (chans if a.create == "all" else [load_channel(a.create)]):
            for d in plan.create(ch):
                print(f"Created {ch.id}/{d.name}")
    print(f"Wrote {plan.write_doc(chans).relative_to(plan.ROOT)}")
    today = date.today()
    for ch in chans:
        print(f"[{ch.cfg.get('name')}]")
        for r in plan.status_rows(ch, today):
            i = r["item"]
            nxt = f"next: {r['next'][0]} by {r['next'][1]:%b %d}" if r["next"] else "done"
            flag = "  <-- LATE" if r["late"] else ""
            print(f"  {i['date']:%a %b %d}  {i['title'][:48]:<48} {r['status']:<11} {nxt}{flag}")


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
    vo.add_argument("--provider", choices=["elevenlabs", "vidiq", "openai", "kokoro"],
                    help="override the channel voice (whole video only; never mixed)")
    vo.set_defaults(fn=cmd_voice)
    vl = sub.add_parser("voices"); vl.add_argument("--provider", choices=["elevenlabs", "kokoro"],
                                                    default="elevenlabs")
    vl.set_defaults(fn=cmd_voices)
    sub.add_parser("kokoro-setup").set_defaults(fn=cmd_kokoro_setup)
    sub.add_parser("endscreens").set_defaults(fn=cmd_endscreens)
    th = sub.add_parser("thumbnail"); th.add_argument("channel"); th.add_argument("number")
    th.add_argument("--text", action="append", help="your own thumbnail text (repeat up to 3 times)")
    th.add_argument("--from-video", action="store_true", help="use a picture from the video, not AI")
    th.add_argument("--draft", action="store_true", help="preview before the script is approved")
    th.set_defaults(fn=cmd_thumbnail)
    asm = sub.add_parser("assemble"); asm.add_argument("channel"); asm.add_argument("number")
    only = asm.add_mutually_exclusive_group()
    only.add_argument("--no-shorts", action="store_true")
    only.add_argument("--shorts-only", action="store_true", help="keep the finished long video, render the Shorts again")
    asm.set_defaults(fn=cmd_assemble)
    vi = sub.add_parser("visuals"); vi.add_argument("channel"); vi.add_argument("number")
    vi.set_defaults(fn=cmd_visuals)
    vs = sub.add_parser("voice-samples"); vs.add_argument("channel"); vs.add_argument("voice_ids", nargs="+")
    vs.add_argument("--provider", choices=["elevenlabs", "kokoro"], default="elevenlabs")
    vs.set_defaults(fn=cmd_voice_samples)
    up = sub.add_parser("upload"); up.add_argument("channel"); up.add_argument("number")
    up.add_argument("--at", help="publish time, UTC: 2027-01-05 (channel's usual time) or '2027-01-05 17:00'")
    up.add_argument("--private", action="store_true", help="upload private, no schedule (test)")
    up.add_argument("--prepare-only", action="store_true", help="write youtube.yaml + STUDIO.md, upload nothing")
    up.add_argument("--refresh-text", action="store_true", help="write youtube.yaml again (loses edits)")
    up.add_argument("--thumb", choices=["A", "B", "C", "a", "b", "c"], help="thumbnail to set (default A)")
    up.add_argument("--no-captions", action="store_true")
    up.add_argument("--no-shorts", action="store_true")
    up.set_defaults(fn=cmd_upload)
    yl = sub.add_parser("youtube-login"); yl.add_argument("channel")
    yl.add_argument("--no-browser", action="store_true", help="print the sign-in link instead of opening it")
    yl.set_defaults(fn=cmd_youtube_login)
    yt = sub.add_parser("youtube-test"); yt.add_argument("channel")
    yt.add_argument("--check", metavar="ID", help="check an earlier test video instead of uploading")
    yt.set_defaults(fn=cmd_youtube_test)
    cal = sub.add_parser("calendar")
    cal.add_argument("--create", metavar="CHANNEL", help="make video folders from the plan (or 'all')")
    cal.set_defaults(fn=cmd_calendar)
    a = p.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
