import csv
import json

import pytest

from pipeline import config, sources, video
from pipeline.stages import visuals as vi


def test_licence_filter():
    assert sources.licence_ok("Public domain")
    assert sources.licence_ok("CC BY-SA 4.0")
    assert sources.licence_ok("CC0")
    assert not sources.licence_ok("CC BY-NC-SA 2.0")
    assert not sources.licence_ok("CC BY-ND 3.0")
    assert not sources.licence_ok("Fair use")
    assert not sources.licence_ok("")


def test_split_beats_shares_time_between_cues():
    beats = [{"section": "HOOK", "text": "x", "start": 0.0, "end": 9.0, "visuals": [
        {"kind": "archival", "query": "a", "on_screen": ""},
        {"kind": "map", "query": "b", "on_screen": "Mali"},
        {"kind": "text", "query": "c", "on_screen": "1324"}]},
        {"section": "HOOK", "text": "no cues here", "start": 9.5, "end": 12.0, "visuals": []}]
    shots = vi.split_beats(beats)
    assert [(s["start"], s["end"]) for s in shots] == [(0, 3), (3, 6), (6, 9.0), (9.5, 12.0)]
    assert shots[3]["kind"] == "ai"            # a paragraph with no cue still gets a picture


def hit(i, src="wikimedia_commons", media="image"):
    return {"source": src, "media_type": media, "id": f"id{i}", "title": f"t{i}", "download_url": f"u{i}",
            "page_url": "p", "author": "A", "licence": "CC BY 4.0", "licence_url": "l",
            "attribution": f"t{i} by A, CC BY 4.0, via Wikimedia Commons"}


@pytest.fixture
def voiced(tmp_path, monkeypatch):
    ch = config.load_channel("african-history")
    ch.dir = tmp_path
    (tmp_path / "videos").mkdir()
    d = video.create_video(ch, "Mansa Musa")
    m = video.read_meta(d); m.update(status="voiced", reviewed_by="me"); video.write_meta(d, m)
    cue = lambda k, q: {"kind": k, "query": q, "on_screen": ""}
    (d / "audio").mkdir(exist_ok=True)
    (d / "audio" / "timeline.json").write_text(json.dumps({"beats": [
        {"section": "HOOK", "text": "a", "start": 0, "end": 4, "visuals": [cue("archival", "Catalan Atlas"), cue("archival", "Mali empire")]},
        {"section": "ACT 1", "text": "b", "start": 4.5, "end": 8, "visuals": [cue("stock", "desert caravan")]},
        {"section": "ACT 1", "text": "c", "start": 8.4, "end": 10, "visuals": [cue("archival", "Catalan Atlas")]},
    ], "shorts": [{"timeline": [{"section": "S", "text": "d", "start": 0, "end": 3,
                                  "visuals": [cue("archival", "Catalan Atlas")]}]}]}))
    monkeypatch.setattr(sources, "commons_search", lambda q, **k: [hit(1), hit(2)])
    monkeypatch.setattr(sources, "download", lambda url: b"img")
    return ch, d


def test_run_dedupes_logs_licences_and_falls_back(voiced, monkeypatch):
    ch, d = voiced

    def no_pexels(q, **k):
        raise sources.SourceError("Pexels key missing")
    monkeypatch.setattr(sources, "pexels_videos", no_pexels)
    monkeypatch.setattr(sources, "pexels_photos", no_pexels)
    monkeypatch.setattr(sources, "ai_image", lambda p, m="": b"ai")

    r = vi.run(ch, d)
    shots = json.loads((d / "assets" / "shots.json").read_text())
    ids = [s["asset"]["id"] for s in shots["long"]]
    assert ids[0] == "id1" and ids[1] == "id2"            # different cues never share a file
    assert ids[3] == "id1"                                # same cue reuses its file
    assert shots["shorts"][0][0]["asset"]["id"] == "id1"
    assert shots["long"][2]["asset"]["source"] == "ai"    # stock failed -> AI
    assert shots["long"][2]["asset"]["fell_back_to_ai"]
    assert r == {"shots": 4, "missing": 0, "ai_made": 1, "errors": 2,
                 "clips_used": 0, "clip_todo": 1, "clip_problems": 0}
    rows = list(csv.DictReader(open(d / "assets" / "licences.csv")))
    assert {row["file"] for row in rows} == {s["asset"]["file"] for s in shots["long"]}
    assert "via Wikimedia Commons" in (d / "assets" / "credits.txt").read_text()
    m = video.read_meta(d)
    assert m["status"] == "visuals" and m["ai_imagery_realistic"] is True


def test_rerun_uses_cache(voiced, monkeypatch):
    ch, d = voiced
    monkeypatch.setattr(sources, "pexels_videos", lambda q, **k: [hit(9, "pexels", "video")])
    vi.run(ch, d)
    m = video.read_meta(d); m["status"] = "voiced"; video.write_meta(d, m)
    monkeypatch.setattr(sources, "download", lambda url: pytest.fail("should not download again"))
    vi.run(ch, d)


def test_missing_shot_keeps_status(voiced, monkeypatch):
    ch, d = voiced
    monkeypatch.setattr(sources, "commons_search", lambda q, **k: [])
    monkeypatch.setattr(sources, "pexels_videos", lambda q, **k: [])
    monkeypatch.setattr(sources, "pexels_photos", lambda q, **k: [])

    def broken(p, m=""):
        raise sources.SourceError("no key")
    monkeypatch.setattr(sources, "ai_image", broken)
    r = vi.run(ch, d)
    assert r["missing"] == 4
    assert video.read_meta(d)["status"] == "voiced"
    assert "Missing" in (d / "assets" / "REVIEW.md").read_text()


def add_clip(d, query, kind="stock", row=None, data=b"clip"):
    """Save a hand-made clip under the name CLIPS_TODO.md gives, with its clips.csv row."""
    clips = d / "clips"
    clips.mkdir(exist_ok=True)
    name = vi.clip_name(query, vi.shot_key(kind, query))
    (clips / name).write_bytes(data)
    full = {"file": name, "tool": "Google Flow", "plan": "Free", "commercial_use": "yes",
            "made_on": "2026-12-12", "prompt": "camels crossing dunes at dusk", "notes": ""}
    if row is not None:
        full.update(row)
    sheet = clips / "clips.csv"
    new = not sheet.exists()
    with open(sheet, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=vi.CLIP_COLUMNS)
        if new:
            w.writeheader()
        w.writerow(full)
    return name


def no_stock(monkeypatch):
    monkeypatch.setattr(sources, "pexels_videos", lambda q, **k: [])
    monkeypatch.setattr(sources, "pexels_photos", lambda q, **k: [])
    monkeypatch.setattr(sources, "ai_image", lambda p, m="": b"ai")


def test_todo_lists_ai_stills_and_creates_sheet(voiced, monkeypatch):
    ch, d = voiced
    no_stock(monkeypatch)
    r = vi.run(ch, d)
    assert r["clip_todo"] == 1
    todo = (d / "clips" / "CLIPS_TODO.md").read_text()
    assert vi.clip_name("desert caravan", vi.shot_key("stock", "desert caravan")) in todo
    assert "desert caravan" in todo and "commercial_use" in todo
    assert (d / "clips" / "clips.csv").read_text().strip() == ",".join(vi.CLIP_COLUMNS)


def test_hand_clip_replaces_ai_still_and_is_logged(voiced, monkeypatch):
    ch, d = voiced
    no_stock(monkeypatch)
    vi.run(ch, d)                                         # first run: AI still for the stock cue
    name = add_clip(d, "desert caravan")
    m = video.read_meta(d); m["status"] = "voiced"; video.write_meta(d, m)
    r = vi.run(ch, d)
    shot = json.loads((d / "assets" / "shots.json").read_text())["long"][2]
    a = shot["asset"]
    assert a["source"] == "hand_clip" and a["media_type"] == "video" and not a["fell_back_to_ai"]
    assert (d / "assets" / a["file"]).read_bytes() == b"clip"
    assert r["clips_used"] == 1 and r["clip_todo"] == 0
    row = next(x for x in csv.DictReader(open(d / "assets" / "licences.csv")) if x["file"] == a["file"])
    assert "Google Flow" in row["licence"] and "Free plan" in row["licence"]
    assert video.read_meta(d)["ai_imagery_realistic"] is True
    assert name not in (d / "clips" / "CLIPS_TODO.md").read_text()


@pytest.mark.parametrize("row,problem", [
    ({"commercial_use": "no"}, "commercial_use"),
    ({"tool": ""}, "fill in tool"),
])
def test_clip_without_paperwork_is_not_used(voiced, monkeypatch, row, problem):
    ch, d = voiced
    no_stock(monkeypatch)
    add_clip(d, "desert caravan", row=row)
    r = vi.run(ch, d)
    shot = json.loads((d / "assets" / "shots.json").read_text())["long"][2]
    assert shot["asset"]["source"] == "ai"
    assert r["clips_used"] == 0 and r["clip_problems"] == 1
    assert problem in (d / "assets" / "REVIEW.md").read_text()
    assert problem in (d / "clips" / "CLIPS_TODO.md").read_text()


def test_clip_without_row_or_code_is_flagged(voiced, monkeypatch):
    ch, d = voiced
    no_stock(monkeypatch)
    (d / "clips").mkdir()
    (d / "clips" / "my-clip.mp4").write_bytes(b"x")
    (d / "clips" / ("caravan-" + vi.shot_key("stock", "desert caravan") + ".mp4")).write_bytes(b"x")
    r = vi.run(ch, d)
    todo = (d / "clips" / "CLIPS_TODO.md").read_text()
    assert r["clip_problems"] == 2 and r["clips_used"] == 0
    assert "does not end in a shot code" in todo and "no row in clips.csv" in todo


def test_removing_clip_row_stops_using_cached_clip(voiced, monkeypatch):
    ch, d = voiced
    no_stock(monkeypatch)
    add_clip(d, "desert caravan")
    assert vi.run(ch, d)["clips_used"] == 1
    (d / "clips" / "clips.csv").write_text(",".join(vi.CLIP_COLUMNS) + "\n")
    m = video.read_meta(d); m["status"] = "voiced"; video.write_meta(d, m)
    r = vi.run(ch, d)
    shot = json.loads((d / "assets" / "shots.json").read_text())["long"][2]
    assert shot["asset"]["source"] == "ai" and r["clips_used"] == 0


def test_clip_cue_falls_back_to_ai_until_made(voiced, monkeypatch):
    ch, d = voiced
    no_stock(monkeypatch)
    tl = json.loads((d / "audio" / "timeline.json").read_text())
    tl["beats"][1]["visuals"] = [{"kind": "clip", "query": "Mansa Musa's caravan crossing the Sahara",
                                  "on_screen": ""}]
    (d / "audio" / "timeline.json").write_text(json.dumps(tl))
    vi.run(ch, d)
    shots = json.loads((d / "assets" / "shots.json").read_text())["long"]
    assert shots[2]["asset"]["source"] == "ai" and shots[2]["asset"]["fell_back_to_ai"]
    todo = (d / "clips" / "CLIPS_TODO.md").read_text()
    assert "(clip cue)" in todo and "Sahara" in todo
    add_clip(d, "Mansa Musa's caravan crossing the Sahara", kind="clip")
    m = video.read_meta(d); m["status"] = "voiced"; video.write_meta(d, m)
    vi.run(ch, d)
    shots = json.loads((d / "assets" / "shots.json").read_text())["long"]
    assert shots[2]["asset"]["source"] == "hand_clip"


def test_clips_todo_names_happywan_length_and_cost(voiced, monkeypatch):
    ch, d = voiced
    no_stock(monkeypatch)
    tl = json.loads((d / "audio" / "timeline.json").read_text())
    tl["beats"][1]["visuals"] = [{"kind": "clip", "query": "caravan at dawn", "on_screen": ""}]
    (d / "audio" / "timeline.json").write_text(json.dumps(tl))
    vi.run(ch, d)
    todo = (d / "clips" / "CLIPS_TODO.md").read_text()
    assert "HappyWan in vidIQ" in todo and "model happywan, 720p" in todo
    assert "- Length: 4 s · Shape: 16:9" in todo and "credits at 140 per 10 seconds" in todo


def test_clip_seconds_is_rounded_up_and_bounded():
    assert vi.clip_seconds({"start": 0, "end": 1.2}) == 4
    assert vi.clip_seconds({"start": 3, "end": 9.1}) == 7
    assert vi.clip_seconds({"start": 0, "end": 40}) == 15


def test_commons_busy_is_retried_then_reported(monkeypatch):
    class R:
        def __init__(self, body): self.body = body
        def raise_for_status(self): pass
        def json(self): return self.body
    busy = {"error": {"code": "cirrussearch-too-busy-error", "info": "busy"}}
    replies = [R(busy), R({"query": {"pages": {}}})]
    monkeypatch.setattr(sources, "_polite_get", lambda *a, **k: replies.pop(0))
    monkeypatch.setattr(sources.time, "sleep", lambda s: None)
    assert sources.commons_search("x") == []                     # busy once, then answered
    monkeypatch.setattr(sources, "_polite_get", lambda *a, **k: R(busy))
    with pytest.raises(sources.SourceError, match="too-busy"):
        sources.commons_search("x")                              # still busy: said, not silent
