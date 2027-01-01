"""The publishing calendar: channel-*/calendar/plan.yaml -> video folders, Shorts dates,
production deadlines and docs/CALENDAR.md.

Each long video's Shorts go out on the days after it, spread so no day gets a pile-up
(about 1 to 2 Shorts a day per channel). Deadlines count back from the publish time:
script approved 7 days before, rendered 4 days before, scheduled on YouTube 2 days before.
The launch batch (launch: true) is due by LAUNCH_READY.
"""
from __future__ import annotations

from collections import Counter
from datetime import date, datetime, time, timedelta, timezone

import yaml

from . import video
from .config import ROOT, Channel

SHORTS_PER_VIDEO = 3
SHORTS_WINDOW = 6                    # days after the long video a Short may go out
DEADLINES = {"script approved": 7, "rendered": 4, "scheduled": 2}
LAUNCH_READY = date(2027, 1, 8)
LAUNCH_DEADLINES = {"script approved": date(2026, 12, 31), "rendered": date(2027, 1, 4),
                    "scheduled": LAUNCH_READY}   # the roadmap's launch-batch dates
DONE_BY = {"script approved": "approved", "rendered": "rendered", "scheduled": "scheduled"}


def publish_time(ch: Channel) -> time:
    hh, mm = (ch.cfg.get("upload", {}).get("publish_times_utc") or ["17:00"])[0].split(":")
    return time(int(hh), int(mm), tzinfo=timezone.utc)


def load(ch: Channel) -> list[dict]:
    p = ch.dir / "calendar" / "plan.yaml"
    if not p.exists():
        return []
    items = yaml.safe_load(p.read_text()).get("videos") or []
    t = publish_time(ch)
    for i in items:
        d = i["date"] if isinstance(i["date"], date) else date.fromisoformat(str(i["date"]))
        i["date"] = d
        i["at"] = datetime.combine(d, t)
    items.sort(key=lambda i: i["at"])
    assign_shorts(items)
    for i in items:
        i["deadlines"] = deadlines(i)
    return items


SHORT_SLOTS_HOURS = [0, 5, -5]   # same-day offsets from the publish time, so nothing shares a minute


def assign_shorts(items: list[dict]) -> None:
    """Fill the emptiest days first, earliest first, never the day of the long video.
    A long video counts as taken on its day, so a Short there goes out 5 hours after it; a
    third item that day goes 5 hours before. Two uploads never share a time."""
    per_day: Counter = Counter(i["date"] for i in items)
    for i in items:
        days, times = [], []
        for _ in range(SHORTS_PER_VIDEO):
            options = [i["date"] + timedelta(days=k) for k in range(1, SHORTS_WINDOW + 1)]
            options = [d for d in options if d not in days and per_day[d] < len(SHORT_SLOTS_HOURS)]
            best = min(options, key=lambda d: (per_day[d], d))
            times.append(datetime.combine(best, i["at"].timetz())
                         + timedelta(hours=SHORT_SLOTS_HOURS[per_day[best]]))
            per_day[best] += 1
            days.append(best)
        i["shorts"] = sorted(times)


def deadlines(item: dict) -> dict:
    out = {k: item["date"] - timedelta(days=n) for k, n in DEADLINES.items()}
    if item.get("launch"):
        out = {k: min(v, LAUNCH_DEADLINES[k]) for k, v in out.items()}
    return out


def iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def linked(ch: Channel) -> dict:
    """Video folders made from the plan, by planned date + title."""
    out = {}
    if not ch.videos_dir.exists():
        return out
    for d in video.list_videos(ch):
        m = video.read_meta(d)
        if m.get("planned_for"):
            out[(m["planned_for"], m.get("planned_title"))] = (d, m)
    return out


def create(ch: Channel) -> list:
    """Make a video folder for every planned video that doesn't have one yet."""
    have = linked(ch)
    made = []
    for i in load(ch):
        key = (i["date"].isoformat(), i["title"])
        if key in have:
            continue
        d = video.create_video(ch, i["topic"])
        m = video.read_meta(d)
        m.update(title=i["title"], title_options=[i["title"]], hook=i.get("hook"),
                 angle=i.get("angle"), pillar=i.get("pillar"),
                 idea={"angle": i.get("angle", ""), "accuracy_notes": i.get("accuracy", "none"),
                       "search_keywords": []},
                 publish_at=iso(i["at"]), shorts_publish_at=[iso(s) for s in i["shorts"]],
                 planned_for=i["date"].isoformat(), planned_title=i["title"], launch=bool(i.get("launch")))
        video.write_meta(d, m)
        made.append(d)
    return made


def status_rows(ch: Channel, today: date | None = None) -> list[dict]:
    """Each planned video with its folder status and the next deadline (late ones flagged)."""
    today = today or date.today()
    have = linked(ch)
    rows = []
    for i in load(ch):
        d, m = have.get((i["date"].isoformat(), i["title"]), (None, None))
        st = m["status"] if m else "not created"
        nxt, late = None, False
        for step, due in i["deadlines"].items():
            need = DONE_BY[step]
            if st == "not created" or video.STATUSES.index(st) < video.STATUSES.index(need):
                nxt, late = (step, due), due < today
                break
        rows.append({"item": i, "folder": d.name if d else None, "status": st, "next": nxt, "late": late})
    return rows


# ---------- docs/CALENDAR.md ----------

def _d(d: date) -> str:
    return d.strftime("%a %b %-d")


def render_md(channels: list[Channel]) -> str:
    plans = {ch.id: load(ch) for ch in channels}
    names = {ch.id: ch.cfg.get("name") for ch in channels}
    all_items = [i for p in plans.values() for i in p]
    if not all_items:
        return "# Calendar\n\nNo plan yet.\n"
    start = min(i["date"] for i in all_items)
    end = start + timedelta(days=29)

    out = [f"# 30-day publishing calendar: {_d(start)} to {_d(end)}, {end.year}", "",
           "Made by `python -m pipeline calendar` from each channel's `calendar/plan.yaml`. "
           "Edit the plan, not this file. Times are UTC.", ""]
    for ch in channels:
        p = plans[ch.id]
        n_long = sum(start <= i["date"] <= end for i in p)
        n_short = sum(start <= s.date() <= end for i in p for s in i["shorts"])
        out.append(f"- **{names[ch.id]}**: {n_long} long videos and {n_short} Shorts in the 30 days, "
                   f"at {publish_time(ch).strftime('%H:%M')} UTC.")
    out += ["", "## Day by day", "",
            "| Date | " + " | ".join(names[c.id] for c in channels) + " |",
            "|---|" + "---|" * len(channels)]
    day = start
    while day <= end:
        cells = []
        for ch in channels:
            longs = [i for i in plans[ch.id] if i["date"] == day]
            shorts = [i for i in plans[ch.id] for s in i["shorts"] if s.date() == day]
            bits = [f"**{i['title']}**" + (" (launch)" if i.get("launch") else "") for i in longs]
            if shorts:
                bits.append(f"{len(shorts)} Short{'s' if len(shorts) > 1 else ''}")
            cells.append("<br>".join(bits) or "-")
        out.append(f"| {_d(day)} | " + " | ".join(cells) + " |")
        day += timedelta(days=1)

    for ch in channels:
        out += ["", f"## {names[ch.id]}: videos and deadlines", "",
                "| # | Publish | Title | Pillar | Shorts | Script approved | Rendered | Scheduled |",
                "|---|---|---|---|---|---|---|---|"]
        for n, i in enumerate(plans[ch.id], 1):
            dl = i["deadlines"]
            out.append(f"| {n} | {_d(i['date'])}{' (launch)' if i.get('launch') else ''} | {i['title']} | "
                       f"{i.get('pillar', '').replace('_', ' ')} | "
                       f"{', '.join(s.strftime('%b %-d') for s in i['shorts'])} | "
                       f"{_d(dl['script approved'])} | {_d(dl['rendered'])} | {_d(dl['scheduled'])} |")

    out += ["", "## How the weeks run", "",
            f"- **Launch batch** (marked launch, 5 per channel): scripts approved by "
            f"{_d(LAUNCH_DEADLINES['script approved'])}, rendered by {_d(LAUNCH_DEADLINES['rendered'])}, "
            f"scheduled by {_d(LAUNCH_READY)}. Launch day has 2 videos per channel, so new visitors "
            "have something to binge.",
            "- **After launch**, each video's script is approved 7 days before it goes out, the render is done "
            "4 days before, and it is scheduled on YouTube 2 days before. That leaves a buffer for fixes.",
            "- **Weekly rhythm** (about 3 hours of your time a week):",
            "  - Monday: run `research` for both channels and swap in any stronger ideas for weeks 3-4.",
            "  - Monday and Thursday: Claude writes the next scripts; you review and `approve` them the same day.",
            "  - Tuesday and Friday: voice, visuals, render, thumbnails; you spot-check `render/REPORT.md`.",
            "  - Wednesday and Saturday: upload and schedule with `python -m pipeline upload`, then finish the Studio-only steps.",
            "- **Shorts** go out on the days after their long video and link to it, so each long video "
            "gets three more chances to be found.",
            "- **Black History Month** starts Feb 1: Chronicles leads with the Benin Bronzes that day.",
            "- Check progress any time: `python -m pipeline calendar` (late steps are flagged).", ""]
    return "\n".join(out)


def write_doc(channels: list[Channel]):
    p = ROOT / "docs" / "CALENDAR.md"
    p.write_text(render_md(channels))
    return p
