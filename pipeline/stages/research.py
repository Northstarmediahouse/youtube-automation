"""Stage: research. Finds outlier videos in the niche and turns them into ranked,
original video ideas with title options and a hook.

Output: <channel>/research/<date>/ideas.json, ideas.md, outliers.json
Then:   python -m pipeline pick <channel> 1 4 7   (creates video folders)
"""
from __future__ import annotations

import json
from datetime import date

from .. import llm, video, youtube_data as yt
from ..config import Channel

IDEA_SCHEMA = {
    "type": "object",
    "properties": {
        "ideas": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string"},
                    "pillar": {"type": "string"},
                    "angle": {"type": "string"},
                    "why_it_will_work": {"type": "string"},
                    "inspired_by": {"type": "array", "items": {"type": "string"}},
                    "titles": {"type": "array", "items": {"type": "string"}},
                    "hook": {"type": "string"},
                    "thumbnail_concept": {"type": "string"},
                    "search_keywords": {"type": "array", "items": {"type": "string"}},
                    "accuracy_notes": {"type": "string"},
                    "demand": {"type": "integer"},
                    "originality": {"type": "integer"},
                },
                "required": ["topic", "pillar", "angle", "why_it_will_work", "inspired_by", "titles",
                             "hook", "thumbnail_concept", "search_keywords", "accuracy_notes",
                             "demand", "originality"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["ideas"],
    "additionalProperties": False,
}

SYSTEM = """You are the head of content research for a faceless YouTube documentary channel.
You propose video ideas that are original, accurate and built for high retention.
Rules:
- Never copy a competitor's title or angle; use outliers only as evidence of demand.
- Each idea needs a specific angle (a question, a twist, a stake), not a broad subject.
- Titles: under 60 characters, curiosity without clickbait lies, no ALL CAPS sentences.
- Hook: the first 15 seconds of narration, 2-3 sentences, opens a loop the video pays off.
- accuracy_notes: what must be fact-checked, contested points, and sensitivities.
- demand and originality are integers from 1 to 10. Be honest; not everything is a 9."""


def gather_outliers(ch: Channel, per_query: int = 25) -> list[dict]:
    rcfg = ch.cfg.get("research", {})
    ids: list[str] = []
    for q in rcfg.get("seed_queries", []):
        ids += yt.search_video_ids(q, max_results=per_query)
    vids = yt.video_details(ids)
    min_s = 60 * rcfg.get("min_video_minutes", 6)
    vids = [v for v in vids if v["seconds"] >= min_s]
    subs = yt.channel_subscribers([v["channel_id"] for v in vids])
    return yt.score_outliers(vids, subs)


def build_prompt(ch: Channel, outliers: list[dict], existing: list[str], count: int) -> str:
    c = ch.cfg
    lines = [
        f"Channel: {c.get('name')} ({c.get('handle')})",
        f"Niche: {c['niche']}",
        f"Audience: {c['audience']}",
        f"Pillars (use these exact names): {', '.join(c['pillars'])}",
        f"Tone: {c['style']['tone']}",
        f"Format: long-form {c['format']['long_form']['target_minutes']} minutes",
        "",
    ]
    if outliers:
        lines.append("Outlier videos found on YouTube (views vs channel size; evidence of demand):")
        for v in outliers[:40]:
            lines.append(f"- [{v['video_id']}] \"{v['title']}\" | {v['views']:,} views | "
                         f"{v['subscribers']:,} subs | outlier x{v['outlier_score']} | {v['channel_title']}")
    else:
        lines.append("No live YouTube data this run: rely on your own knowledge of the niche, "
                     "and leave inspired_by empty.")
    if existing:
        lines += ["", "Already made or planned (do not repeat):"] + [f"- {t}" for t in existing]
    lines += ["", f"Propose {count} ideas, spread across the pillars. "
                  "In inspired_by, list the outlier video ids that show demand for each idea."]
    return "\n".join(lines)


def rank(ideas: list[dict]) -> list[dict]:
    for i in ideas:
        i["score"] = round(0.6 * i["demand"] + 0.4 * i["originality"], 1)
    return sorted(ideas, key=lambda i: i["score"], reverse=True)


def to_markdown(ch: Channel, ideas: list[dict], used_youtube: bool) -> str:
    out = [f"# {ch.cfg.get('name')} - idea list ({date.today().isoformat()})", ""]
    if not used_youtube:
        out += ["> No live YouTube data in this run: demand scores are Claude's estimates.", ""]
    for n, i in enumerate(ideas, 1):
        out += [
            f"## {n}. {i['topic']}  (score {i['score']}: demand {i['demand']}, originality {i['originality']})",
            f"**Pillar:** {i['pillar']}  ",
            f"**Angle:** {i['angle']}  ",
            f"**Why:** {i['why_it_will_work']}",
            "",
            "**Titles:**",
            *[f"- {t}" for t in i["titles"]],
            "",
            f"**Hook:** {i['hook']}",
            "",
            f"**Thumbnail:** {i['thumbnail_concept']}  ",
            f"**Fact-check:** {i['accuracy_notes']}  ",
            f"**Keywords:** {', '.join(i['search_keywords'])}",
            "",
        ]
    return "\n".join(out)


def run(channel: Channel, count: int = 30, use_youtube: bool = True, **_):
    outliers = gather_outliers(channel) if use_youtube else []
    existing = [video.read_meta(d)["topic"] for d in video.list_videos(channel)]
    result = llm.generate_json(SYSTEM, build_prompt(channel, outliers, existing, count), IDEA_SCHEMA)
    ideas = rank(result["ideas"])

    out = channel.dir / "research" / date.today().isoformat()
    out.mkdir(parents=True, exist_ok=True)
    (out / "outliers.json").write_text(json.dumps(outliers, indent=2, ensure_ascii=False))
    (out / "ideas.json").write_text(json.dumps(ideas, indent=2, ensure_ascii=False))
    (out / "ideas.md").write_text(to_markdown(channel, ideas, bool(outliers)))
    return out, ideas, yt.Quota.used


def latest_ideas(channel: Channel) -> list[dict]:
    runs = sorted((channel.dir / "research").glob("*/ideas.json"))
    if not runs:
        raise SystemExit("No research yet. Run: python -m pipeline research <channel>")
    return json.loads(runs[-1].read_text())


def pick(channel: Channel, numbers: list[int]):
    ideas = latest_ideas(channel)
    made = []
    for n in numbers:
        if not 1 <= n <= len(ideas):
            raise SystemExit(f"No idea #{n} (list has {len(ideas)})")
        i = ideas[n - 1]
        d = video.create_video(channel, i["topic"])
        m = video.read_meta(d)
        m.update(title_options=i["titles"], title=i["titles"][0], hook=i["hook"],
                 pillar=i["pillar"], angle=i["angle"], idea=i)
        video.write_meta(d, m)
        made.append(d)
    return made
