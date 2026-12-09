import pytest

from pipeline import config, video


@pytest.fixture
def ch(tmp_path, monkeypatch):
    c = config.load_channel("african-history")
    c.dir = tmp_path
    (tmp_path / "videos").mkdir()
    return c


def test_create_and_list(ch):
    d = video.create_video(ch, "The Golden Empire of Mali")
    assert d.name == "001-the-golden-empire-of-mali"
    assert video.read_meta(d)["status"] == "idea"
    assert video.list_videos(ch) == [d]


def test_cannot_voice_without_human_review(ch):
    d = video.create_video(ch, "Mansa Musa")
    video.set_status(d, "scripted")
    with pytest.raises(SystemExit):
        video.set_status(d, "voiced")
    m = video.read_meta(d); m["reviewed_by"] = "editor"; video.write_meta(d, m)
    assert video.set_status(d, "voiced")["status"] == "voiced"


def test_both_channel_configs_load():
    ids = [c.id for c in config.all_channels()]
    assert ids == ["african-history", "business-money-docs"]
