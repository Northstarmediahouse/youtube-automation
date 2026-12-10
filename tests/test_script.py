import pytest

from pipeline import config, video
from pipeline.stages import script as sc


def beat(text, kind="archival", q="Catalan Atlas", on=""):
    return {"narration": text, "visuals": [{"kind": kind, "query": q, "on_screen": on}]}


DRAFT = {
    "title": "The Richest Man Who Ever Lived",
    "sections": [
        {"name": "HOOK", "beats": [beat("In 1324 a king crossed the Sahara.", on="1324"),
                                   beat("He carried more gold than anyone.", "map", "Mali to Cairo")]},
        {"name": "PAYOFF", "beats": [beat("And Cairo never forgot it.")]},
    ],
    "shorts": [{"title": "Gold crash in Cairo", "beats": [beat("He gave away so much gold.")]}],
    "claims_to_check": ["Mansa Musa travelled in 1324", "Gold prices in Cairo fell"],
}


def test_markdown_round_trip_survives_human_edits():
    md = sc.to_markdown(DRAFT, {"topic": "Mansa Musa"}, 20, 0.1)
    back = sc.parse_markdown(md)
    assert back["title"] == DRAFT["title"]
    assert back["sections"] == DRAFT["sections"]
    assert back["shorts"] == DRAFT["shorts"]

    edited = md.replace("In 1324 a king crossed the Sahara.", "In 1324, a king set out\nacross the Sahara.")
    back = sc.parse_markdown(edited)
    assert back["sections"][0]["beats"][0]["narration"] == "In 1324, a king set out across the Sahara."
    assert back["sections"][0]["beats"][0]["visuals"][0]["on_screen"] == "1324"


@pytest.fixture
def ch(tmp_path):
    c = config.load_channel("african-history")
    c.dir = tmp_path
    (tmp_path / "videos").mkdir()
    return c


def test_run_fact_checks_and_revises(ch, monkeypatch):
    d = video.create_video(ch, "Mansa Musa")
    calls = []

    def fake_json(system, prompt, schema, effort="high"):
        calls.append(schema)
        if schema is sc.FACTCHECK_SCHEMA:
            return {"claims": [
                {"claim": "Mansa Musa travelled in 1324", "verdict": "supported", "correction": "",
                 "source_urls": ["https://www.britannica.com/x", "https://museum.org/y"]},
                {"claim": "Gold prices in Cairo fell", "verdict": "incorrect",
                 "correction": "The value of gold fell", "source_urls": []}]}
        revised = dict(DRAFT, title="Revised title") if len(calls) > 2 else DRAFT
        return revised

    monkeypatch.setattr(sc.llm, "generate_json", fake_json)
    monkeypatch.setattr(sc.llm, "research_with_web",
                        lambda s, p, max_searches=8: ("report", [{"url": "https://museum.org/y", "title": "Museum"}]))
    m = sc.run(ch, d)
    assert m["status"] == "scripted" and m["reviewed_by"] is None
    assert m["title"] == "Revised title"                       # incorrect claim triggered a revision
    assert m["factcheck"] == {"supported": 1, "contested": 0, "unsupported": 0, "incorrect": 1}
    assert m["sources"] == ["https://www.britannica.com/x", "https://museum.org/y"]
    for f in ("script.md", "script.json", "factcheck.md"):
        assert (d / f).exists()


def test_will_not_overwrite_approved_script(ch, monkeypatch):
    d = video.create_video(ch, "Queen Nzinga")
    m = video.read_meta(d); m.update(status="approved", reviewed_by="me"); video.write_meta(d, m)
    with pytest.raises(SystemExit):
        sc.run(ch, d, check=False)
