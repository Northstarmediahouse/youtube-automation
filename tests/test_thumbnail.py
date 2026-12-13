import io
import json

import pytest
from PIL import Image

from pipeline import config, sources, video
from pipeline.stages import thumbnail as th


def png(color, size=(1536, 1024)):
    b = io.BytesIO(); Image.new("RGB", size, color).save(b, "PNG"); return b.getvalue()


@pytest.fixture
def vid(tmp_path):
    ch = config.load_channel("business-money-docs")
    ch.dir = tmp_path
    (tmp_path / "videos").mkdir()
    d = video.create_video(ch, "Nokia")
    m = video.read_meta(d)
    m.update(status="rendered", reviewed_by="me", title="How Nokia Lost $250 Billion",
             idea={"thumbnail_concept": "a cracked phone on a dark desk"})
    video.write_meta(d, m)
    return ch, d


def test_three_versions_with_claude_text(vid, monkeypatch):
    ch, d = vid
    monkeypatch.setattr(th.llm, "generate_json", lambda *a, **k: {"options": [
        {"text": "From 50% to 0", "accent_word": "0"},
        {"text": "They Saw It Coming", "accent_word": "Coming"},
        {"text": "One Bad Bet", "accent_word": "Bad"}]})
    monkeypatch.setattr(sources, "ai_image", lambda p, m="": png("#335577"))
    r = th.run(ch, d)
    for k in "ABC":
        p = d / "thumbnails" / f"{k}.jpg"
        im = Image.open(p)
        assert im.size == (1280, 720) and p.stat().st_size < 2_000_000
    assert Image.open(d / "thumbnails" / "preview.jpg").width > 1000
    m = video.read_meta(d)
    assert m["status"] == "thumbnail" and m["thumbnails"]["B"]["text"] == "They Saw It Coming"
    assert r["errors"] == []


def test_falls_back_to_video_picture(vid, monkeypatch):
    ch, d = vid
    Image.new("RGB", (1600, 900), "#884422").save(d / "assets" / "hook.jpg")
    (d / "assets" / "shots.json").write_text(json.dumps({"long": [
        {"section": "ACT 1", "start": 9, "asset": {"media_type": "video", "file": "x.mp4"}},
        {"section": "HOOK", "start": 1, "asset": {"media_type": "image", "file": "hook.jpg"}}]}))

    def broken(p, m=""):
        raise sources.SourceError("no key")
    monkeypatch.setattr(sources, "ai_image", broken)
    r = th.run(ch, d, texts=["Gone In 5 Years"])
    assert list(r["thumbnails"]) == ["A"] and "AI background failed" in r["errors"][0]
    px = Image.open(d / "thumbnails" / "A.jpg").getpixel((1200, 360))
    assert px[0] > px[2]                              # right side shows the brown hook picture


def test_long_text_still_fits():
    from PIL import ImageDraw
    img = Image.new("RGB", (1280, 720))
    font, lines = th._fit_font(ImageDraw.Draw(img), "The Richest Man Who Ever Lived",
                               th.FONTS / "Inter-Bold.otf", 660, 446)
    assert len(lines) <= 3


def test_draft_uses_saved_texts_and_own_background(vid):
    ch, d = vid
    m = video.read_meta(d)
    m.update(status="scripted", reviewed_by=None, thumbnail_texts=[
        {"text": "50% to 3%", "accent_word": "3%"}, {"text": "They Saw It Coming", "accent_word": "Coming"}])
    video.write_meta(d, m)
    with pytest.raises(SystemExit):
        th.run(ch, d)                                   # not approved, no --draft
    (d / "thumbnails").mkdir()
    Image.new("RGB", (1280, 720), "#2266aa").save(d / "thumbnails" / "background.jpg")
    r = th.run(ch, d, draft=True)                       # no Claude, no AI image needed
    assert [t["text"] for t in r["thumbnails"].values()] == ["50% to 3%", "They Saw It Coming"]
    assert Image.open(d / "thumbnails" / "A.jpg").getpixel((1200, 360))[2] > 120
    assert video.read_meta(d)["status"] == "scripted"
