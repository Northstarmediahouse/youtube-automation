from datetime import datetime, timezone

import pytest

from pipeline import config, video, youtube_data as yt
from pipeline.stages import research


def test_iso_duration():
    assert yt.iso_duration_seconds("PT12M30S") == 750
    assert yt.iso_duration_seconds("PT1H2M") == 3720
    assert yt.iso_duration_seconds("P1DT1S") == 86401
    assert yt.iso_duration_seconds("") == 0


def test_outlier_scoring_favours_small_channels():
    now = datetime(2026, 12, 10, tzinfo=timezone.utc)
    vids = [
        {"video_id": "big", "channel_id": "A", "views": 1_000_000, "published_at": "2026-01-01T00:00:00Z"},
        {"video_id": "small", "channel_id": "B", "views": 300_000, "published_at": "2026-06-01T00:00:00Z"},
    ]
    ranked = yt.score_outliers(vids, {"A": 2_000_000, "B": 5_000}, now=now)
    assert [v["video_id"] for v in ranked] == ["small", "big"]
    assert ranked[0]["outlier_score"] == 60.0


@pytest.fixture
def ch(tmp_path):
    c = config.load_channel("business-money-docs")
    c.dir = tmp_path
    (tmp_path / "videos").mkdir()
    return c


def fake_idea(topic, demand, originality):
    return {"topic": topic, "pillar": "company_collapses", "angle": "a", "why_it_will_work": "w",
            "inspired_by": [], "titles": [f"{topic} title", "alt"], "hook": "h",
            "thumbnail_concept": "t", "search_keywords": ["k"], "accuracy_notes": "n",
            "demand": demand, "originality": originality}


def test_run_without_youtube_then_pick(ch, monkeypatch):
    seen = {}

    def fake_llm(system, prompt, schema, effort="high"):
        seen["prompt"] = prompt
        return {"ideas": [fake_idea("Low", 3, 3), fake_idea("High", 9, 8)]}

    monkeypatch.setattr(research.llm, "generate_json", fake_llm)
    out, ideas, quota = research.run(ch, count=2, use_youtube=False)
    assert quota == 0
    assert [i["topic"] for i in ideas] == ["High", "Low"]          # ranked by score
    assert "No live YouTube data" in seen["prompt"]
    assert (out / "ideas.md").exists() and (out / "ideas.json").exists()

    [d] = research.pick(ch, [1])
    m = video.read_meta(d)
    assert m["title"] == "High title" and m["status"] == "idea" and m["hook"] == "h"


def test_gather_outliers_filters_shorts(ch, monkeypatch):
    monkeypatch.setattr(yt, "search_video_ids", lambda q, max_results=25: ["v1", "v2"])
    monkeypatch.setattr(yt, "video_details", lambda ids: [
        {"video_id": "v1", "channel_id": "C", "views": 50_000, "seconds": 900, "published_at": "2026-01-01T00:00:00Z"},
        {"video_id": "v2", "channel_id": "C", "views": 90_000, "seconds": 45, "published_at": "2026-01-01T00:00:00Z"},
    ])
    monkeypatch.setattr(yt, "channel_subscribers", lambda ids: {"C": 10_000})
    out = research.gather_outliers(ch)
    assert [v["video_id"] for v in out] == ["v1"]
