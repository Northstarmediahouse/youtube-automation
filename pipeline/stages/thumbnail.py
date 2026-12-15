"""Stage: thumbnail. Makes 3 thumbnail versions (A/B/C) for YouTube's "Test & compare".

Background: thumbnails/background.jpg if you put one there (1280x720 is best; its credit
goes in video.yaml `thumbnail_credit`), else an AI image made from the research's thumbnail
idea, else (no OpenAI key, or --from-video) the strongest picture already in the video.
Text: --text "..." if given, else video.yaml `thumbnail_texts` (a list of {text, accent_word}),
else 2-4 big words written by Claude to add to the title, never repeat it.
--draft makes them before the script is approved (for planning; status is not changed).

Writes in the video folder:
  thumbnails/A.jpg, B.jpg, C.jpg   1280x720, under YouTube's 2 MB limit
  thumbnails/preview.jpg           all three at phone size, to judge readability
"""
from __future__ import annotations

import io
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .. import llm, sources, video
from ..config import ROOT, Channel

W, H = 1280, 720
FONTS = ROOT / "shared" / "fonts"

TEXT_SCHEMA = {
    "type": "object",
    "properties": {"options": {"type": "array", "items": {
        "type": "object",
        "properties": {"text": {"type": "string"}, "accent_word": {"type": "string"}},
        "required": ["text", "accent_word"], "additionalProperties": False}}},
    "required": ["options"], "additionalProperties": False,
}


def text_options(ch: Channel, meta: dict) -> list[dict]:
    idea = meta.get("idea") or {}
    out = llm.generate_json(
        "You write YouTube thumbnail text for a documentary channel. Each option is 2 to 4 words, "
        "readable on a phone, and ADDS curiosity to the title instead of repeating it. Prefer a "
        "number, a contrast or a stake. No clickbait lies, no emoji, no ALL-CAPS sentences. "
        "accent_word is the one word from the text to colour for emphasis.",
        f"Channel: {ch.cfg.get('name')} | Tone: {ch.cfg['style']['tone']}\n"
        f"Title: {meta.get('title')}\nHook: {meta.get('hook')}\n"
        f"Thumbnail idea: {idea.get('thumbnail_concept', '')}\nGive 3 different options.",
        TEXT_SCHEMA, effort="low", task="thumbnail")
    return out["options"][:3]


def cover(img: Image.Image) -> Image.Image:
    img = img.convert("RGB")
    scale = max(W / img.width, H / img.height)
    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    # Tall pictures: keep the upper part, where faces and crowns usually are.
    left, top = (img.width - W) // 2, int((img.height - H) * 0.2)
    return img.crop((left, top, left + W, top + H))


def best_video_picture(video_dir: Path) -> Image.Image | None:
    shots_path = video_dir / "assets" / "shots.json"
    if not shots_path.exists():
        return None
    shots = json.loads(shots_path.read_text())["long"]
    # Prefer the hook's pictures: they were chosen for the most gripping moment.
    for s in sorted(shots, key=lambda s: (s["section"] != "HOOK", s["start"])):
        a = s.get("asset") or {}
        if a.get("media_type") == "image" and a.get("file"):
            return Image.open(video_dir / "assets" / a["file"])
    return None


def background(ch: Channel, meta: dict, video_dir: Path, from_video: bool, errors: list) -> Image.Image:
    own = video_dir / "thumbnails" / "background.jpg"
    if own.exists() and not from_video:
        return Image.open(own)
    if not from_video:
        concept = (meta.get("idea") or {}).get("thumbnail_concept") or meta.get("topic")
        prompt = (f"YouTube thumbnail background: {concept}. Strong single focal point on the "
                  f"right side, empty darker space on the left for text, high contrast. "
                  f"{ch.cfg['style'].get('ai_image_style', '')}")
        try:
            return Image.open(io.BytesIO(sources.ai_image(prompt, ch.cfg["style"].get("ai_image_model", "gpt-image-1"))))
        except Exception as e:
            errors.append(f"AI background failed ({e}); used a picture from the video instead.")
    pic = best_video_picture(video_dir)
    if pic is None:
        return Image.new("RGB", (W, H), ch.cfg["style"]["colors"]["background"])
    return pic


def _fit_font(draw, text: str, font_path: Path, max_w: int, max_h: int) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    words = text.split()
    for size in range(150, 40, -4):
        font = ImageFont.truetype(str(font_path), size)
        lines, cur = [], ""
        for w in words:
            trial = f"{cur} {w}".strip()
            if draw.textlength(trial, font=font) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur); cur = w
        lines.append(cur)
        height = len(lines) * size * 1.1
        if len(lines) <= 3 and height <= max_h and all(draw.textlength(l, font=font) <= max_w for l in lines):
            return font, lines
    return ImageFont.truetype(str(font_path), 44), [text]


def compose(bg: Image.Image, text: str, accent_word: str, ch: Channel) -> Image.Image:
    st = ch.cfg["style"]
    accent = st["colors"]["accent"]
    img = cover(bg)
    # Darken the left side so text always reads, whatever the picture.
    shade = Image.new("L", (W, H))
    sd = ImageDraw.Draw(shade)
    for x in range(W):
        sd.line([(x, 0), (x, H)], fill=int(225 * min(1.0, max(0.0, 1.25 - x / (W * 0.62)))))
    img = Image.composite(Image.new("RGB", (W, H), "black"), img, shade)

    draw = ImageDraw.Draw(img)
    font_path = FONTS / st.get("title_font_file", "Inter-Bold.otf")
    font, lines = _fit_font(draw, text.upper() if len(text) < 18 else text, font_path, int(W * 0.52), int(H * 0.62))
    size = font.size
    y = (H - len(lines) * size * 1.1) / 2
    for line in lines:
        x = 60
        for i, word in enumerate(line.split()):
            token = word + (" " if i < len(line.split()) - 1 else "")
            color = accent if word.strip(".,!?:;'\"").lower() == accent_word.strip(".,!?:;'\"").lower() else "white"
            draw.text((x + 5, y + 6), token, font=font, fill=(0, 0, 0))               # drop shadow
            draw.text((x, y), token, font=font, fill=color, stroke_width=max(3, size // 22), stroke_fill="black")
            x += draw.textlength(token, font=font)
        y += size * 1.1
    draw.rectangle([60, y + 10, 60 + 140, y + 22], fill=accent)                         # brand bar
    return img


def save_jpeg(img: Image.Image, path: Path) -> None:
    for q in (92, 85, 75):
        img.save(path, "JPEG", quality=q, optimize=True)
        if path.stat().st_size < 2_000_000:
            return


def preview(paths: list[Path], out: Path) -> None:
    """Three versions side by side at phone size (about 360 px wide)."""
    tw, th = 360, 203
    sheet = Image.new("RGB", (tw * len(paths) + 20 * (len(paths) + 1), th + 40), "#1a1a1a")
    for i, p in enumerate(paths):
        sheet.paste(Image.open(p).resize((tw, th), Image.LANCZOS), (20 + i * (tw + 20), 20))
    sheet.save(out, "JPEG", quality=90)


def run(channel: Channel, video_dir: Path, texts: list[str] | None = None, from_video: bool = False,
        draft: bool = False, **_):
    meta = video.read_meta(video_dir)
    if not meta.get("reviewed_by") and not draft:
        raise SystemExit(f"{video_dir.name}: script not approved yet (use --draft to preview).")
    errors: list[str] = []
    if texts:
        options = [{"text": t, "accent_word": t.split()[-1]} for t in texts[:3]]
    elif meta.get("thumbnail_texts"):
        options = [{"text": o["text"], "accent_word": o.get("accent_word") or o["text"].split()[-1]}
                   for o in meta["thumbnail_texts"][:3]]
    else:
        options = text_options(channel, meta)
    bg = background(channel, meta, video_dir, from_video, errors)
    out = video_dir / "thumbnails"
    out.mkdir(exist_ok=True)
    paths = []
    for letter, opt in zip("ABC", options):
        p = out / f"{letter}.jpg"
        save_jpeg(compose(bg, opt["text"], opt["accent_word"], channel), p)
        paths.append(p)
    preview(paths, out / "preview.jpg")
    thumbs = {p.stem: {"file": f"thumbnails/{p.name}", "text": o["text"]} for p, o in zip(paths, options)}
    if meta["status"] == "rendered" and not draft:
        video.set_status(video_dir, "thumbnail", thumbnails=thumbs)
    else:
        meta["thumbnails"] = thumbs
        video.write_meta(video_dir, meta)
    return {"thumbnails": thumbs, "errors": errors}
