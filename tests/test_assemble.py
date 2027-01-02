import json
import subprocess
from pathlib import Path
from types import SimpleNamespace

import pytest

from pipeline import audio, captions, config, video
from pipeline.stages import assemble as asm


def ff(*args):
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args], check=True)


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height",
                        "-of", "json", str(path)], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)["streams"]


def test_frame_spans_cover_whole_track():
    shots = [{"start": 0.2}, {"start": 3.0}, {"start": 3.5}]
    spans = asm.frame_spans(shots, 6.0)
    assert spans == [90, 15, 75] and sum(spans) == 180


def test_caption_lines_break_on_sentences_and_length():
    w = lambda t, s: {"word": t, "start": s, "end": s + 0.2}
    words = [w("In", 0), w("1324,", .3), w("a", .6), w("king", .9), w("left.", 1.2),
             w("He", 1.6), w("carried", 1.9), w("so", 2.2), w("much", 2.5), w("gold", 2.8), w("that", 3.1), w("cities", 3.4)]
    caps = captions.lines(words, max_words=4)
    assert [c["text"] for c in caps] == ["In 1324, a king", "left.", "He carried so much", "gold that cities"]


@pytest.fixture
def ready(tmp_path, monkeypatch):
    ch = config.load_channel("business-money-docs")
    ch.cfg = json.loads(json.dumps(ch.cfg))
    ch.cfg["style"]["render_preset"] = "ultrafast"
    ch.dir = tmp_path
    for sub in ("videos", "music"):
        (tmp_path / sub).mkdir()
    d = video.create_video(ch, "Nokia")
    a, au = d / "assets", d / "audio"
    ff("-f", "lavfi", "-i", "testsrc=s=800x1200", "-frames:v", "1", str(a / "tall.jpg"))
    ff("-f", "lavfi", "-i", "testsrc2=s=1600x900", "-frames:v", "1", str(a / "wide.jpg"))
    ff("-f", "lavfi", "-i", "testsrc=s=1280x720:r=25", "-t", "1", str(a / "clip.mp4"))
    ff("-f", "lavfi", "-i", "sine=f=300:r=44100", "-t", "4", "-ac", "1", str(au / "narration.wav"))
    ff("-f", "lavfi", "-i", "sine=f=400:r=44100", "-t", "2", "-ac", "1", str(au / "short_1.wav"))
    ff("-f", "lavfi", "-i", "sine=f=500:r=44100", "-t", "3", str(tmp_path / "music" / "bed.mp3"))
    asset = lambda f, t: {"file": f, "media_type": t, "id": f}
    long = [
        {"kind": "archival", "query": "q1", "on_screen": "2007", "start": 0, "end": 1, "asset": asset("tall.jpg", "image")},
        {"kind": "stock", "query": "q2", "on_screen": "", "start": 1, "end": 2.5, "asset": asset("clip.mp4", "video")},
        {"kind": "text", "query": "$250 billion", "on_screen": "$250 billion", "start": 2.5, "end": 3.2,
         "asset": {"source": "none", "media_type": "text", "id": "t", "file": None}},
        {"kind": "ai", "query": "q4", "on_screen": "", "start": 3.2, "end": 4, "asset": asset("wide.jpg", "image")},
    ]
    (a / "shots.json").write_text(json.dumps({"long": long, "shorts": [[
        {"kind": "archival", "query": "q1", "on_screen": "", "start": 0, "end": 2, "asset": asset("wide.jpg", "image")}]]}))
    beat = lambda s, t, st, en: {"section": s, "text": t, "start": st, "end": en, "visuals": []}
    (au / "timeline.json").write_text(json.dumps({"beats": [
        beat("HOOK", "In 2007 Nokia sold half the phones on Earth.", 0, 2),
        beat("ACT 1", "Then Apple arrived.", 2.3, 4)],
        "shorts": [{"title": "S1", "file": "short_1.wav", "timeline": [beat("S1", "Nokia fell.", 0, 2)]}]}))
    m = video.read_meta(d); m.update(status="visuals", reviewed_by="me"); video.write_meta(d, m)
    monkeypatch.setattr(captions, "transcribe", lambda path, hint="": [
        {"word": "In", "start": 0.1, "end": 0.3}, {"word": "2007", "start": 0.3, "end": 0.8},
        {"word": "Nokia.", "start": 0.8, "end": 1.4}])
    return ch, d


def test_full_render(ready):
    ch, d = ready
    r = asm.run(ch, d)
    final, short = d / "render" / "final.mp4", d / "render" / "short_1.mp4"
    s = probe(final)
    assert {"codec_type": "video", "width": 1920, "height": 1080} in s
    assert any(x["codec_type"] == "audio" for x in s)
    assert audio.duration(final) == pytest.approx(4 + asm.TAIL + asm.END_SCREEN, abs=0.15)   # end screen hold
    assert audio.duration(short) == pytest.approx(2 + asm.TAIL, abs=0.15)                   # Shorts: no hold
    assert {"codec_type": "video", "width": 1080, "height": 1920} in probe(short)
    assert r["music"] == "bed.mp3" and len(r["shorts"]) == 1
    assert "2007" in (d / "render" / "final.srt").read_text()
    ch_ = json.loads((d / "render" / "chapters.json").read_text())
    assert [c["start"] for c in ch_] == [0.0, 2.3]
    assert video.read_meta(d)["status"] == "rendered"
    assert asm.run(ch, d, shorts=False)["shorts"] == r["shorts"]  # a long-only rebuild keeps the Shorts on record


def test_shorts_only_keeps_the_long_video(ready, monkeypatch):
    ch, d = ready
    with pytest.raises(SystemExit):
        asm.run(ch, d, long=False)
    monkeypatch.setattr(asm, "build", lambda *a: (a[7] / f"{a[8]}.mp4").write_text(a[8]) and {"file": f"{a[8]}.mp4", "seconds": 4, "captions": 1})
    asm.run(ch, d)
    (d / "render" / "final.mp4").write_text("untouched")
    r = asm.run(ch, d, long=False)
    assert (d / "render" / "final.mp4").read_text() == "untouched"
    assert r["long"]["file"] == "final.mp4" and len(r["shorts"]) == 1


def test_refuses_before_visuals(ready):
    ch, d = ready
    m = video.read_meta(d); m["status"] = "voiced"; video.write_meta(d, m)
    with pytest.raises(SystemExit):
        asm.run(ch, d)


def test_captions_take_spelling_from_script():
    from pipeline import captions
    heard = [{"word": w, "start": i * 0.5, "end": i * 0.5 + 0.4}
             for i, w in enumerate("a small town called Torret . Cartoon moved".split())]
    words = captions.align_to_script(heard, ["A small town called Torit. Khartoum moved"])
    assert [w["word"] for w in words] == ["A", "small", "town", "called", "Torit.", "Khartoum", "moved"]
    assert all(b["start"] >= a["start"] for a, b in zip(words, words[1:]))


def test_captions_fill_in_words_whisper_skipped():
    from pipeline import captions
    heard = [{"word": w, "start": i, "end": i + 0.5} for i, w in enumerate(["soldiers", "of", "the", "days"])]
    words = captions.align_to_script(heard, ["soldiers of the Equatoria Corps mutinied in the following days"])
    assert " ".join(w["word"] for w in words) == "soldiers of the Equatoria Corps mutinied in the following days"
    assert all(b["start"] >= a["start"] for a, b in zip(words, words[1:]))


def test_long_titles_wrap_to_fit_the_frame():
    from pipeline.stages.assemble import _fit
    text, size = _fit("Comprehensive Peace Agreement", 108, 1920)
    per_line = int(1920 * 0.86 / (size * 0.6))
    assert all(len(line) <= per_line for line in text.split("\n"))
    assert _fit("Together", 108, 1920) == ("Together", 108)


def test_caption_lines_never_overlap(tmp_path):
    import re
    from pipeline import captions
    caps = [{"text": "one", "start": 0.0, "end": 1.0}, {"text": "two", "start": 1.0, "end": 2.0}]
    out = tmp_path / "c.ass"
    captions.write_ass(caps, out, 1920, 1080, "Inter", "#FFCC00", False)
    times = re.findall(r"Dialogue: 0,([^,]+),([^,]+),", out.read_text())
    assert times[0][1] <= times[1][0]


def test_wrapped_titles_are_balanced():
    from pipeline.stages.assemble import _fit
    text, _ = _fit("Two cobras: Egypt and Kush", 108, 1920)
    lines = text.split("\n")
    if len(lines) == 2:
        assert abs(len(lines[0]) - len(lines[1])) <= 6


def test_title_cards_borrow_the_nearest_still():
    from pipeline.stages.assemble import with_backdrops
    img = lambda f: {"kind": "ai", "asset": {"file": f, "media_type": "image"}}
    shots = [img("a.jpg"), {"kind": "text", "query": "Title"}, img("b.jpg"),
             {"kind": "text", "query": "Opening"}]
    out = with_backdrops([{"kind": "text", "query": "First"}] + shots)
    assert out[0]["backdrop"] == "a.jpg"        # nothing before: takes the one after
    assert out[2]["backdrop"] == "a.jpg"        # prefers the picture before
    assert out[4]["backdrop"] == "b.jpg"
    assert "backdrop" not in shots[1]            # input left unchanged


def test_title_cards_prefer_a_scene_to_a_map():
    from pipeline.stages.assemble import with_backdrops
    pic = lambda kind, f: {"kind": kind, "asset": {"file": f, "media_type": "image"}}
    out = with_backdrops([pic("ai", "scene.jpg"), pic("map", "map.png"), {"kind": "text", "query": "T"}])
    assert out[2]["backdrop"] == "scene.jpg"
    out = with_backdrops([pic("map", "map.png"), {"kind": "text", "query": "T"}])
    assert out[1]["backdrop"] == "map.png"


def test_interrupted_render_leaves_no_shot_to_reuse(tmp_path, monkeypatch):
    sty = SimpleNamespace(w=1920, h=1080, vertical=False, bg="black", accent="white", title_font="f")
    shot = {"kind": "text", "query": "", "on_screen": ""}

    def stopped(cmd):
        Path(cmd[-1]).write_bytes(b"half")
        raise KeyboardInterrupt

    monkeypatch.setattr(asm.audio, "run", stopped)
    with pytest.raises(KeyboardInterrupt):
        asm.render_shot(shot, 25, 0, sty, tmp_path, tmp_path)
    monkeypatch.setattr(asm.audio, "run", lambda cmd: Path(cmd[-1]).write_bytes(b"whole"))
    assert asm.render_shot(shot, 25, 0, sty, tmp_path, tmp_path).read_bytes() == b"whole"


def test_build_refuses_pictures_shorter_than_sound(tmp_path, monkeypatch):
    lengths = {"voice.wav": 10.0, "silent.mp4": 3.0}
    monkeypatch.setattr(asm, "Style", lambda ch, vertical: None)
    monkeypatch.setattr(asm, "render_track", lambda *a: Path("silent.mp4"))
    monkeypatch.setattr(asm.audio, "duration", lambda p: lengths[Path(p).name])
    with pytest.raises(RuntimeError, match="pictures run 3.0s"):
        asm.build(None, [], Path("voice.wav"), [], None, True, tmp_path, tmp_path, "short_1")


def test_pace_shortens_cards_and_reframes_long_stills():
    img = {"file": "a.jpg", "media_type": "image"}
    shots = [{"kind": "ai", "query": "q", "on_screen": "Cap", "start": 0.4, "asset": img},
             {"kind": "text", "query": "Title", "on_screen": "Sub", "start": 20.0},
             {"kind": "map", "query": "m", "start": 42.0, "asset": {"file": "m.png", "media_type": "image"}},
             {"kind": "text", "query": "", "on_screen": "", "start": 70.0}]
    out = asm.pace(asm.with_backdrops(shots), 90.0)
    assert [(s["kind"], round(s["start"], 1), s.get("close", False)) for s in out] == [
        ("ai", 0.0, False), ("ai", 10.0, True), ("text", 20.0, False), ("ai", 26.0, True), ("ai", 34.0, False),
        ("map", 42.0, False), ("text", 70.0, False)]
    assert [s.get("on_screen") for s in out[:2]] == ["Cap", ""]      # caption shows once
    assert sum(asm.frame_spans(out, 90.0)) == 90 * asm.FPS


def test_title_cards_keep_both_lines():
    assert asm.card_lines({"query": "98.83%", "on_screen": "for independence"}) == ("98.83%", "for independence")
    assert asm.card_lines({"query": "Mansa Musa, ruler of Mali", "on_screen": "Mansa Musa"})[1] == ""
    assert asm.card_lines({"query": "", "on_screen": "Only"}) == ("Only", "")


def test_wrapped_titles_never_split_a_word():
    for words in ("Two languages, one root", "Comprehensive Peace Agreement"):
        text, _ = asm._fit(words, 134, 1080)
        assert text.split() == words.split()


def test_card_waits_for_its_cue():
    shots = [{"kind": "ai", "query": "q", "start": 0.0, "asset": {"file": "a.jpg", "media_type": "image"}},
             {"kind": "text", "query": "2 million", "on_screen": "", "start": 8.0, "cue": 15.0}]
    out = asm.pace(asm.with_backdrops(shots), 30.0)
    assert [(s["kind"], s["start"]) for s in out[:4]] == [("ai", 0.0), ("ai", 8.0), ("text", 15.0), ("ai", 21.0)]


def test_wide_close_ups_keep_the_top_of_the_picture(tmp_path):
    """A head at the very top of a picture stays in frame, for wide and upright pictures."""
    from PIL import Image
    sty = SimpleNamespace(w=320, h=180, vertical=False, bg="#111111", accent="#FFCC00", title_font="x")
    for name, size in (("wide", (640, 360)), ("tall", (400, 600))):
        im = Image.new("RGB", size, "blue")
        im.paste("red", (0, int(size[1] * 0.06), size[0], int(size[1] * 0.12)))
        im.save(tmp_path / f"{name}.png")
        shot = {"kind": "ai", "close": True, "asset": {"file": f"{name}.png", "media_type": "image"}}
        for idx in range(4):
            seg = asm.render_shot(shot, 10, idx, sty, tmp_path, tmp_path)
            for frame in (0, 9):
                ff("-i", str(seg), "-vf", f"select=eq(n\\,{frame})", "-frames:v", "1", str(tmp_path / "f.png"))
                px = Image.open(tmp_path / "f.png").convert("RGB")
                assert any(r > 150 and b < 90 for r, _, b in (px.getpixel((160, y)) for y in range(30)))


def test_cards_sit_over_footage_and_reused_clips_carry_on(tmp_path):
    ff("-f", "lavfi", "-i", "color=red:s=320x180:r=30:d=10", str(tmp_path / "a.mp4"))
    clip = {"file": "a.mp4", "media_type": "video"}
    shots = [{"kind": "stock", "start": 0, "asset": clip},
             {"kind": "text", "query": "2007", "on_screen": "", "start": 4, "asset": {"file": None}}]
    paced = asm.pace(asm.with_backdrops(shots), 16)
    assert [s["start"] for s in paced] == [0, 4, 10] and paced[1]["backdrop"] == "a.mp4"
    out = asm.seek_clips(paced, asm.frame_spans(paced, 16), tmp_path)
    assert [s["seek"] for s in out] == [0, 4, 0]      # 10 s in, a 10 s clip is back at its start
    sty = SimpleNamespace(w=320, h=180, vertical=False, bg="#111111", accent="#FFCC00",
                          title_font=asm.FONTS / "Inter-Bold.otf")
    seg = asm.render_shot(out[1], 30, 1, sty, tmp_path, tmp_path)
    assert abs(audio.duration(seg) - 1) < 0.1


def test_vertical_crop_follows_the_subject(tmp_path):
    ff("-f", "lavfi", "-i", "color=black:s=1600x900:d=1", "-vf", "drawbox=x=0:w=300:h=900:color=white:t=fill",
       str(tmp_path / "left.mp4"))
    sty = asm.Style(config.load_channel("business-money-docs"), vertical=True)

    def brightness(**extra):
        shot = {"kind": "stock", "on_screen": "", "asset": {"file": "left.mp4", "media_type": "video"}, **extra}
        seg = asm.render_shot(shot, 5, 0, sty, tmp_path, tmp_path)
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(seg), "-frames:v", "1", "-vf", "scale=1:1",
                              "-pix_fmt", "gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        return raw[0]
    assert brightness() < 40 and brightness(focus=0.1) > 100
