"""Where pictures and clips come from. Every result carries its licence details.

- Wikimedia Commons: public-domain / CC images (no key). Only licences that allow
  commercial use and changes are accepted (no NC, no ND).
- Pexels: free stock video and photos (PEXELS_API_KEY), credit the creator.
- OpenAI images: AI-generated scenes (OPENAI_API_KEY).
"""
from __future__ import annotations

import base64
import html
import re
import time

import requests

from .config import env

# Wikimedia asks automated clients to identify themselves; a generic name, no personal details.
UA = {"User-Agent": "faceless-doc-pipeline/0.1 (python-requests; open-source video pipeline)"}


class SourceError(RuntimeError):
    pass


def _key(name: str) -> str:
    return env(name, required=False) or "filled-in-by-network-secret"


def _strip_html(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()


def licence_ok(short_name: str) -> bool:
    s = (short_name or "").lower()
    if re.search(r"\b(nc|nd)\b", s) or "fair use" in s:
        return False
    return s.startswith(("public domain", "pd", "cc0", "cc by", "cc-by", "attribution"))


def _polite_get(url: str, **kw) -> requests.Response:
    """GET that waits and retries when a free service says 'too many requests' (429)."""
    for wait in (2, 6, 15, None):
        r = requests.get(url, headers=UA, timeout=kw.pop("timeout", 60), **kw)
        if r.status_code != 429 or wait is None:
            return r
        time.sleep(float(r.headers.get("retry-after") or wait))
    return r


def commons_search(query: str, limit: int = 12, min_width: int = 1000) -> list[dict]:
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap", "gsrnamespace": 6, "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|extmetadata|size|mime", "iiurlwidth": 1920,
    }
    for wait in (5, 20, 60, None):   # "too busy" comes back as HTTP 200 with an error body
        r = _polite_get("https://commons.wikimedia.org/w/api.php", timeout=30, params=params)
        r.raise_for_status()
        err = r.json().get("error")
        if not err:
            break
        if wait is None:
            raise SourceError(f"Wikimedia Commons: {err.get('code')}: {err.get('info', '')[:120]}")
        time.sleep(wait)
    pages = sorted((r.json().get("query") or {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    out = []
    for p in pages:
        info = (p.get("imageinfo") or [{}])[0]
        md = info.get("extmetadata", {})
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        if info.get("width", 0) < min_width or not licence_ok(lic):
            continue
        author = _strip_html((md.get("Artist") or {}).get("value", "")) or "Unknown"
        out.append({
            "source": "wikimedia_commons", "media_type": "image",
            "id": p["title"], "title": p["title"].removeprefix("File:"),
            "download_url": info.get("thumburl") or info["url"],
            "page_url": info.get("descriptionurl", ""),
            "author": author, "licence": lic,
            "licence_url": (md.get("LicenseUrl") or {}).get("value", ""),
            "attribution": f"{p['title'].removeprefix('File:')} by {author}, {lic}, via Wikimedia Commons",
        })
    return out


def pexels_videos(query: str, limit: int = 8) -> list[dict]:
    r = requests.get("https://api.pexels.com/videos/search", timeout=30,
                     headers={"Authorization": _key("PEXELS_API_KEY")},
                     params={"query": query, "orientation": "landscape", "per_page": limit})
    if r.status_code in (401, 403):
        raise SourceError("Pexels key missing or invalid (PEXELS_API_KEY).")
    r.raise_for_status()
    out = []
    for v in r.json().get("videos", []):
        files = [f for f in v.get("video_files", []) if f.get("width") and f.get("file_type") == "video/mp4"]
        if not files:
            continue
        # Closest to 1920 wide without going under 1280 when possible.
        best = min(files, key=lambda f: (f["width"] < 1280, abs(f["width"] - 1920)))
        out.append({
            "source": "pexels", "media_type": "video", "id": f"pexels-video-{v['id']}",
            "title": query, "download_url": best["link"], "page_url": v.get("url", ""),
            "author": (v.get("user") or {}).get("name", "Unknown"),
            "licence": "Pexels License", "licence_url": "https://www.pexels.com/license/",
            "attribution": f"Video by {(v.get('user') or {}).get('name', 'Unknown')} on Pexels",
            "seconds": v.get("duration", 0),
        })
    return out


def pexels_photos(query: str, limit: int = 8) -> list[dict]:
    r = requests.get("https://api.pexels.com/v1/search", timeout=30,
                     headers={"Authorization": _key("PEXELS_API_KEY")},
                     params={"query": query, "orientation": "landscape", "per_page": limit})
    if r.status_code in (401, 403):
        raise SourceError("Pexels key missing or invalid (PEXELS_API_KEY).")
    r.raise_for_status()
    return [{
        "source": "pexels", "media_type": "image", "id": f"pexels-photo-{p['id']}",
        "title": p.get("alt") or query, "download_url": p["src"]["large2x"], "page_url": p.get("url", ""),
        "author": p.get("photographer", "Unknown"), "licence": "Pexels License",
        "licence_url": "https://www.pexels.com/license/",
        "attribution": f"Photo by {p.get('photographer', 'Unknown')} on Pexels",
    } for p in r.json().get("photos", [])]


def ai_image(prompt: str, model: str = "gpt-image-1") -> bytes:
    r = requests.post("https://api.openai.com/v1/images/generations", timeout=180,
                      headers={"Authorization": f"Bearer {_key('OPENAI_API_KEY')}"},
                      json={"model": model, "prompt": prompt, "size": "1536x1024", "n": 1})
    if r.status_code in (401, 403):
        raise SourceError("OpenAI key missing or invalid (OPENAI_API_KEY).")
    if not r.ok:
        raise SourceError(f"OpenAI image error {r.status_code}: {r.text[:300]}")
    return base64.b64decode(r.json()["data"][0]["b64_json"])


def download(url: str) -> bytes:
    r = _polite_get(url, timeout=120)
    r.raise_for_status()
    return r.content
