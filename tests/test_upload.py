import json
from datetime import datetime, timedelta, timezone

import httplib2
import pytest
import yaml
from googleapiclient.errors import HttpError

from pipeline import config, video
from pipeline.stages import upload as up


QW_ID = "UCLb1d_XFiUx65Z84dCExm-w"


class Req:
    def __init__(self, fn):
        self.fn = fn

    def execute(self):
        return self.fn()

    def next_chunk(self):
        return None, self.fn()


class FakeYT:
    """Records calls; `fail_on` makes the Nth video insert hit the daily quota."""

    def __init__(self, handle, fail_on=None, cid=None):
        self.handle, self.fail_on, self.calls, self.n = handle, fail_on, [], 0
        self.cid = cid or (QW_ID if handle.lower() == "@quietwealthnsmh" else "UCsomeOtherChannel0000000")

    def channels(self):
        return self

    def list(self, **k):
        return Req(lambda: {"items": [{"id": self.cid, "snippet": {"customUrl": self.handle, "title": "x"}}]})

    def videos(self):
        return self

    def insert(self, part, body, media_body):
        def go():
            if "videoId" in body.get("snippet", {}):          # captions().insert
                self.calls.append(("captions", body["snippet"]["videoId"]))
                return {}
            self.n += 1
            if self.n == self.fail_on:
                raise HttpError(httplib2.Response({"status": 403}),
                                json.dumps({"error": {"errors": [{"reason": "quotaExceeded"}]}}).encode())
            self.calls.append(("video", media_body._filename.split("/")[-1], body))
            return {"id": f"vid{self.n}"}
        return Req(go)

    def thumbnails(self):
        return self

    def set(self, videoId, media_body):
        return Req(lambda: self.calls.append(("thumb", videoId)) or {})

    def captions(self):
        return self


@pytest.fixture
def ready(tmp_path, monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    ch = config.load_channel("business-money-docs")
    ch.dir = tmp_path
    (tmp_path / "videos").mkdir()
    d = video.create_video(ch, "Nokia")
    for f in ("final.mp4", "short_1.mp4", "short_2.mp4"):
        (d / "render" / f).write_bytes(b"\0" * 100)
    (d / "render" / "final.srt").write_text("1\n00:00:00,000 --> 00:00:02,000\nHi\n")
    (d / "thumbnails").mkdir()
    for k in "ABC":
        (d / "thumbnails" / f"{k}.jpg").write_bytes(b"\xff\xd8")
    (d / "render" / "chapters.json").write_text(json.dumps([
        {"start": 0.0, "section": "HOOK", "first_line": "In 2007 Nokia sold half the phones on Earth."},
        {"start": 4.0, "section": "SETUP", "first_line": "Too short to be a chapter."},
        {"start": 60.0, "section": "ACT 1", "first_line": "The rubber boot company that became a giant."},
        {"start": 300.0, "section": "ACT 2", "first_line": "Then Apple walked on stage."},
        {"start": 595.0, "section": "OUTRO", "first_line": "Build quietly."}]))
    (d / "assets" / "credits.txt").write_text("Image and footage credits:\nPhoto by A (Pexels)\n")
    m = video.read_meta(d)
    m.update(status="thumbnail", reviewed_by="me", title="How Nokia Lost <Everything>",
             hook="Nokia owned the phone market.", sources=["https://example.org/nokia"],
             idea={"search_keywords": ["nokia downfall", "nokia story"]},
             render={"long": {"file": "final.mp4", "seconds": 600.0},
                     "shorts": [{"file": "short_1.mp4", "title": "The boot company"},
                                {"file": "short_2.mp4", "title": "Apple on stage"}]})
    video.write_meta(d, m)
    return ch, d


def future(days=10):
    return (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%d")


def test_chapter_rules():
    ch = [{"start": 0, "title": "a"}, {"start": 5, "title": "b"}, {"start": 30, "title": "c"},
          {"start": 90, "title": "d"}, {"start": 595, "title": "e"}]
    assert [c["title"] for c in up.usable_chapters(ch, 600)] == ["a", "c", "d"]
    assert up.usable_chapters(ch[:2], 600) == []          # under 3 chapters: none
    assert up.stamp(3725) == "1:02:05" and up.stamp(65) == "1:05"


def test_tags_fit_limit():
    tags = up.fit_tags([f"long search phrase number {i}" for i in range(40)] + ["a<b>"])
    assert sum(len(t) + 3 for t in tags) <= 520 and all("<" not in t for t in tags)


def test_when_and_shorts_schedule():
    ch = config.load_channel("african-history")
    dt = up.parse_when("2027-01-05", ch)
    assert up.iso(dt) == "2027-01-05T17:00:00Z"
    when, shorts = up.schedule(ch, dt, 4)
    assert shorts == ["2027-01-06T17:00:00Z", "2027-01-07T17:00:00Z",
                      "2027-01-08T17:00:00Z", "2027-01-09T17:00:00Z"]
    assert up.schedule(ch, None, 2) == (None, [None, None])


def test_prepare_writes_text_and_studio(ready):
    ch, d = ready
    r = up.run(ch, d, when=future(), prepare_only=True)
    data = yaml.safe_load((d / "upload" / "youtube.yaml").read_text())
    desc = data["video"]["description"]
    assert data["video"]["title"] == "How Nokia Lost Everything"           # < > removed
    assert "0:00 Intro" in desc and "1:00 The rubber boot company that became" in desc
    assert "0:04" not in desc and "9:55" not in desc                      # too-short chapters dropped
    assert "Not financial advice" in desc and "https://example.org/nokia" in desc
    assert "Photo by A (Pexels)" in desc
    assert "{FULL_VIDEO}" in data["shorts"][0]["description"]
    studio = (d / "upload" / "STUDIO.md").read_text()
    assert "Not made for kids" in studio and "Schedule: **" in studio and "short_2.mp4" in studio
    assert r["problems"] == [] and video.read_meta(d)["publish_at"] == r["publish_at"]


def test_edits_in_yaml_are_kept(ready):
    ch, d = ready
    up.run(ch, d, prepare_only=True)
    p = d / "upload" / "youtube.yaml"
    data = yaml.safe_load(p.read_text())
    data["video"]["title"] = "My own title"
    p.write_text(yaml.safe_dump(data))
    up.run(ch, d, prepare_only=True)
    assert yaml.safe_load(p.read_text())["video"]["title"] == "My own title"


def test_refuses_public_schedule_when_locked(ready):
    ch, d = ready
    ch.cfg["upload"]["api_audited"] = False
    with pytest.raises(SystemExit, match="STUDIO.md"):
        up.run(ch, d, when=future(), yt=FakeYT("@quietwealthnsmh"))


def test_refuses_wrong_channel(ready):
    ch, d = ready
    with pytest.raises(SystemExit, match="Signed in to @chroniclesofmotherland"):
        up.run(ch, d, private=True, yt=FakeYT("@chroniclesofmotherland"))


def test_channel_checked_by_id_when_known(ready):
    ch, d = ready
    assert ch.cfg["channel_id"] == QW_ID
    # A renamed handle still passes: the channel ID is what counts.
    up.check_channel(FakeYT("@renamed", cid=QW_ID), ch)
    # The right handle on a different channel is refused.
    with pytest.raises(SystemExit, match="UCsomeOther"):
        up.check_channel(FakeYT("@quietwealthnsmh", cid="UCsomeOther000"), ch)


def test_channel_checked_by_handle_without_id(ready, monkeypatch):
    ch, d = ready
    monkeypatch.delitem(ch.cfg, "channel_id")
    up.check_channel(FakeYT("@QuietWealthNSMH", cid="UCanything"), ch)
    with pytest.raises(SystemExit, match="Signed in to @renamed"):
        up.check_channel(FakeYT("@renamed", cid=QW_ID), ch)


def test_refuses_past_time(ready):
    ch, d = ready
    ch.cfg["upload"]["api_audited"] = True
    with pytest.raises(SystemExit, match="past"):
        up.run(ch, d, when="2020-01-01", yt=FakeYT("@quietwealthnsmh"))


def test_full_upload_then_resume_after_quota(ready):
    ch, d = ready
    ch.cfg["upload"]["api_audited"] = True
    yt = FakeYT("@QuietWealthNSMH", fail_on=3)             # 3rd video insert = 2nd Short
    r = up.run(ch, d, when=future(), yt=yt)
    assert r["stopped"] and "carries on" in r["stopped"]
    m = video.read_meta(d)
    assert m["upload"]["video_id"] == "vid1" and len(m["upload"]["shorts"]) == 1
    assert m["status"] == "thumbnail"

    kinds = [c[0] for c in yt.calls]
    assert kinds == ["video", "thumb", "captions", "video"]
    body = yt.calls[0][2]
    assert body["status"]["privacyStatus"] == "private" and body["status"]["publishAt"].endswith("15:00:00Z")
    assert body["status"]["selfDeclaredMadeForKids"] is False
    assert "https://youtu.be/vid1" in yt.calls[3][2]["snippet"]["description"]

    yt2 = FakeYT("@QuietWealthNSMH")
    r2 = up.run(ch, d, yt=yt2)                               # same schedule, from video.yaml
    assert [c[0] for c in yt2.calls] == ["video"] and r2["uploaded"] == ["short_2.mp4"]
    m = video.read_meta(d)
    assert m["status"] == "scheduled" and m["youtube_id"] == "vid1" and len(m["upload"]["shorts"]) == 2
    assert m["upload"]["shorts"][1]["publish_at"] > m["upload"]["shorts"][0]["publish_at"]


def test_private_test_upload_before_audit(ready):
    ch, d = ready
    yt = FakeYT("@quietwealthnsmh")
    r = up.run(ch, d, private=True, shorts=False, captions=False, thumb="b", yt=yt)
    assert "publishAt" not in yt.calls[0][2]["status"] and r["publish_at"] is None
    assert yt.calls[1] == ("thumb", "vid1")
    m = video.read_meta(d)
    assert m["status"] == "thumbnail" and m["upload"]["thumbnail"] == "B.jpg"


def test_uses_planned_short_dates(ready):
    ch, d = ready
    day = lambda n: f"{future(n)}T15:00:00Z"
    m = video.read_meta(d)
    m.update(publish_at=day(10), shorts_publish_at=[day(12), day(15), day(16)])
    video.write_meta(d, m)
    ch.cfg["upload"]["api_audited"] = True
    yt = FakeYT("@quietwealthnsmh")
    up.run(ch, d, yt=yt)
    times = [c[2]["status"].get("publishAt") for c in yt.calls if c[0] == "video"]
    assert times == [day(10), day(12), day(15)]


def test_saved_text_in_video_yaml_is_used(ready):
    ch, d = ready
    m = video.read_meta(d)
    m["youtube_text"] = {
        "summary": "Nokia made half the world's smartphones in 2007.",
        "chapter_titles": {"HOOK": "Intro", "ACT 1": "From boots to phones", "ACT 2": "The iPhone arrives"},
        "tags": ["Nokia", "Nokia downfall"], "hashtags": ["#Nokia", "#BusinessHistory", "#QuietWealth"],
        "shorts": [{"title": "Nokia made rubber boots", "description": "Before phones, boots."}]}
    m["thumbnail_credit"] = "\"Nokia 3310 blue\" by M. B., Public domain, via Wikimedia Commons"
    video.write_meta(d, m)
    up.run(ch, d, when=future(), prepare_only=True)
    data = yaml.safe_load((d / "upload" / "youtube.yaml").read_text())
    desc = data["video"]["description"]
    assert desc.startswith("Nokia made half") and "1:00 From boots to phones" in desc
    assert "5:00 The iPhone arrives" in desc and "Thumbnail: \"Nokia 3310 blue\"" in desc
    assert data["video"]["tags"] == ["Nokia", "Nokia downfall"] and desc.rstrip().endswith("#QuietWealth")
    assert data["shorts"][0]["title"] == "Nokia made rubber boots"
    assert data["shorts"][1]["title"] == "Apple on stage"                 # no saved text: render title


def test_pinned_comment_goes_to_yaml_and_studio(ready):
    ch, d = ready
    m = video.read_meta(d)
    m["pinned_comment"] = "Did you own a Nokia?\n\nWhich one?"
    video.write_meta(d, m)
    up.run(ch, d, when=future(), prepare_only=True)
    data = yaml.safe_load((d / "upload" / "youtube.yaml").read_text())
    assert data["video"]["pinned_comment"] == "Did you own a Nokia?\n\nWhich one?"
    studio = (d / "upload" / "STUDIO.md").read_text()
    assert "**Pin**" in studio and "Which one?" in studio


def test_short_uses_its_own_hashtags(ready):
    ch, d = ready
    m = video.read_meta(d)
    m["youtube_text"] = {"summary": "s", "chapter_titles": {}, "tags": [], "hashtags": ["#Nokia", "#A", "#B"],
                         "shorts": [{"title": "Boots", "description": "Nokia made boots.",
                                     "hashtags": ["#Nokia", "#Finland", "#BusinessHistory"]}]}
    video.write_meta(d, m)
    up.run(ch, d, when=future(), prepare_only=True)
    data = yaml.safe_load((d / "upload" / "youtube.yaml").read_text())
    assert data["shorts"][0]["description"].rstrip().endswith("#shorts #Nokia #Finland #BusinessHistory")
    assert data["shorts"][1]["description"].rstrip().endswith("#shorts #Nokia #A #B")


def test_pexels_credits_become_one_line():
    got = up.short_credits("Credits:\nA.jpg by B, CC BY 2.0\nVideo by Kelly on Pexels (x)\nVideo by Kelly on Pexels (y)\nVideo by Al on Pexels (z)")
    assert got == "Credits:\nA.jpg by B, CC BY 2.0\nStock video from Pexels by Al, Kelly"
    assert up.short_credits("") == ""


def test_many_commons_credits_name_the_source_once():
    got = up.short_credits("Credits:\n" + "\n".join(f"Photo {i} {'x' * 60} by Ann {i}, CC BY 2.0, via Wikimedia Commons" for i in range(16)))
    assert got.count("Wikimedia Commons") == 1
    assert all(f"by Ann {i}, CC BY 2.0" in got for i in range(16)) and "x" * 50 not in got


def test_group_by_artist_keeps_every_photo_and_licence():
    h = "Photos via Wikimedia Commons, some cropped:\n"
    got = up.group_by_artist("Map\n" + h + "Gate by Ann, CC BY 2.0\nDoor by Bo, CC0\nRoof by Ann, CC BY 2.0\nThumbnail: \"Gate\" by Ann")
    assert got == "Map\n" + h + "Ann, CC BY 2.0: Gate; Roof\nBo, CC0: Door\nThumbnail: \"Gate\" by Ann"
    assert up.group_by_artist("Map only") == "Map only"
    got = up.group_by_artist(h + "Gate by Ann, CC BY 2.0\nDoor by Bo, CC0\nArch by Cy, Public domain", True)
    assert got == h + "Ann, CC BY 2.0: Gate\nPublic domain and CC0 pictures: 2, from Wikimedia Commons"


def test_tidy_artist_keeps_the_name_only():
    t = up.tidy_artist
    assert t("Feast by Adriaen van Ostade (1610–1685), Public domain") == "Feast by Adriaen van Ostade, Public domain"
    assert t("Dam by Anonymous Unknown author Formerly attributed to H (1627 date QS:P,+1664/9 ) Alternative names B, C, Public domain") == "Dam by unknown artist, Public domain"
    assert t("Shop 1966 by , Public domain") == "Shop 1966 by unknown artist, Public domain"
    assert t("Toys (26) by Ann Lee, CC BY 2.0") == "Toys (26) by Ann Lee, CC BY 2.0"


@pytest.mark.parametrize("kept, verdict", [("unlisted", "PASS"), ("private", "LOCKED")])
def test_unlisted_test_reports_what_youtube_did(monkeypatch, capsys, kept, verdict):
    from types import SimpleNamespace
    from pipeline import cli

    class YT(FakeYT):
        def list(self, part, **k):
            if part == "status":
                return Req(lambda: {"items": [{"status": {"privacyStatus": kept, "uploadStatus": "processed"}}]})
            return super().list(part=part, **k)

    yt = YT("@QuietWealthNSMH")
    monkeypatch.setattr(up, "credentials", lambda ch: None)
    monkeypatch.setattr(up, "service", lambda creds: yt)
    monkeypatch.setattr(up.time, "sleep", lambda s: None)
    cli.cmd_youtube_test(SimpleNamespace(channel="business-money-docs", check=None))
    assert yt.calls[0][2]["status"]["privacyStatus"] == "unlisted"
    assert "publishAt" not in yt.calls[0][2]["status"]
    assert verdict in capsys.readouterr().out
