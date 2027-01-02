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
    ch.cfg["voice"]["provider"] = "elevenlabs"   # these tests cover the paid voice; Kokoro has its own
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



def test_years_in_words():
    say = vo.years_in_words
    assert say("In 1957, the 1970s and 1880s") == "In nineteen fifty-seven, the nineteen seventies and eighteen eighties"
    assert say("1900, 1905, 1912, 1637, 1700s") == ("nineteen hundred, nineteen oh five, nineteen twelve, "
                                                    "sixteen thirty-seven, seventeen hundreds")
    assert say("2008, 2000, the 2000s, 2010s, 2026.") == ("2008, 2000, the two thousands, twenty tens, "
                                                         "twenty twenty-six.")
    assert say("$1500, 1,500, 650,000, 1637.5, 12000") == "$1500, 1,500, 650,000, 1637.5, 12000"

def fake_wav(text, *a, **k):
    """A real wav (24 kHz, like Kokoro) whose length is 0.01 s per character."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "lavfi", "-i", "sine=f=220:r=24000",
                        "-t", f"{len(text) * 0.01:.2f}", "-f", "wav", "-"], capture_output=True, check=True)
    return r.stdout


def test_kokoro_is_free_and_uses_channel_settings(setup, monkeypatch):
    ch, d, sent = setup
    ch.cfg["voice"]["kokoro"] = {"voice": "bm_george", "speed": 1.1, "lang": "en-gb"}
    calls = []
    monkeypatch.setattr(vo.tts, "kokoro", lambda text, *a: (calls.append(a), fake_wav(text))[1])
    approve(d)
    r = vo.run(ch, d, provider="kokoro")
    assert r["chars_billed"] == 0 and not sent                      # nothing went to ElevenLabs
    assert calls and all(c == ("bm_george", 1.1, "en-gb") for c in calls)
    tl = json.loads((d / "audio" / "timeline.json").read_text())
    assert tl["voice"] == {"provider": "kokoro", "voice": "bm_george"}
    assert audio.duration(d / "audio" / "narration.wav") == pytest.approx(tl["beats"][-1]["end"], abs=0.1)
    assert video.read_meta(d)["voice_provider"] == "kokoro"


def test_kokoro_defaults_when_channel_has_no_settings(setup):
    ch, _, _ = setup
    ch.cfg["voice"].pop("kokoro", None)
    v = vo.Voice(ch, "kokoro")
    assert (v.voice, v.settings, v.free) == ("am_michael", {"speed": 1.0, "lang": "en-us"}, True)


def test_switching_provider_never_reuses_the_other_voice(setup, monkeypatch):
    ch, _, _ = setup
    assert vo.Voice(ch).key("Same text") != vo.Voice(ch, "kokoro").key("Same text")


def test_kokoro_explains_missing_model(monkeypatch, tmp_path):
    from pipeline import tts
    monkeypatch.setenv("KOKORO_MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(tts, "_kokoro", None)
    assert tts.kokoro_files() is None
    with pytest.raises(tts.TTSError, match="kokoro-setup|pip install kokoro-onnx"):
        tts.kokoro("Hello")


def test_vidiq_lists_missing_lines_then_uses_saved_mp3s(setup):
    ch, d, sent = setup
    approve(d)
    with pytest.raises(SystemExit, match="4 lines"):
        vo.run(ch, d, provider="vidiq")
    req = json.loads((d / "audio" / "vidiq_lines.json").read_text())
    assert req["voice_id"] == "test-voice"
    assert any("Mahn-sah" in x["text"] for x in req["lines"])            # pronunciations applied
    for x in req["lines"]:                                              # what Claude saves from vidIQ
        (d / "audio" / x["file"]).write_bytes(fake_mp3(x["text"]))
    r = vo.run(ch, d, provider="vidiq")
    assert not sent and r["shorts"] == 1
    tl = json.loads((d / "audio" / "timeline.json").read_text())
    assert tl["voice"] == {"provider": "vidiq", "voice": "test-voice"}
    assert audio.duration(d / "audio" / "narration.wav") == pytest.approx(tl["beats"][-1]["end"], abs=0.1)


def test_kokoro_says_enron_with_the_weight_first(monkeypatch):
    import numpy as np
    from types import SimpleNamespace
    from pipeline import tts
    made = []
    monkeypatch.setattr(tts, "_kokoro", SimpleNamespace(
        get_voices=lambda: ["am_michael"],
        tokenizer=SimpleNamespace(phonemize=lambda t, lang: t.replace("Enron", "ɛnɹˈɑːn")),
        create=lambda t, is_phonemes, **k: (made.append((t, is_phonemes)), (np.zeros(10), 24000))[1]))
    tts.kokoro("Enron's shares")
    tts.kokoro("Nokia")
    assert made == [("ˈɛnɹɑːn's shares", True), ("Nokia", False)]
