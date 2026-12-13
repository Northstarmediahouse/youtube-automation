from pipeline import endscreens as es, video
from pipeline.stages import upload as up

SRT = """1
00:00:01,000 --> 00:00:03,000
In 2007 Nokia sold

2
00:01:05,500 --> 00:01:08,000
half the phones. Its success made

3
00:01:08,000 --> 00:01:10,000
the old way feel safe.
"""


def test_time_from_captions_spans_lines():
    assert es.time_in_srt(SRT, "Its success made the old way feel safe") == 65.5
    assert es.time_in_srt(SRT, "never said") is None


def test_time_from_script_estimate():
    script = {"sections": [{"name": "HOOK", "beats": [{"narration": "one two three " * 145}]},
                           {"name": "SETUP", "beats": [{"narration": "Its success made the old way feel safe."}]}]}
    assert es.time_in_script(script, "its success made") == 180.0     # 435 words at 145 wpm


def test_studio_lists_end_screen_and_cards(tmp_path):
    from pipeline import config
    ch = config.load_channel("business-money-docs")
    d = video.find_video(ch, 1)
    m = dict(video.read_meta(d))
    m["publish_at"] = "2027-01-10T15:00:00Z"
    m["end_screen"] = {"launch": "business-money-docs 2",
                       "later": [{"from": "2027-01-19", "video": "business-money-docs 6", "why": "x"}]}
    m["cards"] = [{"anchor": "Its success made the old way feel safe", "video": "business-money-docs 3",
                   "teaser": "Blockbuster's version of this", "from": "2027-01-12"}]
    text = "\n".join(es.studio_section(d, m))
    assert "End screen" in text and "On 2027-01-19" in text
    assert "Blockbuster's version of this" in text and "Add on 2027-01-12, once both" in text
    assert es.problems(m) == []
    m["cards"][0]["teaser"] = "x" * 31
    assert es.problems(m)
