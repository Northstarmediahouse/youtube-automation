"""Read-only YouTube Data API v3 helpers (API key, no OAuth).

Quota (10,000 units/day by default): search = 100 units, videos/channels list = 1 unit
per call of up to 50 ids. One research run with 6 queries costs about 610 units.
"""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

import requests

from .config import env

BASE = "https://www.googleapis.com/youtube/v3"


class Quota:
    used = 0


def _get(path: str, **params) -> dict:
    # Key goes in a header (not the URL) so it never shows up in logs. In the cloud
    # environment the key can be a Network secret: the proxy fills in this header.
    key = env("YOUTUBE_API_KEY", required=False) or "filled-in-by-network-secret"
    r = requests.get(f"{BASE}/{path}", params=params,
                     headers={"X-goog-api-key": key}, timeout=30)
    if r.status_code in (400, 403) and "API key" in r.text:
        raise RuntimeError("YouTube API key missing or invalid. Set YOUTUBE_API_KEY "
                           "(or a Network secret for www.googleapis.com, header X-goog-api-key).")
    if r.status_code == 403 and "quota" in r.text.lower():
        raise RuntimeError("YouTube API daily quota used up. Try again after midnight Pacific.")
    r.raise_for_status()
    return r.json()


def iso_duration_seconds(d: str) -> int:
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return 0
    days, h, mi, s = (int(x or 0) for x in m.groups())
    return days * 86400 + h * 3600 + mi * 60 + s


def search_video_ids(query: str, months: int = 24, max_results: int = 25) -> list[str]:
    after = (datetime.now(timezone.utc) - timedelta(days=30 * months)).strftime("%Y-%m-%dT%H:%M:%SZ")
    data = _get("search", part="id", q=query, type="video", order="viewCount",
                publishedAfter=after, maxResults=max_results, relevanceLanguage="en")
    Quota.used += 100
    return [i["id"]["videoId"] for i in data.get("items", [])]


def _batched(ids, n=50):
    ids = list(dict.fromkeys(ids))
    for i in range(0, len(ids), n):
        yield ids[i:i + n]


def video_details(ids: list[str]) -> list[dict]:
    out = []
    for chunk in _batched(ids):
        data = _get("videos", part="snippet,statistics,contentDetails", id=",".join(chunk))
        Quota.used += 1
        for v in data.get("items", []):
            st, sn = v.get("statistics", {}), v["snippet"]
            out.append({
                "video_id": v["id"],
                "title": sn["title"],
                "channel_id": sn["channelId"],
                "channel_title": sn["channelTitle"],
                "published_at": sn["publishedAt"],
                "views": int(st.get("viewCount", 0)),
                "likes": int(st.get("likeCount", 0)),
                "comments": int(st.get("commentCount", 0)),
                "seconds": iso_duration_seconds(v["contentDetails"].get("duration")),
            })
    return out


def channel_subscribers(channel_ids: list[str]) -> dict[str, int]:
    subs = {}
    for chunk in _batched(channel_ids):
        data = _get("channels", part="statistics", id=",".join(chunk))
        Quota.used += 1
        for c in data.get("items", []):
            subs[c["id"]] = int(c["statistics"].get("subscriberCount", 0) or 0)
    return subs


def score_outliers(videos: list[dict], subs: dict[str, int], now: datetime | None = None) -> list[dict]:
    """Outlier = views far above what the channel's size predicts.

    outlier_score = views / max(subscribers, 1000). A small channel with a huge video
    signals a topic people want, not just a big brand's reach.
    """
    now = now or datetime.now(timezone.utc)
    for v in videos:
        s = subs.get(v["channel_id"], 0)
        age_days = max((now - datetime.fromisoformat(v["published_at"].replace("Z", "+00:00"))).days, 1)
        v["subscribers"] = s
        v["views_per_day"] = round(v["views"] / age_days)
        v["outlier_score"] = round(v["views"] / max(s, 1000), 2)
    return sorted(videos, key=lambda v: v["outlier_score"], reverse=True)
