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


def test_new_number_skips_a_deleted_folder(ch):
    import shutil
    for t in ("alpha", "beta", "gamma"):
        video.create_video(ch, t)
    shutil.rmtree(video.find_video(ch, 2))
    assert video.create_video(ch, "delta").name == "004-delta"


def test_approve_keeps_a_later_status(ch, monkeypatch):
    from argparse import Namespace
    from pipeline import cli
    monkeypatch.setattr(cli, "load_channel", lambda _: ch)
    d = video.create_video(ch, "Mansa Musa")
    (d / "script.md").write_text("script")
    cli.cmd_approve(Namespace(channel="african-history", number=1, reviewer="ana"))
    assert video.read_meta(d)["status"] == "approved"
    m = video.read_meta(d); m["status"] = "rendered"; video.write_meta(d, m)
    cli.cmd_approve(Namespace(channel="african-history", number=1, reviewer="ben"))
    m = video.read_meta(d)
    assert (m["status"], m["reviewed_by"]) == ("rendered", "ben")
