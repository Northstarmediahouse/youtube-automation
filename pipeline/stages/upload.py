"""Stage: upload. Puts the finished video, its Shorts, thumbnail and captions on YouTube.

Writes into the video folder:
  upload/youtube.yaml   title, description, tags for the video and each Short.
                        Made on the first run; edit it freely, later runs keep your edits
                        (--refresh-text writes it again).
  upload/STUDIO.md      the same, as a copy-paste checklist for uploading by hand in
                        YouTube Studio (the fallback if API uploads stop working).

The upload is resumable: every finished step (video, thumbnail, captions, each Short) is
recorded in video.yaml under `upload`, so a run stopped by the daily quota or the network
carries on where it left off.

Sign-in: one OAuth token per channel, from `python -m pipeline youtube-login <channel>`
(run where a browser is: your own computer). The token is read from
secrets/youtube_token_<channel>.json, or from the YOUTUBE_TOKEN_<CHANNEL> environment
variable (the file's JSON) in a cloud session. Before uploading, the token's channel is
checked against the handle in channel.yaml, so a video never lands on the wrong channel.
"""
from __future__ import annotations

import json
import os
import random
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

from .. import llm, video
from ..config import ROOT, Channel, client_secret_path

SCOPES = ["https://www.googleapis.com/auth/youtube.upload",
          "https://www.googleapis.com/auth/youtube.force-ssl"]   # captions, channel check
FULL_VIDEO = "{FULL_VIDEO}"          # replaced with the long video's link when Shorts go up
DESC_LIMIT = 5000                    # YouTube's description limit, in bytes
TAGS_LIMIT = 500
MIN_CHAPTER = 10                     # seconds; YouTube ignores chapters shorter than this
# Uploads have their own daily bucket (100 a day), so they cost nothing from the shared 10,000 units.
QUOTA = {"insert": 0, "thumbnail": 50, "captions": 400, "check": 1}
RETRY_STATUS = {500, 502, 503, 504}


class QuotaError(RuntimeError):
    pass


# ---------- text ----------

TEXT_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "chapter_titles": {"type": "array", "items": {"type": "string"}},
        "tags": {"type": "array", "items": {"type": "string"}},
        "hashtags": {"type": "array", "items": {"type": "string"}},
        "shorts": {"type": "array", "items": {
            "type": "object",
            "properties": {"title": {"type": "string"}, "description": {"type": "string"}},
            "required": ["title", "description"], "additionalProperties": False}},
    },
    "required": ["summary", "chapter_titles", "tags", "hashtags", "shorts"],
    "additionalProperties": False,
}


def stamp(seconds: float) -> str:
    s = int(seconds)
    h, m, s = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def usable_chapters(chapters: list[dict], total: float) -> list[dict]:
    """YouTube rules: first at 0:00, at least 3, each at least 10 s. Short ones merge back."""
    out: list[dict] = []
    for c in chapters:
        if out and c["start"] - out[-1]["start"] < MIN_CHAPTER:
            continue
        out.append(dict(c, start=0.0 if not out else c["start"]))
    while len(out) > 1 and total - out[-1]["start"] < MIN_CHAPTER:
        out.pop()
    return out if len(out) >= 3 else []


def script_text(video_dir: Path) -> str:
    p = video_dir / "script.md"
    return p.read_text() if p.exists() else ""


def write_text(ch: Channel, meta: dict, chapters: list[dict], shorts: list[dict], script: str) -> dict:
    """Claude writes the summary, chapter names, tags and Short descriptions."""
    chap = "\n".join(f"{i + 1}. [{c['section']}] {c['first_line']}" for i, c in enumerate(chapters))
    sh = "\n".join(f"{i + 1}. {s['title']}" for i, s in enumerate(shorts))
    return llm.generate_json(
        "You write YouTube metadata for a documentary channel. Be accurate to the script: no "
        "claim that is not in it, no clickbait, no emoji, no hype. summary: 2 to 3 sentences "
        "that open the description; put the main search phrase in the first sentence. "
        "chapter_titles: one per chapter given, same order, 2 to 6 words, specific to what "
        "happens (never 'Hook', 'Act 1' or 'Outro'; the first may be 'Intro'). tags: 10 to 15 "
        "search phrases people really type. hashtags: exactly 3, each starting with #. "
        "shorts: one per Short given, a title under 70 characters and a one or two sentence "
        "description.",
        f"Channel: {ch.cfg.get('name')} | Tone: {ch.cfg['style']['tone']}\n"
        f"Title: {meta.get('title')}\n\nChapters:\n{chap}\n\nShorts:\n{sh}\n\n"
        f"Script:\n{script[:30000]}",
        TEXT_SCHEMA, effort="medium", task="metadata")


def fallback_text(meta: dict, chapters: list[dict], shorts: list[dict]) -> dict:
    """Used when Claude is not available: plain but valid. Edit youtube.yaml before uploading."""
    names = ["Intro"] + [" ".join(c["first_line"].split()[:6]).rstrip(".,;:") for c in chapters[1:]]
    kw = (meta.get("idea") or {}).get("search_keywords") or [meta.get("topic") or ""]
    return {"summary": meta.get("hook") or meta.get("title") or "", "chapter_titles": names,
            "tags": [k for k in kw if k], "hashtags": [],
            "shorts": [{"title": s["title"], "description": ""} for s in shorts]}


def clean(s: str) -> str:
    return s.replace("<", "").replace(">", "").strip()


def fit_tags(tags: list[str]) -> list[str]:
    out, used = [], 0
    for t in dict.fromkeys(clean(t) for t in tags if t.strip()):
        cost = len(t) + (2 if " " in t else 0) + (1 if out else 0)   # quoted if it has spaces, plus comma
        if used + cost > TAGS_LIMIT:
            break
        out.append(t)
        used += cost
    return out


def tidy_artist(line: str) -> str:
    """Museum artist fields on Commons carry life dates, other spellings and raw data codes. Keep the name."""
    line = re.sub(r" Alternative names .*(?=, )", "", line)
    line = re.sub(r" \([^()]*(?:\d{4}|date QS)[^()]*\)(?=, )", "", line)
    line = re.sub(r"\b(?:Anonymous )?(unknown (?:author|artist))\b(?: ?\1| Formerly attributed.*(?=, ))*", "unknown artist", line, flags=re.I)
    return re.sub(r" by , ", " by unknown artist, ", line)


def short_credits(credits: str) -> str:
    """One line for all Pexels clips (their credit is optional), so the description fits YouTube's 5000 bytes."""
    pex = re.compile(r"^Video by (.+?) on Pexels\b.*$")
    lines = credits.strip().splitlines()
    names = sorted({" ".join(m[1].split()) for l in lines if (m := pex.match(l.strip()))})
    keep = [l for l in lines if not pex.match(l.strip())]
    wm = ", via Wikimedia Commons"
    if sum(wm in l for l in keep) > 15:          # photo-heavy video: say the source once, trim long file titles
        def trim(line: str) -> str:
            line = tidy_artist(line.replace(wm, ""))
            title, by, rest = line.rpartition(" by ")
            return title[:44].rstrip(" ,-(") + "…" + by + rest if len(title) > 46 else line
        photos = [trim(l) for l in keep if wm in l]
        keep = [l for l in keep if wm not in l] + ["Photos via Wikimedia Commons, some cropped:"] + photos
    return "\n".join(keep + (["Stock video from Pexels by " + ", ".join(names)] if names else []))


def group_by_artist(credits: str, sum_up_free: bool = False) -> str:
    """Name each photographer once, with their photos after the name: same credits, far fewer bytes.
    sum_up_free: public domain and CC0 pictures, which need no credit, become one line."""
    head, mark, photos = credits.partition("Photos via Wikimedia Commons, some cropped:\n")
    if not mark:
        return credits
    groups, rest = {}, []
    for line in photos.splitlines():
        title, by, who = line.rpartition(" by ")
        if by and not line.startswith(("Stock video", "Thumbnail:")):
            groups.setdefault(who, []).append(title[:26].rstrip(" ,-(…") + "…" if len(title) > 28 else title)
        else:
            rest.append(line)
    if sum_up_free:
        free = [who for who in groups if who.endswith((", Public domain", ", CC0"))]
        n = sum(len(groups.pop(who)) for who in free)
        rest = ([f"Public domain and CC0 pictures: {n}, from Wikimedia Commons"] if n else []) + rest
    return head + mark + "\n".join([f"{who}: {'; '.join(t)}" for who, t in groups.items()] + rest)


def long_description(ch: Channel, meta: dict, text: dict, chapters: list[dict], credits: str) -> str:
    parts = [text["summary"].strip()]
    disclaimer = (ch.cfg.get("monetization") or {}).get("disclaimer")
    if disclaimer:
        parts.append(disclaimer)
    if chapters:
        parts.append("Chapters\n" + "\n".join(
            f"{stamp(c['start'])} {clean(t)}" for c, t in zip(chapters, text["chapter_titles"])))
    if meta.get("sources"):
        parts.append("Sources\n" + "\n".join(f"- {u}" for u in meta["sources"]))
    if meta.get("ai_imagery_realistic"):
        parts.append("Some scenes are AI-generated illustrations, not historical photographs.")
    if credits.strip():
        parts.append(credits.strip())
    if text["hashtags"]:
        parts.append(" ".join(text["hashtags"][:3]))
    return "\n\n".join(p for p in parts if p)


def short_description(ch: Channel, text: str, hashtags: list[str]) -> str:
    parts = [text.strip(), f"Full story: {FULL_VIDEO}"]
    disclaimer = (ch.cfg.get("monetization") or {}).get("disclaimer")
    if disclaimer:
        parts.append(disclaimer)
    parts.append(" ".join(["#shorts"] + hashtags[:3]))   # YouTube shows the first 3 above the title
    return "\n\n".join(p for p in parts if p)


class _Literal(str):
    pass


yaml.SafeDumper.add_representer(
    _Literal, lambda d, s: d.represent_scalar("tag:yaml.org,2002:str", s, style="|"))


def _lit(s: str):
    return _Literal(s) if "\n" in s else s


def build_text(ch: Channel, meta: dict, video_dir: Path, errors: list) -> dict:
    render = meta.get("render") or {}
    total = (render.get("long") or {}).get("seconds") or 0
    cpath = video_dir / "render" / "chapters.json"
    raw = json.loads(cpath.read_text()) if cpath.exists() else []
    shorts = render.get("shorts") or []
    if meta.get("youtube_text"):
        text = dict(meta["youtube_text"])                 # written by hand, saved in video.yaml
    elif llm.can_write("metadata"):
        try:
            text = write_text(ch, meta, raw, shorts, script_text(video_dir))
        except llm.LLMError as e:
            errors.append(f"The AI could not write the description ({e}); used a plain version")
            text = fallback_text(meta, raw, shorts)
    else:
        errors.append("No ANTHROPIC_API_KEY (or FreeLLMAPI for metadata): plain description and "
                      "chapter names; edit youtube.yaml")
        text = fallback_text(meta, raw, shorts)
    if isinstance(text["chapter_titles"], dict):           # {section: title}, matched to chapters
        names = fallback_text(meta, raw, shorts)["chapter_titles"]
        text["chapter_titles"] = [text["chapter_titles"].get(c["section"]) or n for c, n in zip(raw, names)]
    if len(text["chapter_titles"]) != len(raw):
        text["chapter_titles"] = fallback_text(meta, raw, shorts)["chapter_titles"]
    named = [dict(c, title=t) for c, t in zip(raw, text["chapter_titles"])]
    chapters = usable_chapters(named, total)
    if raw and not chapters:
        errors.append("Fewer than 3 chapters of 10 s or more: no chapters in the description")
    cr = video_dir / "assets" / "credits.txt"
    credits = short_credits(cr.read_text()) if cr.exists() else ""
    if meta.get("thumbnail_credit"):
        credits = (credits.rstrip() + "\nThumbnail: " + meta["thumbnail_credit"]).strip()
    desc = long_description(ch, meta, dict(text, chapter_titles=[c["title"] for c in chapters]),
                            chapters, credits)
    for sum_up_free in (False, True):
        if len(desc.encode()) > DESC_LIMIT:
            shorter = group_by_artist(credits, sum_up_free)
            desc = long_description(ch, meta, dict(text, chapter_titles=[c["title"] for c in chapters]), chapters, shorter)
    out = {"video": {"title": clean(meta.get("title") or meta["topic"])[:100],
                     "description": _lit(desc), "tags": fit_tags(text["tags"]), "thumbnail": "A",
                     "pinned_comment": _lit((meta.get("pinned_comment") or "").strip())},
           "shorts": []}
    for i, s in enumerate(shorts):
        st = text["shorts"][i] if i < len(text["shorts"]) else {"title": s["title"], "description": ""}
        out["shorts"].append({"file": s["file"], "title": clean(st["title"])[:100],
                              "description": _lit(short_description(
                                  ch, st["description"], st.get("hashtags") or text["hashtags"]))})
    return out


def load_or_build(ch: Channel, meta: dict, video_dir: Path, refresh: bool, errors: list) -> dict:
    p = video_dir / "upload" / "youtube.yaml"
    if p.exists() and not refresh:
        return yaml.safe_load(p.read_text())
    data = build_text(ch, meta, video_dir, errors)
    p.parent.mkdir(exist_ok=True)
    p.write_text("# Edit anything here, then run the upload again. Your edits are kept.\n"
                 f"# {FULL_VIDEO} becomes the long video's link when the Shorts go up.\n"
                 + yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=1000))
    return yaml.safe_load(p.read_text())


def check_text(data: dict) -> list[str]:
    problems = []
    for name, item in [("video", data["video"])] + [(s["file"], s) for s in data.get("shorts", [])]:
        if not item.get("title") or len(item["title"]) > 100:
            problems.append(f"{name}: title must be 1 to 100 characters")
        for field in ("title", "description"):
            if re.search(r"[<>]", item.get(field) or ""):
                problems.append(f"{name}: YouTube does not allow < or > in the {field}")
        if len((item.get("description") or "").encode()) > DESC_LIMIT:
            problems.append(f"{name}: description is over {DESC_LIMIT} bytes")
    return problems


# ---------- schedule ----------

def parse_when(when: str, ch: Channel) -> datetime:
    """'2027-01-05' (at the channel's publish time), '2027-01-05 17:00' or full ISO; UTC."""
    s = when.strip().replace("T", " ").rstrip("Z")
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        s += " " + (ch.cfg.get("upload", {}).get("publish_times_utc") or ["17:00"])[0]
    try:
        dt = datetime.fromisoformat(s)
    except ValueError:
        raise SystemExit(f"Can't read the time '{when}'. Use 2027-01-05 or '2027-01-05 17:00' (UTC).")
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt.astimezone(timezone.utc)


def iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def schedule(ch: Channel, publish_at: datetime | None, n_shorts: int) -> tuple[str | None, list]:
    """Shorts go out after the long video, so their 'Full story' link already works."""
    if publish_at is None:
        return None, [None] * n_shorts
    offs = list(ch.cfg.get("upload", {}).get("shorts_offsets_hours") or [24, 48, 72])
    while len(offs) < n_shorts:
        offs.append(offs[-1] + 24)
    return iso(publish_at), [iso(publish_at + timedelta(hours=h)) for h in offs[:n_shorts]]


# ---------- Studio checklist ----------

def studio_md(ch: Channel, meta: dict, video_dir: Path, data: dict, when: str | None,
              short_times: list) -> str:
    v = data["video"]
    up = ch.cfg.get("upload", {})
    out = [f"# Upload by hand in YouTube Studio: {video_dir.name}", "",
           f"Channel: {ch.cfg.get('name')} ({ch.cfg.get('handle')}). Check the channel switcher first.", "",
           "## Long video", "",
           f"1. Create → Upload videos → `render/final.mp4`",
           "2. Title:", "", "```", v["title"], "```", "",
           "3. Description:", "", "```", v["description"].rstrip(), "```", "",
           f"4. Thumbnail: upload `thumbnails/{v.get('thumbnail', 'A')}.jpg`. Then use **Test & compare** "
           "and add the other two versions from `thumbnails/`.",
           "5. Audience: **No, it's not made for kids**.",
           "6. Show more → Altered or synthetic content: **"
           + ("Yes** (realistic AI imagery is used)" if meta.get("ai_imagery_realistic") else "No**"),
           f"7. Show more → Tags: `{', '.join(v['tags'])}`",
           f"8. Language: {ch.cfg.get('language', 'en')}. Category: {up.get('category_id', 27)} "
           "(27 = Education). Captions certification: none needed.",
           "9. Next → Video elements → Add subtitles → Upload file → With timing → `render/final.srt`. "
           "Add the end screen and cards listed below.",
           f"10. Visibility → Schedule: **{when or 'pick a time'}** (UTC; Studio shows your local time).",
           ""]
    if (v.get("pinned_comment") or "").strip():
        out += ["11. When it goes live: post this comment from the channel, then ⋮ → **Pin**. "
                "(YouTube's API can post a comment but cannot pin one, so this step is by hand.)", "",
                "```", v["pinned_comment"].rstrip(), "```", ""]
    from .. import endscreens
    out += endscreens.studio_section(video_dir, meta)
    for i, s in enumerate(data.get("shorts", [])):
        out += [f"## Short {i + 1}: `render/{s['file']}`", "",
                "Title:", "", "```", s["title"], "```", "",
                "Description (put the long video's link where it says {FULL_VIDEO}):", "",
                "```", s["description"].rstrip(), "```", "",
                "- Not made for kids. Related video: link the long video.",
                f"- Schedule: **{(short_times[i] if i < len(short_times) else None) or 'pick a time'}** (UTC)", ""]
    return "\n".join(out)


# ---------- YouTube API ----------

def token_path(ch: Channel) -> Path:
    return ROOT / "secrets" / f"youtube_token_{ch.id}.json"


def token_env(ch: Channel) -> str:
    return "YOUTUBE_TOKEN_" + ch.id.upper().replace("-", "_")


def credentials(ch: Channel):
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    raw = os.getenv(token_env(ch))
    path = token_path(ch)
    if raw:
        creds = Credentials.from_authorized_user_info(json.loads(raw), SCOPES)
    elif path.exists():
        creds = Credentials.from_authorized_user_file(str(path), SCOPES)
    else:
        raise SystemExit(f"Not signed in to YouTube for {ch.id}. On your own computer run:\n"
                         f"  python -m pipeline youtube-login {ch.id}\n"
                         f"then keep {path.relative_to(ROOT)} there, or (cloud session) put its "
                         f"contents in the {token_env(ch)} environment variable.")
    if not creds.valid:
        if not creds.refresh_token:
            raise SystemExit(f"YouTube sign-in for {ch.id} has expired. Run youtube-login again.")
        creds.refresh(Request())
        if not raw:
            _save(path, creds.to_json())
    return creds


def _save(path: Path, text: str) -> None:
    path.parent.mkdir(exist_ok=True)
    path.write_text(text)
    path.chmod(0o600)


def login(ch: Channel, open_browser: bool = True) -> str:
    """Browser sign-in; pick the channel's Brand Account in Google's chooser."""
    from google_auth_oauthlib.flow import InstalledAppFlow
    cs = client_secret_path()
    if not cs.exists():
        raise SystemExit(f"Missing {cs.relative_to(ROOT)}. See docs/YOUTUBE_API_SETUP.md.")
    flow = InstalledAppFlow.from_client_secrets_file(str(cs), SCOPES)
    creds = flow.run_local_server(port=0, open_browser=open_browser, prompt="consent",
                                  access_type="offline")
    yt = service(creds)
    handle = check_channel(yt, ch)
    _save(token_path(ch), creds.to_json())
    return handle


def service(creds):
    from googleapiclient.discovery import build
    return build("youtube", "v3", credentials=creds, cache_discovery=False)


def check_channel(yt, ch: Channel) -> str:
    """Make sure the signed-in channel is this one: by channel ID when channel.yaml has one
    (it never changes), otherwise by handle."""
    items = yt.channels().list(part="snippet", mine=True).execute().get("items") or []
    if not items:
        raise SystemExit("That Google account has no YouTube channel. Sign in again and pick the "
                         "channel's Brand Account.")
    sn = items[0]["snippet"]
    got = (sn.get("customUrl") or "").lower()
    want_id = ch.cfg.get("channel_id")
    if want_id and want_id != "TBD":
        if items[0].get("id") != want_id:
            raise SystemExit(f"Signed in to {got or sn.get('title')} ({items[0].get('id')}), but {ch.id} "
                             f"is channel {want_id}. Run youtube-login {ch.id} again and pick the right channel.")
        return got or sn.get("title", "")
    want = (ch.cfg.get("handle") or "").lower()
    if got != want:
        raise SystemExit(f"Signed in to {got or sn.get('title')}, but {ch.id} is "
                         f"{want}. Run youtube-login {ch.id} again and pick the right channel.")
    return got


def _reason(e) -> str:
    try:
        return json.loads(e.content)["error"]["errors"][0]["reason"]
    except Exception:
        return ""


def _call(fn, what: str):
    """Run an API call with retries; turn quota errors into QuotaError."""
    from googleapiclient.errors import HttpError
    for attempt in range(6):
        try:
            return fn()
        except HttpError as e:
            reason = _reason(e)
            if reason in ("quotaExceeded", "uploadLimitExceeded", "dailyLimitExceeded"):
                raise QuotaError(f"{what}: YouTube {reason}") from e
            if e.resp.status not in RETRY_STATUS or attempt == 5:
                raise SystemExit(f"{what} failed: HTTP {e.resp.status} {reason or e}") from e
        except (ConnectionError, TimeoutError, OSError):
            if attempt == 5:
                raise
        time.sleep(min(60, 2 ** attempt + random.random()))


def insert_video(yt, ch: Channel, path: Path, title: str, description: str, tags: list,
                 publish_at: str | None, synthetic: bool, privacy: str = "private") -> str:
    from googleapiclient.http import MediaFileUpload
    lang = ch.cfg.get("language", "en")
    status = {"privacyStatus": privacy, "selfDeclaredMadeForKids": False,
              "containsSyntheticMedia": bool(synthetic)}
    if publish_at:
        status["publishAt"] = publish_at
    body = {"snippet": {"title": title, "description": description, "tags": tags,
                        "categoryId": str(ch.cfg.get("upload", {}).get("category_id", 27)),
                        "defaultLanguage": lang, "defaultAudioLanguage": lang},
            "status": status}
    media = MediaFileUpload(str(path), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = _call(req.next_chunk, f"Uploading {path.name}")
    return resp["id"]


def set_thumbnail(yt, video_id: str, path: Path) -> None:
    from googleapiclient.http import MediaFileUpload
    _call(lambda: yt.thumbnails().set(videoId=video_id, media_body=MediaFileUpload(
        str(path), mimetype="image/jpeg")).execute(), "Setting the thumbnail")


def add_captions(yt, video_id: str, path: Path, lang: str) -> None:
    from googleapiclient.http import MediaFileUpload
    body = {"snippet": {"videoId": video_id, "language": lang, "name": "", "isDraft": False}}
    _call(lambda: yt.captions().insert(part="snippet", body=body, media_body=MediaFileUpload(
        str(path), mimetype="application/octet-stream")).execute(), "Adding captions")


# ---------- unlisted test ----------

def video_status(yt, video_id: str) -> dict:
    """Privacy and upload state as YouTube has them now ({} if the video is gone)."""
    items = _call(lambda: yt.videos().list(part="status", id=video_id).execute(),
                  "Checking the video").get("items") or []
    return items[0]["status"] if items else {}


def test_upload(ch: Channel, yt=None, tries: int = 6, wait: float = 10) -> tuple[str, dict]:
    """Upload a 10-second clip as unlisted: does YouTube still lock API uploads to private?"""
    yt = yt or service(credentials(ch))
    check_channel(yt, ch)
    vid = insert_video(yt, ch, ROOT / "pipeline" / "upload_test.mp4", "Upload test (safe to delete)",
                       "Testing uploads. Not for viewers.", [], None, False, privacy="unlisted")
    status = {}
    for _ in range(tries):
        time.sleep(wait)
        status = video_status(yt, vid)
        if status.get("uploadStatus") not in (None, "uploaded"):     # uploaded = still processing
            break
    return vid, status


# ---------- stage ----------

def run(channel: Channel, video_dir: Path, when: str | None = None, private: bool = False,
        prepare_only: bool = False, refresh_text: bool = False, thumb: str | None = None,
        captions: bool = True, shorts: bool = True, yt=None, **_) -> dict:
    meta = video.read_meta(video_dir)
    if not meta.get("reviewed_by"):
        raise SystemExit(f"{video_dir.name}: script not approved by a human yet.")
    if meta["status"] not in ("thumbnail", "scheduled", "published"):
        raise SystemExit(f"{video_dir.name}: not ready (status '{meta['status']}'). "
                         "Render it and make thumbnails first.")
    final = video_dir / "render" / "final.mp4"
    if not final.exists():
        raise SystemExit(f"{video_dir.name}: render/final.mp4 is missing. Run assemble again.")

    errors: list[str] = []
    data = load_or_build(channel, meta, video_dir, refresh_text, errors)
    if thumb:
        data["video"]["thumbnail"] = thumb.upper()
    up = meta.get("upload") or {}

    saved = up.get("publish_at") or meta.get("publish_at")      # a resumed run keeps its schedule
    publish_at = parse_when(when, channel) if when else (parse_when(saved, channel) if saved else None)
    if private:
        publish_at = None
    if up.get("video_id") and (iso(publish_at) if publish_at else None) != up.get("publish_at"):
        raise SystemExit(f"{video_dir.name} is already on YouTube with schedule "
                         f"{up.get('publish_at') or 'none (private)'}. Change it in Studio instead.")
    if publish_at and publish_at < datetime.now(timezone.utc) + timedelta(minutes=15) \
            and not up.get("video_id"):
        raise SystemExit(f"Publish time {iso(publish_at)} is in the past or under 15 minutes away.")
    shorts_data = data.get("shorts", []) if shorts else []
    when_iso, short_times = schedule(channel, publish_at, len(shorts_data))
    planned = meta.get("shorts_publish_at") or []
    if publish_at and not when and planned:                # dates from the calendar plan
        short_times = (planned + short_times[len(planned):])[:len(shorts_data)]
    (video_dir / "upload" / "STUDIO.md").write_text(
        studio_md(channel, meta, video_dir, data, when_iso, short_times))
    from .. import endscreens
    problems = check_text(data) + endscreens.problems(meta)

    result = {"errors": errors, "problems": problems, "publish_at": when_iso, "uploaded": [],
              "quota_used": 0, "stopped": None}
    if prepare_only or problems:
        if when_iso:
            meta["publish_at"] = when_iso
            video.write_meta(video_dir, meta)
        return result

    if not channel.cfg.get("upload", {}).get("api_audited") and not private:
        raise SystemExit(
            f"{channel.dir.name}/channel.yaml says YouTube locks this project's API uploads to private, "
            "so the schedule would never go public.\n"
            f"  - Upload by hand with {video_dir.name}/upload/STUDIO.md\n"
            f"  - Check whether the lock is still on: python -m pipeline youtube-test {channel.id}\n"
            f"  - If that says PASS: set upload.api_audited: true in {channel.dir.name}/channel.yaml")

    thumb_file = video_dir / "thumbnails" / f"{data['video'].get('thumbnail', 'A')}.jpg"
    if not thumb_file.exists():
        raise SystemExit(f"Missing {thumb_file.relative_to(video_dir)}")

    yt = yt or service(credentials(channel))
    check_channel(yt, channel)
    result["quota_used"] += QUOTA["check"]
    synthetic = bool(meta.get("ai_imagery_realistic"))
    lang = channel.cfg.get("language", "en")

    def save():
        meta["upload"] = up
        video.write_meta(video_dir, meta)

    try:
        if not up.get("video_id"):
            v = data["video"]
            up["video_id"] = insert_video(yt, channel, final, v["title"], v["description"], v["tags"],
                                          when_iso, synthetic)
            up["publish_at"] = when_iso
            result["quota_used"] += QUOTA["insert"]
            result["uploaded"].append("final.mp4")
            save()
        vid = up["video_id"]
        if not up.get("thumbnail"):
            set_thumbnail(yt, vid, thumb_file)
            up["thumbnail"] = thumb_file.name
            result["quota_used"] += QUOTA["thumbnail"]
            save()
        srt = video_dir / "render" / "final.srt"
        if captions and srt.exists() and not up.get("captions"):
            add_captions(yt, vid, srt, lang)
            up["captions"] = True
            result["quota_used"] += QUOTA["captions"]
            save()
        done = {s["file"]: s for s in up.get("shorts", [])}
        for s, t in zip(shorts_data, short_times):
            if s["file"] in done:
                continue
            path = video_dir / "render" / s["file"]
            if not path.exists():
                errors.append(f"{s['file']} not found; skipped")
                continue
            desc = s["description"].replace(FULL_VIDEO, f"https://youtu.be/{vid}")
            sid = insert_video(yt, channel, path, s["title"], desc, data["video"]["tags"], t, synthetic)
            up.setdefault("shorts", []).append({"file": s["file"], "video_id": sid, "publish_at": t})
            result["quota_used"] += QUOTA["insert"]
            result["uploaded"].append(s["file"])
            save()
    except QuotaError as e:
        result["stopped"] = (f"{e}. Progress is saved; run the same command after the quota "
                             "resets (midnight Pacific time) and it carries on.")
        return result

    meta["youtube_id"] = up["video_id"]
    if when_iso:
        meta["publish_at"] = when_iso
        if meta["status"] == "thumbnail":
            meta["status"] = "scheduled"
    save()
    return result
