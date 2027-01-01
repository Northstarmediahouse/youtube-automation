from collections import Counter
from datetime import date

import pytest

from pipeline import config, plan, video
from pipeline.stages import upload as up


@pytest.fixture
def ch(tmp_path):
    c = config.load_channel("african-history")
    (tmp_path / "calendar").mkdir()
    (tmp_path / "videos").mkdir()
    (tmp_path / "calendar" / "plan.yaml").write_text((c.dir / "calendar" / "plan.yaml").read_text())
    c.dir = tmp_path
    return c


def test_real_plans_cover_30_days():
    for c in config.all_channels():
        items = plan.load(c)
        assert len(items) >= 14 and items[0]["date"] == date(2027, 1, 10)   # first 30 days, then more
        assert sum(bool(i.get("launch")) for i in items) == 5
        assert all(i["title"] and i["topic"] and i["hook"] for i in items)


def test_shorts_spread_and_after_long_video(ch):
    items = plan.load(ch)
    per_day = Counter(s.date() for i in items for s in i["shorts"])
    assert max(per_day.values()) <= 3
    for i in items:
        assert len(i["shorts"]) == 3 and len({s.date() for s in i["shorts"]}) == 3
        assert all(s.date() > i["date"] and s.strftime("%H:%M") in ("17:00", "22:00", "12:00") for s in i["shorts"])
    shorts = [s for i in items for s in i["shorts"]]
    assert len(shorts) == len(set(shorts))                      # no two Shorts share a minute
    assert not set(shorts) & {i["at"] for i in items}           # or a minute with a long video


def test_deadlines(ch):
    items = plan.load(ch)
    assert items[0]["deadlines"]["script approved"] == date(2026, 12, 31)
    later = items[13]                                           # last of the first 30 days
    assert later["deadlines"]["rendered"] == date(2027, 2, 4)


def test_create_is_idempotent_and_feeds_upload(ch):
    made = plan.create(ch)
    assert len(made) == len(plan.load(ch)) and plan.create(ch) == []
    m = video.read_meta(made[0])
    assert m["publish_at"] == "2027-01-10T17:00:00Z" and len(m["shorts_publish_at"]) == 3
    assert m["idea"]["accuracy_notes"].startswith("'Richest ever'")
    rows = plan.status_rows(ch, today=date(2027, 1, 5))
    assert rows[0]["status"] == "idea" and rows[0]["late"]
    assert rows[-1]["next"][0] == "script approved" and not rows[-1]["late"]


def test_calendar_doc(ch):
    md = plan.render_md([ch])
    assert "| Sun Jan 10 |" in md and "Mon Feb 8" in md and "(launch)" in md


def test_outro_promises_land_on_the_next_video():
    """The end screen follows the spoken outro, so it must point at a video on the day that video
    goes out, and that video must be the next one (Mansa Musa says "later in this series")."""
    for c in config.all_channels():
        metas = {int(d.name[:3]): video.read_meta(d) for d in video.list_videos(c)}
        order = sorted((m["publish_at"], n) for n, m in metas.items() if m.get("publish_at"))
        for n, m in metas.items():
            for r in (m.get("end_screen") or {}).get("later", []):
                target = int(r["video"].split()[1])
                assert r["from"] == metas[target]["publish_at"][:10], (c.id, n, target)
                if c.id == "african-history" and n != 1:
                    assert min(o for o in order if o[0] > m["publish_at"])[1] == target, (c.id, n, target)
