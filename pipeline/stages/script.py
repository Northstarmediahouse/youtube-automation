"""Stage: script. Writes a retention-structured narration script, fact-checks it with
web search, fixes what failed, and saves files a person can review and edit.

Files written in the video folder:
  script.md     the script to review and edit (the voice stage reads THIS file)
  script.json   the structured draft as generated
  factcheck.md  every checked claim, its verdict and sources
"""
from __future__ import annotations

import json
import re

from .. import llm, video
from ..config import Channel

WPM = 145  # narration speed used to size scripts

VISUAL = {
    "type": "object",
    "properties": {
        "kind": {"type": "string", "enum": ["archival", "stock", "ai", "clip", "map", "text"]},
        "query": {"type": "string"},
        "on_screen": {"type": "string"},
    },
    "required": ["kind", "query", "on_screen"],
    "additionalProperties": False,
}
BEAT = {
    "type": "object",
    "properties": {
        "narration": {"type": "string"},
        "visuals": {"type": "array", "items": VISUAL},
    },
    "required": ["narration", "visuals"],
    "additionalProperties": False,
}
SCRIPT_SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "sections": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"name": {"type": "string"}, "beats": {"type": "array", "items": BEAT}},
                "required": ["name", "beats"],
                "additionalProperties": False,
            },
        },
        "shorts": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {"title": {"type": "string"}, "beats": {"type": "array", "items": BEAT}},
                "required": ["title", "beats"],
                "additionalProperties": False,
            },
        },
        "claims_to_check": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["title", "sections", "shorts", "claims_to_check"],
    "additionalProperties": False,
}
FACTCHECK_SCHEMA = {
    "type": "object",
    "properties": {
        "claims": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "claim": {"type": "string"},
                    "verdict": {"type": "string",
                                "enum": ["supported", "contested", "unsupported", "incorrect"]},
                    "correction": {"type": "string"},
                    "source_urls": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["claim", "verdict", "correction", "source_urls"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["claims"],
    "additionalProperties": False,
}

STRUCTURE = """Structure (section names in CAPS, in this order):
1. HOOK (first 30 seconds): open with the hook, raise the stakes, promise the payoff.
   No channel intro, no "welcome back".
2. SETUP: the world before the story; only the context the viewer needs.
3. ACT 1, ACT 2, ACT 3: the story in rising tension. End each act with a re-hook,
   a short line that opens a new question ("But the gold was not the strangest part.").
4. PAYOFF: close the loop the hook opened.
5. TAKEAWAY: why it matters today.
6. OUTRO: one line pointing to a related video idea, then the sign-off line. No begging for likes.

Rules for every beat:
- narration: spoken English, short sentences, one idea per beat (40-90 words).
- visuals: 1-3 cues per beat. kind = archival (real historical images, maps, artefacts,
  photos: query is what to search on Wikimedia Commons), stock (modern footage: query for
  Pexels), ai (a scene no real image exists for: query is an image prompt, no real living
  people's faces), clip (a moving scene no camera filmed, made by hand in a video tool: use
  for at most 3 key moments per video; query is a video prompt, no real living people's
  faces), map (a place to show), text (a number or quote shown big).
  on_screen is a short caption (max 6 words) or "" for none.
Also write 3 Shorts (each 110-140 words, 45-55 seconds), each a self-contained moment from
the story with its own 1-sentence hook and a last line that points to the full video.
claims_to_check: every specific fact (date, number, name, quote, cause) a viewer could dispute."""


def target_minutes(ch: Channel, minutes: float | None) -> float:
    if minutes:
        return minutes
    lo, hi = ch.cfg["format"]["long_form"]["target_minutes"]
    return round((lo + hi) / 2)


def style_guide(ch: Channel) -> str:
    p = ch.dir / "prompts" / "script_style.md"
    return p.read_text() if p.exists() else ""


def write_prompt(ch: Channel, meta: dict, minutes: float) -> str:
    idea = meta.get("idea") or {}
    words = int(minutes * WPM)
    return "\n".join([
        f"Write a {minutes:g}-minute narration script (about {words} words in the long-form "
        "sections; Shorts not counted).",
        f"Topic: {meta['topic']}",
        f"Working title: {meta.get('title') or meta['topic']}",
        f"Angle: {meta.get('angle') or idea.get('angle', '')}",
        f"Hook to start from (improve it if you can): {meta.get('hook') or ''}",
        f"Fact-check warnings from research: {idea.get('accuracy_notes', 'none')}",
        "",
        f"Channel: {ch.cfg.get('name')} | Audience: {ch.cfg['audience']} | Tone: {ch.cfg['style']['tone']}",
        "Channel style guide:",
        style_guide(ch),
        "",
        STRUCTURE,
    ])


SYSTEM_WRITER = ("You write narration scripts for a faceless YouTube documentary channel. "
                 "You are accurate first, gripping second. Never invent quotes, numbers or "
                 "sources; if a detail is uncertain, say it is uncertain in the narration.")
SYSTEM_CHECKER = ("You are a rigorous fact-checker for a documentary channel. Search the web for "
                  "each claim. Prefer museums, universities, encyclopedias, primary documents and "
                  "major newspapers over blogs. For each claim, state: the claim, your verdict "
                  "(supported / contested / unsupported / incorrect), the correct version if "
                  "needed, and the URLs you relied on.")


def narration_text(script: dict) -> str:
    return "\n\n".join(b["narration"] for s in script["sections"] for b in s["beats"])


def fact_check(script: dict) -> tuple[list[dict], list[dict]]:
    claims = "\n".join(f"- {c}" for c in script["claims_to_check"])
    report, sources = llm.research_with_web(
        SYSTEM_CHECKER,
        f"Claims to check:\n{claims}\n\nFull narration for context:\n{narration_text(script)}",
    )
    structured = llm.generate_json(
        "Turn this fact-check report into structured data. Keep the verdicts and URLs exactly "
        "as the report gives them; use \"\" for correction when none is needed.",
        report, FACTCHECK_SCHEMA, effort="medium",
    )
    return structured["claims"], sources


def revise(ch: Channel, script: dict, problems: list[dict]) -> dict:
    fixes = "\n".join(f"- {p['claim']} -> {p['verdict'].upper()}: {p['correction'] or 'remove or hedge it'}"
                      for p in problems)
    return llm.generate_json(
        SYSTEM_WRITER,
        "Revise this script so every problem below is fixed: correct it, hedge it as uncertain, "
        "or cut it. Keep everything else, including structure and length, the same.\n\n"
        f"Problems:\n{fixes}\n\nScript JSON:\n{json.dumps(script, ensure_ascii=False)}",
        SCRIPT_SCHEMA,
    )


# ---------- script.md: the human-editable format ----------

def _beats_md(beats: list[dict]) -> list[str]:
    out = []
    for b in beats:
        out += [b["narration"].strip(), ""]
        for v in b["visuals"]:
            tail = f" | {v['on_screen']}" if v.get("on_screen") else ""
            out.append(f"> VISUAL: {v['kind']} | {v['query']}{tail}")
        out.append("")
    return out


def to_markdown(script: dict, meta: dict, words: int, minutes: float) -> str:
    out = [
        f"# {script['title']}",
        "",
        f"<!-- Topic: {meta['topic']} | about {words} words, about {minutes:.1f} min at {WPM} wpm.",
        "     Edit freely: narration paragraphs are spoken; '> VISUAL:' lines are not.",
        "     Visual format: kind | search query or prompt | optional on-screen text -->",
        "",
    ]
    for s in script["sections"]:
        out += [f"## {s['name']}", ""] + _beats_md(s["beats"])
    out += ["# SHORTS", ""]
    for sh in script["shorts"]:
        out += [f"## {sh['title']}", ""] + _beats_md(sh["beats"])
    return "\n".join(out).rstrip() + "\n"


VISUAL_RE = re.compile(r"^>\s*VISUAL:\s*(\w+)\s*\|\s*([^|]+?)\s*(?:\|\s*(.*?))?\s*$")


def parse_markdown(text: str) -> dict:
    """Read script.md back (after human edits) into title, sections and shorts."""
    title, sections, shorts = "", [], []
    target, current, para = sections, None, []

    def flush():
        if para and current is not None:
            current["beats"].append({"narration": " ".join(para).strip(), "visuals": []})
        para.clear()

    in_comment = False
    for raw in text.splitlines():
        line = raw.strip()
        if in_comment or line.startswith("<!--"):
            in_comment = "-->" not in line
            continue
        if line.startswith("# "):
            flush()
            if line[2:].strip().upper() == "SHORTS":
                target, current = shorts, None
            else:
                title = line[2:].strip()
        elif line.startswith("## "):
            flush()
            current = {"name": line[3:].strip(), "beats": []}
            target.append(current)
        elif line.startswith(">"):
            flush()
            m = VISUAL_RE.match(line)
            if m and current and current["beats"]:
                current["beats"][-1]["visuals"].append(
                    {"kind": m.group(1).lower(), "query": m.group(2), "on_screen": m.group(3) or ""})
        elif not line:
            flush()
        else:
            para.append(line)
    flush()
    return {"title": title, "sections": sections,
            "shorts": [{"title": s["name"], "beats": s["beats"]} for s in shorts]}


def word_count(script: dict) -> int:
    return len(narration_text(script).split())


def factcheck_md(claims: list[dict], sources: list[dict]) -> str:
    icon = {"supported": "OK", "contested": "CONTESTED", "unsupported": "UNSUPPORTED", "incorrect": "WRONG"}
    out = ["# Fact-check", "", "Verdicts are from the first draft; WRONG and UNSUPPORTED claims were "
           "sent back for revision. Still check the CONTESTED ones yourself.", ""]
    for c in claims:
        out.append(f"- **{icon[c['verdict']]}** {c['claim']}")
        if c["correction"]:
            out.append(f"  - Correction: {c['correction']}")
        for u in c["source_urls"]:
            out.append(f"  - {u}")
    out += ["", "## All pages the search found", ""] + [f"- [{s['title']}]({s['url']})" for s in sources]
    return "\n".join(out) + "\n"


def run(channel: Channel, video_dir, minutes: float | None = None, check: bool = True,
        force: bool = False, **_):
    meta = video.read_meta(video_dir)
    if video.STATUSES.index(meta["status"]) >= video.STATUSES.index("approved") and not force:
        raise SystemExit(f"{video_dir.name} is already '{meta['status']}'. Use --force to rewrite "
                         "(this clears the approval).")
    mins = target_minutes(channel, minutes)
    script = llm.generate_json(SYSTEM_WRITER, write_prompt(channel, meta, mins), SCRIPT_SCHEMA)

    claims, sources = [], []
    if check:
        claims, sources = fact_check(script)
        problems = [c for c in claims if c["verdict"] in ("incorrect", "unsupported")]
        if problems:
            script = revise(channel, script, problems)

    words = word_count(script)
    (video_dir / "script.json").write_text(json.dumps(script, indent=2, ensure_ascii=False))
    (video_dir / "script.md").write_text(to_markdown(script, meta, words, words / WPM))
    if check:
        (video_dir / "factcheck.md").write_text(factcheck_md(claims, sources))

    good_urls = list(dict.fromkeys(u for c in claims if c["verdict"] == "supported" for u in c["source_urls"]))
    counts = {v: sum(c["verdict"] == v for c in claims)
              for v in ("supported", "contested", "unsupported", "incorrect")}
    meta.update(status="scripted", reviewed_by=None, title=script["title"],
                sources=good_urls, factcheck=counts if check else "skipped",
                words=words, est_minutes=round(words / WPM, 1))
    video.write_meta(video_dir, meta)
    return meta
