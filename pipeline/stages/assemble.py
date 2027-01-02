"""Stage: assemble. Builds the finished long video and the Shorts with FFmpeg.

For each shot from assets/shots.json:
  image -> fitted over a blurred copy of itself (nothing important gets cropped), with a slow
           zoom or pan (4 moves, rotated so it never feels repetitive)
  video -> cropped to fill the frame, looped if too short
  text  -> a brand-colour card with the number or quote
  missing -> a plain brand-colour card (listed in the report)
On-screen text from the script is drawn near the top of the shot.
Then: captions from Whisper are burned in, music is mixed under the voice (it ducks while
the narrator speaks), and loudness is set to -14 LUFS (YouTube's level).

Writes render/final.mp4, render/captions.srt, render/short_N.mp4 (+ .srt),
render/chapters.json and render/REPORT.md.
The long video ends with a 20-second brand-colour hold (style.end_screen_seconds) so YouTube's
end screen covers nothing; music plays on under it.
"""
from __future__ import annotations

import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .. import audio, captions, video
from ..config import ROOT, Channel

FPS = 30
TAIL = 1.5            # seconds of picture after the last word
END_SCREEN = 20.0     # long video only: brand-colour hold under YouTube's end screen
CARD_SECONDS = 6.0    # a title card stays up this long, then the picture behind it comes back
STILL_SECONDS = 10.0  # a still picture gets a new framing about this often
FONTS = ROOT / "shared" / "fonts"
MOVES = [
    ("1+0.12*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),          # slow zoom in
    ("1.12-0.12*on/{n}", "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"),       # slow zoom out
    ("1.12", "(iw-iw/zoom)*on/{n}", "ih/2-(ih/zoom/2)"),                # pan left to right
    ("1.12", "(iw-iw/zoom)*(1-on/{n})", "ih/2-(ih/zoom/2)"),            # pan right to left
]


class Style:
    def __init__(self, ch: Channel, vertical: bool):
        st = ch.cfg["style"]
        self.w, self.h = (1080, 1920) if vertical else (1920, 1080)
        self.vertical = vertical
        self.bg = st.get("colors", {}).get("background", "#111111")
        self.accent = st.get("colors", {}).get("accent", "#FFCC00")
        self.title_font = FONTS / st.get("title_font_file", "Inter-Bold.otf")
        cap = st.get("captions", {})
        self.cap_font = cap.get("font", "Inter")
        self.max_words = cap.get("max_words_per_line", 6) - (2 if vertical else 0)
        self.music_volume = st.get("music_volume", 0.22)
        self.preset = st.get("render_preset", "medium")


def frame_spans(shots: list[dict], total: float) -> list[int]:
    """Frames per shot: each shot runs until the next one starts (pauses are covered)."""
    starts = [0.0] + [s["start"] for s in shots[1:]] + [total]
    marks = [round(t * FPS) for t in starts]
    return [max(1, b - a) for a, b in zip(marks, marks[1:])]


def _drawtext(text_file: Path, font: Path, size: int, color: str, y: str, box: bool, fade: bool) -> str:
    s = (f"drawtext=expansion=none:fontfile={font}:textfile={text_file}:fontsize={size}:fontcolor={color}"
         f":x=(w-text_w)/2:y={y}:line_spacing=12:text_align=C")
    if box:
        s += ":box=1:boxcolor=black@0.45:boxborderw=28"
    if fade:
        s += ":alpha='if(lt(t,0.3),0,min(1,(t-0.3)/0.4))'"
    return s


def _fit(text: str, size: int, width: int) -> tuple[str, int]:
    """Wrap a title so it fits the frame (about 0.6 em per character), shrinking it if one
    word alone is too wide. Returns the wrapped text and the font size to use."""
    import textwrap
    if not text.strip():
        return text, size
    while size > 24:
        per_line = max(1, int(width * 0.86 / (size * 0.6)))
        if max((len(w) for w in text.split()), default=0) <= per_line:
            n = len(textwrap.wrap(text, per_line)) or 1
            width = max(-(-len(text) // n), max(len(w) for w in text.split()))  # never split a word; balance the lines: narrowest wrap that
            while len(textwrap.wrap(text, width)) > n:   # still needs only n lines
                width += 1
            return "\n".join(textwrap.wrap(text, width)) or text, size
        size = int(size * 0.9)
    return text, size


def with_backdrops(shots: list[dict]) -> list[dict]:
    """Title cards show their words over the nearest picture or footage (the one before, else
    the one after), darkened and softened, instead of over a plain dark card."""
    def still(s):
        a = s.get("asset") or {}
        return a.get("file") if a.get("media_type") in ("image", "video") else None
    out = []
    for i, s in enumerate(shots):
        if s["kind"] == "text" and not (s.get("asset") or {}).get("file"):
            near = [j for j in sorted(range(len(shots)), key=lambda j: (abs(j - i), j > i))
                    if j != i and still(shots[j])]
            # a painted or photographed scene within three shots beats a map (maps blur to beige)
            scene = [j for j in near if shots[j]["kind"] != "map" and abs(j - i) <= 3]
            file = still(shots[(scene or near)[0]]) if near else None
            if file:
                kind = next(x["kind"] for x in shots if still(x) == file)
                s = {**s, "backdrop": file, "backdrop_kind": kind}
        out.append(s)
    return out


def media_type(file: str) -> str:
    return "video" if Path(file).suffix.lower() in (".mp4", ".mov", ".webm") else "image"


def pace(shots: list[dict], total: float) -> list[dict]:
    """Keep the picture moving: long title cards give way to the picture behind them, and long
    stills alternate between the full picture and a closer view. Maps are never cropped.
    A card with a "cue" (seconds) waits for George to say it: the picture behind it plays first."""
    out = []
    ends = [s["start"] for s in shots[1:]] + [total]
    for i, (s, end) in enumerate(zip(shots, ends)):
        start = 0.0 if i == 0 else s["start"]
        asset = s.get("asset") or {}
        is_card = s["kind"] == "text" and not asset.get("file")
        if is_card and s.get("backdrop") and s.get("cue", 0) > start + 1:
            out.append({"kind": s.get("backdrop_kind", "ai"), "query": "", "on_screen": "", "start": start,
                        "asset": {"file": s["backdrop"], "media_type": media_type(s["backdrop"])}, "close": s.get("backdrop_kind") != "map"})
            start = s["cue"]
            s = {**s, "start": start}
        if is_card and s.get("backdrop") and card_lines(s)[0] and end - start > CARD_SECONDS + 2:
            out.append(s)
            start += CARD_SECONDS
            s = {"kind": s.get("backdrop_kind", "ai"), "query": "", "on_screen": "", "start": start,
                 "asset": {"file": s["backdrop"], "media_type": media_type(s["backdrop"])}}
            if s["asset"]["media_type"] == "video":
                out.append(s)
                continue
            close = True                     # the full picture was usually on screen just before the card
        elif asset.get("file") and asset.get("media_type") == "image":
            close = False
        else:
            out.append(s)
            continue
        n = 1 if s["kind"] == "map" else max(1, round((end - start) / STILL_SECONDS))
        for k in range(n):
            out.append({**s, "start": start + k * (end - start) / n,
                        "on_screen": s.get("on_screen", "") if k == 0 else "",
                        "close": s["kind"] != "map" and close != bool(k % 2)})
    return out


def seek_clips(shots: list[dict], spans: list[int], assets: Path) -> list[dict]:
    """Footage used more than once carries on from where it stopped, instead of starting again."""
    shown, lengths, out = {}, {}, []
    for s, n in zip(shots, spans):
        file = (s.get("asset") or {}).get("file") or s.get("backdrop")
        if file and media_type(file) == "video" and (assets / file).exists():
            length = lengths.setdefault(file, audio.duration(assets / file))
            s = {**s, "seek": round(shown.get(file, 0.0) % max(length, 0.1), 2)}
            shown[file] = shown.get(file, 0.0) + n / FPS
        out.append(s)
    return out


def card_lines(shot: dict) -> tuple[str, str]:
    """A title card's big line and its smaller second line (empty when it only repeats the first)."""
    title, sub = (shot.get("query") or "").strip(), (shot.get("on_screen") or "").strip()
    if not title:
        return sub, ""
    return title, "" if sub.lower() in title.lower() else sub


def _size(path: Path) -> tuple[int, int]:
    from PIL import Image
    with Image.open(path) as im:
        return im.size


def render_shot(shot: dict, n_frames: int, idx: int, sty: Style, assets: Path, out: Path) -> Path:
    a = shot.get("asset") or {}
    kind = a.get("media_type") if a.get("file") else ("text" if shot["kind"] == "text" else "missing")
    caption = (shot.get("on_screen") or "").strip()
    move = MOVES[idx % len(MOVES)]
    low_map = shot["kind"] == "map"                           # keep the bottom clear for captions, and never pan the words off screen
    if low_map:
        move = ("1+0.03*on/{n}", "iw/2-(iw/zoom/2)", "0")
    elif not sty.vertical:                                    # zoom towards the top: heads stay in frame
        move = (*move[:2], "(ih-ih/zoom)*0.1")
    upright = False
    if shot.get("close") and not sty.vertical and kind == "image":
        w, h = _size(assets / a["file"])
        upright = w < h * 1.4
    src_stamp = None  # a picture replaced under the same name must be drawn again
    if a.get("file") and (assets / a["file"]).exists():
        st = (assets / a["file"]).stat()
        src_stamp = [st.st_size, int(st.st_mtime)]
    backdrop = shot.get("backdrop") if kind == "text" else None
    if backdrop and (assets / backdrop).exists():
        st = (assets / backdrop).stat()
        src_stamp = [st.st_size, int(st.st_mtime)]
    key = hashlib.sha256(json.dumps(["v3", kind, a.get("file"), src_stamp, backdrop, caption,
                                     card_lines(shot) + ("w3",) if kind == "text" else "", "c2" if shot.get("close") else ("m2" if sty.vertical else "m1") if low_map else False, n_frames, idx % 4, shot.get("label"), "u1" if upright else "", "t1" if kind == "image" and not sty.vertical and not low_map else "", sty.w, sty.h,
                                     sty.bg, sty.accent, str(sty.title_font)] + ([shot["seek"]] if shot.get("seek") else [])
                                    + ([f"focus{shot['focus']}"] if sty.vertical and "focus" in shot else [])).encode()).hexdigest()[:16]
    seg = out / f"{key}.mp4"
    if seg.exists():
        return seg
    part = out / f"{key}.part.mp4"  # renamed when complete, so a stopped render leaves no half shot to reuse
    txt = out / f"{key}.txt"
    W, H = sty.w, sty.h
    enc = ["-frames:v", str(n_frames), "-r", str(FPS), "-c:v", "libx264", "-preset", "veryfast",
           "-crf", "16", "-pix_fmt", "yuv420p", "-an", "-threads", "2", str(part)]

    if kind in ("text", "missing"):
        words, sub = card_lines(shot) if kind == "text" else (caption, "")
        mid = 0.42 if sty.vertical else 0.5      # Shorts captions sit at two thirds: keep long titles above them
        words, size = _fit(words, int(H * (0.07 if sty.vertical else 0.1)), W)
        txt.write_text(words)
        vf = f"format=yuv420p"
        if words:
            vf = _drawtext(txt, sty.title_font, size, sty.accent,
                           f"h*{mid + 0.02}-text_h" if sub else f"h*{mid}-text_h/2", box=False, fade=False) + "," + vf
        if sub:
            sub, size = _fit(sub, int(H * (0.035 if sty.vertical else 0.055)), W)
            sub_txt = out / f"{key}.sub.txt"
            sub_txt.write_text(sub)
            vf = _drawtext(sub_txt, sty.title_font, size, "white", f"h*{mid + 0.06}", box=False, fade=False) + "," + vf
        if backdrop and (assets / backdrop).exists():
            if words:
                vf = vf.replace("text_align=C", "text_align=C:shadowcolor=black@0.7:shadowx=4:shadowy=4")
            vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                  f"boxblur=12:2,eq=brightness=-0.30:saturation=0.8,"
                  f"lutyuv=y='if(gt(val,60),60+(val-60)*0.35,val)',setsar=1," + vf)   # pale pictures stay dark enough for gold words
            source = (["-ss", str(shot.get("seek", 0)), "-stream_loop", "-1"] if media_type(backdrop) == "video"
                      else ["-loop", "1", "-framerate", str(FPS)])
            audio.run(["ffmpeg", "-y", "-v", "error", *source, "-i", str(assets / backdrop), "-vf", vf, *enc])
            return part.replace(seg)
        audio.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                   f"color=c={sty.bg}:s={W}x{H}:r={FPS}", "-vf", vf, *enc])
        return part.replace(seg)

    overlay = ""
    if caption:
        caption, size = _fit(caption, int(H * (0.045 if sty.vertical else 0.06)), W)
        txt.write_text(caption)
        overlay = "," + _drawtext(txt, sty.title_font, size,
                                  "white", "h*0.72" if shot.get("label") == "low" else "h*0.12", box=True, fade=True)
    src = assets / a["file"]
    if kind == "video":
        fx = float(shot.get("focus", 0.5))      # where the subject sits, 0 left to 1 right
        vf = (f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:'clip(iw*{fx}-ow/2,0,iw-ow)':(ih-oh)/2,fps={FPS},"
              f"setsar=1{overlay},format=yuv420p")
        audio.run(["ffmpeg", "-y", "-v", "error", "-ss", str(shot.get("seek", 0)), "-stream_loop", "-1",
                   "-i", str(src), "-vf", vf, *enc])
        return part.replace(seg)

    W2, H2 = W * 2, H * 2          # work at 2x so the slow zoom stays smooth
    z, x, y = (e.format(n=n_frames) for e in move)
    if upright:                                     # filling the width would cut heads and pages in half
        frame = (f"[0:v]scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},"
                 f"boxblur=40:4,eq=brightness=-0.10[bg];"
                 f"[0:v]scale=-2:{int(H2 * 1.25)},crop='min(iw,{W2})':{H2}:(iw-ow)/2:(ih-oh)*0.08[fg];"
                 f"[bg][fg]overlay=(W-w)/2:0,setsar=1,")
    elif shot.get("close") and not sty.vertical:    # heads sit near the top, so crop mostly from below
        frame = (f"[0:v]scale={int(W2 * 1.3)}:{int(H2 * 1.3)}:force_original_aspect_ratio=increase,"
                 f"crop={W2}:{H2}:(iw-ow)/2:(ih-oh)*0.02,setsar=1,")
    elif low_map:                                   # margin takes the map's own corner colour
        frame = (f"[0:v]crop=iw/50:ih/50:0:0,scale={W2}:{H2},boxblur=40:4[bg];"
                 f"[0:v]scale={int(W2 * (0.96 if sty.vertical else 1))}:{int(H2 * 0.84)}:force_original_aspect_ratio=decrease[fg];"
                 f"[bg][fg]overlay=(W-w)/2:{int(H2 * (0.1 if sty.vertical else 0.01))},setsar=1,")
    else:
        frame = (f"[0:v]scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},"
                 f"boxblur=40:4,eq=brightness=-0.10[bg];"
                 f"[0:v]scale={int(W2 * (1.5 if shot.get('close') else 1))}:{H2}:"
                 f"force_original_aspect_ratio=decrease[fg];"      # upright: larger, sides trimmed, full height kept
                 f"[bg][fg]overlay=(W-w)/2:(H-h)/2,setsar=1,")
    fc = (frame +
          f"zoompan=z='{z}':x='{x}':y='{y}':d={n_frames}:s={W}x{H}:fps={FPS}{overlay},format=yuv420p[v]")
    audio.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex", fc, "-map", "[v]", *enc])
    return part.replace(seg)


def render_track(shots: list[dict], total: float, sty: Style, assets: Path, work: Path) -> Path:
    work.mkdir(parents=True, exist_ok=True)
    shots = pace(with_backdrops(shots), total)
    spans = frame_spans(shots, total)
    shots = seek_clips(shots, spans, assets)
    workers = max(1, (os.cpu_count() or 2) // 2)
    with ThreadPoolExecutor(workers) as pool:
        segs = list(pool.map(lambda i: render_shot(shots[i], spans[i], i, sty, assets, work),
                             range(len(shots))))
    silent = work / f"silent_{sty.w}x{sty.h}.mp4"
    audio.concat_wavs(segs, silent)          # same concat-demuxer copy works for video segments
    return silent


def pick_music(ch: Channel, number: int) -> Path | None:
    tracks = sorted(p for p in (ch.dir / "music").glob("*") if p.suffix.lower() in (".mp3", ".wav", ".m4a"))
    return tracks[(number - 1) % len(tracks)] if tracks else None


PEAK = "aresample=48000,alimiter=limit=0.8:level=0"   # the resample and AAC overshoot loudnorm's own ceiling


def final_mix(silent: Path, voice: Path, music: Path | None, ass: Path, total: float,
              sty: Style, out: Path) -> None:
    inputs = ["-i", str(silent), "-i", str(voice)]
    T = f"{total:.3f}"
    if music:
        inputs += ["-stream_loop", "-1", "-i", str(music)]
        # level the voice first: a quiet narrator (Kokoro is 8 dB under George) would leave the music too loud
        af = (f"[1:a]apad,atrim=0:{T},loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000,asplit=2[vo][sc];"
              f"[2:a]atrim=0:{T},volume={sty.music_volume},afade=t=in:d=2,"
              f"afade=t=out:st={max(total - 3, 0):.3f}:d=3[m];"
              f"[m][sc]sidechaincompress=threshold=0.02:ratio=6:attack=15:release=350[md];"
              f"[vo][md]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=11,{PEAK}[a]")
    else:
        af = f"[1:a]apad,atrim=0:{T},loudnorm=I=-14:TP=-1.5:LRA=11,{PEAK}[a]"
    vf = f"[0:v]subtitles=filename={ass}:fontsdir={FONTS}[v]"
    audio.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", f"{vf};{af}",
               "-map", "[v]", "-map", "[a]", "-t", T, "-c:v", "libx264", "-preset", sty.preset,
               "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
               "-movflags", "+faststart", str(out)])


def build(ch: Channel, shots: list[dict], voice: Path, texts: list[str], music: Path | None,
          vertical: bool, assets: Path, render: Path, name: str) -> dict:
    sty = Style(ch, vertical)
    total = audio.duration(voice) + TAIL
    hold = 0.0 if vertical else float(ch.cfg["style"].get("end_screen_seconds", END_SCREEN))
    if hold:
        shots = shots + [{"kind": "text", "query": "", "on_screen": "", "start": total}]
        total += hold
    silent = render_track(shots, total, sty, assets, render / "_segments")
    if abs(audio.duration(silent) - total) > 0.2:
        raise RuntimeError(f"{name}: pictures run {audio.duration(silent):.1f}s but the sound runs {total:.1f}s. "
                           "A shot in render/_segments is broken: delete the short one and assemble again.")
    words = captions.align_to_script(captions.transcribe(voice, captions.names_hint(texts)), texts)
    caps = captions.lines(words, sty.max_words)
    captions.write_srt(caps, render / f"{name}.srt")
    ass = render / f"{name}.ass"
    captions.write_ass(caps, ass, sty.w, sty.h, sty.cap_font, sty.accent, vertical)
    out = render / f"{name}.mp4"
    final_mix(silent, voice, music, ass, total, sty, out)
    return {"file": out.name, "seconds": round(audio.duration(out), 1), "captions": len(caps)}


def chapters(beats: list[dict]) -> list[dict]:
    out, seen = [], set()
    for b in beats:
        if b["section"] not in seen:
            seen.add(b["section"])
            out.append({"start": 0.0 if not out else b["start"], "section": b["section"],
                        "first_line": b["text"][:120]})
    return out


def run(channel: Channel, video_dir: Path, shorts: bool = True, long: bool = True, **_):
    meta = video.read_meta(video_dir)
    shots_path = video_dir / "assets" / "shots.json"
    if meta["status"] not in ("visuals", "rendered", "thumbnail", "scheduled") or not shots_path.exists():
        raise SystemExit(f"{video_dir.name}: visuals are not complete yet (status '{meta['status']}'). "
                         "Run the visuals stage and fix anything in assets/REVIEW.md first.")
    shots = json.loads(shots_path.read_text())
    tl = json.loads((video_dir / "audio" / "timeline.json").read_text())
    assets, render = video_dir / "assets", video_dir / "render"
    render.mkdir(exist_ok=True)
    number = int(video_dir.name.split("-")[0])
    music = channel.dir / "music" / meta["music"] if meta.get("music") else pick_music(channel, number)  # music: in video.yaml wins
    if music and not music.exists():
        raise SystemExit(f"{video_dir.name}: music file {music} is missing")

    kept = (meta.get("render") or {}).get("long")
    if not long and not (kept and (render / kept["file"]).exists()):
        raise SystemExit(f"{video_dir.name}: --shorts-only needs the long video rendered first")
    report = {"long": kept if not long else build(channel, shots["long"], video_dir / "audio" / "narration.wav",
                            [b["text"] for b in tl["beats"]], music, False, assets, render, "final"),
              "shorts": [], "music": music.name if music else None}
    (render / "chapters.json").write_text(json.dumps(chapters(tl["beats"]), indent=2, ensure_ascii=False))
    if shorts:
        for n, (sh_shots, sh) in enumerate(zip(shots["shorts"], tl.get("shorts", [])), 1):
            r = build(channel, sh_shots, video_dir / "audio" / sh["file"],
                      [b["text"] for b in sh["timeline"]], music, True, assets, render, f"short_{n}")
            r["title"] = sh["title"]
            report["shorts"].append(r)
    else:  # long video only: keep the Shorts already rendered on record, or the upload would skip them
        report["shorts"] = [r for r in (meta.get("render") or {}).get("shorts", []) if (render / r["file"]).exists()]

    lines = [f"# Render report: {video_dir.name}", "",
             f"- Long video: {report['long']['file']}, {report['long']['seconds'] / 60:.1f} min, "
             f"{report['long']['captions']} caption lines",
             f"- Music: {report['music'] or 'NONE (add tracks to the channel music/ folder)'}"]
    for s in report["shorts"]:
        warn = "  <-- over 60 s" if s["seconds"] > 60 else ""
        lines.append(f"- {s['file']}: {s['seconds']} s, \"{s['title']}\"{warn}")
    missing = sum(1 for s in shots["long"] if not (s.get("asset") or {}).get("file") and s["kind"] != "text")
    if missing:
        lines.append(f"- {missing} shots had no picture and show a plain card")
    (render / "REPORT.md").write_text("\n".join(lines) + "\n")
    video.set_status(video_dir, "rendered", render=report)
    return report
