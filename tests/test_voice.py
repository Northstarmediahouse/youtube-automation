import json
import subprocess

import pytest

from pipeline import audio, config, video
from pipeline.stages import script as sc
from pipeline.stages import voice as vo


def fake_mp3(text, *a, **k):
    """A real mp3 whose length is 0.01 s per character, so timings are predictable."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=220:r=44100",
                        "-t", f"{len(text) * 0.01:.2f}", "-f", "mp3", "-"], capture_output=True, check=True)
    return r.stdout


def beat(t):
    return {"narration": t, "visuals": [{"kind": "stock", "query": "desert", "on_screen": ""}]}


SCRIPT = {"title": "T", "sections": [
    {"name": "HOOK", "beats": [beat("A" * 100), beat("B" * 50)]},
    {"name": "PAYOFF", "beats": [beat("Mansa Musa " + "C" * 89)]}],
    "shorts": [{"title": "S1", "beats": [beat("D" * 60)]}]}


@pytest.fixture
def setup(tmp_path, monkeypatch):
    ch = config.load_channel("african-history")
    ch.cfg = json.loads(json.dumps(ch.cfg))
    ch.cfg["voice"]["voice_id"] = "test-voice"
    ch.dir = tmp_path
    (tmp_path / "videos").mkdir()
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts" / "pronunciations.yaml").write_text("Mansa Musa: Mahn-sah Moo-sah\n")
    d = video.create_video(ch, "Mansa Musa")
    (d / "script.md").write_text(sc.to_markdown(SCRIPT, {"topic": "x"}, 0, 0))
    sent = []
    monkeypatch.setattr(vo.tts, "elevenlabs", lambda text, *a, **k: (sent.append(text), fake_mp3(text))[1])
    return ch, d, sent


def approve(d):
    m = video.read_meta(d); m.update(status="approved", reviewed_by="me"); video.write_meta(d, m)


def test_refuses_unapproved_script(setup):
    ch, d, _ = setup
    with pytest.raises(SystemExit):
        vo.run(ch, d)


def test_voices_timeline_pauses_and_pronunciation(setup):
    ch, d, sent = setup
    approve(d)
    r = vo.run(ch, d)
    tl = json.loads((d / "audio" / "timeline.json").read_text())
    b = tl["beats"]
    assert [x["section"] for x in b] == ["HOOK", "HOOK", "PAYOFF"]
    assert b[0]["start"] == 0
    assert b[1]["start"] - b[0]["end"] == pytest.approx(0.35, abs=0.03)   # paragraph pause
    assert b[2]["start"] - b[1]["end"] == pytest.approx(0.8, abs=0.03)    # section pause
    assert b[2]["text"].startswith("Mansa Musa")                          # captions keep spelling
    assert any(t.startswith("Mahn-sah Moo-sah") for t in sent)            # voice gets the respelling
    assert audio.duration(d / "audio" / "narration.wav") == pytest.approx(b[-1]["end"], abs=0.1)
    assert (d / "audio" / "short_1.wav").exists() and r["shorts"] == 1
    assert video.read_meta(d)["status"] == "voiced"


def test_only_changed_paragraphs_are_billed_again(setup):
    ch, d, sent = setup
    approve(d)
    first = vo.run(ch, d)["chars_billed"]
    assert first == 100 + 50 + len("Mahn-sah Moo-sah " + "C" * 89) + 60
    md = (d / "script.md").read_text().replace("B" * 50, "E" * 40)
    (d / "script.md").write_text(md)
    approve(d)
    assert vo.run(ch, d)["chars_billed"] == 40


def test_spoken_prefers_longest_match():
    assert vo.spoken("Musa and Mansa Musa", {"Musa": "Moo-sah", "Mansa Musa": "MM"}) == "Moo-sah and MM"
