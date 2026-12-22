"""Build a NotebookLM research pack for one episode.

Usage: python tools/notebooklm_pack.py <video_dir> [<video_dir> ...]

Writes <video_dir>/notebooklm_pack.md: the episode's source links (paste them
into NotebookLM's "Website" source box), the script to add as pasted text,
research questions to ask the notebook, and a custom Audio Overview prompt.
Nothing is sent anywhere: the owner builds the notebook in the NotebookLM website.
"""
import sys
from pathlib import Path

import yaml

CHANNEL_FOCUS = {
    "channel-1-african-history": (
        "African history documentary channel Chronicles of MotherLand",
        "Where do the sources disagree, and which claims rest on one source only?\n"
        "- Which dates, numbers and names in the script are contested by historians?\n"
        "- What do African oral traditions say, as against Arab or European written accounts?\n"
        "- Which colonial-era claims about this subject were later disproved, and by whom?\n"
        "- What details would surprise a viewer that the script leaves out?",
    ),
    "channel-2-business-money-docs": (
        "business and money documentary channel Quiet Wealth",
        "Which figures in the script (revenue, market share, dates) do the sources confirm, and which do they not?\n"
        "- What was the single decision that changed the company's fate, according to each source?\n"
        "- Where do insiders and outside analysts tell the story differently?\n"
        "- What lesson for an ordinary person's money or career does the story hold?\n"
        "- What details would surprise a viewer that the script leaves out?",
    ),
}


def build(video_dir: Path) -> Path:
    meta = yaml.safe_load((video_dir / "video.yaml").read_text())
    channel = video_dir.parent.parent.name
    focus, questions = CHANNEL_FOCUS.get(channel, ("documentary channel", "What do the sources disagree on?"))
    sources = [s["url"] if isinstance(s, dict) else s for s in (meta.get("sources") or [])]
    script = (video_dir / "script.md").read_text().strip() if (video_dir / "script.md").exists() else ""
    title = meta.get("title", video_dir.name)

    out = [
        f"# NotebookLM pack: {title}",
        "",
        f"Episode folder: `{video_dir.name}` (status: {meta.get('status')})",
        "",
        "## Steps (about 5 minutes, in notebooklm.google.com)",
        f"1. New notebook. Name it: **{title}**",
        "2. Add source > Website: paste each link below (one per add).",
        "3. Add source > Copied text: paste the script at the bottom of this file. Name it \"Our script\".",
        "4. In the chat, ask the research questions below. Send me anything that contradicts the script.",
        "5. Studio > Audio Overview > Customize: paste the prompt below, then Generate.",
        "6. Download the audio and send it to me, or just listen to it as your review of the episode.",
        "",
        "## Sources",
        *[f"- {u}" for u in sources],
        "",
        "## Research questions",
        f"- {questions}",
        "",
        "## Audio Overview prompt (Customize box)",
        "```",
        f"This notebook is research for an episode of the {focus}, titled \"{title}\". "
        "The listener is the channel's owner, checking the episode before it is voiced. "
        "Compare the source called \"Our script\" with the other sources. Point out any claim in the script "
        "that the sources do not support, any number or date that differs, and anything important the script "
        "leaves out. Keep it under 15 minutes.",
        "```",
        "",
        "## Our script (paste as Copied text)",
        "",
        script,
        "",
    ]
    path = video_dir / "notebooklm_pack.md"
    path.write_text("\n".join(out))
    return path


if __name__ == "__main__":
    for d in sys.argv[1:]:
        print(build(Path(d)))
