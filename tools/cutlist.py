"""usage: PYTHONPATH=$PWD python3 tools/cutlist.py <channel folder number> <video number> <materials folder> [transcript folder]
Turns <video>/cuts.py into assets/shots.json. cuts.py holds CLIPS {name: pexels id}, PHOTOS {name: key in picked.json},
DRAWN {name: title}, OWN {name: (episode, file)}, AI {name: (file in clips/, title)}, FOCUS, LONG and SHORTS: rows of (seconds, name[, label]) or (seconds, (big line[, small line])).
Materials: picked.json, pics/<key>.jpg, clips/<id>.mp4, clips.json, drawn/<name>.png. A cut within 1.5 s of a spoken line in the transcript moves onto it."""
import glob, hashlib, json, shutil, sys
from pathlib import Path
from types import SimpleNamespace
from pipeline.stages.visuals import write_reports

def snap(rows, starts, total):
    """Move each cut to the nearest spoken line, never closer than 1.8 s to its neighbour."""
    out = []
    for r in rows:
        near = min(starts, key=lambda x: abs(x - r[0]), default=r[0])
        t = near if r[0] and abs(near - r[0]) <= 1.5 and (not out or near - out[-1][0] >= 1.8) else r[0]
        assert not out or t - out[-1][0] >= 1.5, (r, out[-1])
        out.append((t, *r[1:]))
    assert out[0][0] == 0 and total - out[-1][0] >= 1.5
    for a, b in zip(out, out[1:] + [(total,)]): assert b[0] - a[0] <= 25, a
    return out

def cc(name):
    """'CC BY-SA 4.0' -> its Creative Commons page; public domain has none."""
    kind, _, v = name.removeprefix("CC ").rpartition(" ")
    return f"https://creativecommons.org/licenses/{kind.lower()}/{v}/" if name.startswith("CC BY") else ""

def main(ch, n, mat, tx=None):
    V = Path(glob.glob(f"channel-{ch}*/videos/{n}*")[0]); A = V / "assets"; A.mkdir(exist_ok=True); M = Path(mat)
    c = dict(CLIPS={}, PHOTOS={}, DRAWN={}, OWN={}, AI={}, FOCUS={}); exec((V / "cuts.py").read_text(), c)
    tl, clips, pics = json.load(open(V / "audio/timeline.json")), json.load(open(M / "clips.json")), json.load(open(M / "picked.json"))
    lines = lambda f: [float(x.split("\t")[0]) for x in open(f"{tx}/{f}.txt")] if tx else []
    used = set()
    def asset(name):
        used.add(name); kind = "archival"
        if name in c["CLIPS"]:
            i = str(c["CLIPS"][name]); v = clips[i]; src = M / f"clips/{i}.mp4"; kind = "stock"
            a = dict(source="pexels", media_type="video", id=f"pexels-video-{i}", title=v["page"].split("/")[-2].rsplit("-", 1)[0].replace("-", " "), download_url="", page_url=v["page"],
                     author=v["who"], licence="Pexels License", licence_url="https://www.pexels.com/license/", attribution=f"Video by {v['who']} on Pexels ({v['page']})")
        elif name in c["OWN"]:
            ep, f = c["OWN"][name]; d = Path(glob.glob(f"channel-{ch}*/videos/{ep}*/assets")[0]); J = json.load(open(d / "shots.json")); kind = "stock"
            a = dict(next(s["asset"] for s in J["long"] + sum(J["shorts"], []) if (s.get("asset") or {}).get("file") == f)); src = d / f
        elif name in c["AI"]:
            f, title = c["AI"][name]; src = M / "clips" / f; kind = "stock"
            a = dict(source="ai", media_type="video" if f.endswith(".mp4") else "image", id=f"ai-{name}", title=title, download_url="", page_url="", author="AI (vidIQ)", licence="AI-generated", licence_url="", attribution="")
        elif name in c["DRAWN"]:
            kind = "map"; src = M / f"drawn/{name}.png"; isMap = name.startswith("map")
            a = dict(source="natural_earth" if isMap else "drawn", media_type="image", id=name, title=c["DRAWN"][name], download_url="", page_url="https://www.naturalearthdata.com/" if isMap else "",
                     author="Drawn for this channel", licence="Public domain" if isMap else "Own work", licence_url="", attribution="Map drawn from Natural Earth data (public domain)" if isMap else "Diagram drawn for this channel")
        else:
            key = c["PHOTOS"][name]; a = dict(pics[key])
            if a["licence"].startswith("CC BY") and (not a["author"].strip() or "nknown" in a["author"]): print("WHO TOOK THIS? this licence needs the photographer:", name, a["page_url"])
            a.setdefault("licence_url", cc(a["licence"])); src = M / f"pics/{key}.jpg"
        a["file"] = hashlib.sha256(f"{n}|{name}".encode()).hexdigest()[:12] + src.suffix; a["fell_back_to_ai"] = False
        dst = A / a["file"]  # the renderer redraws any file whose date changed, so copy only what changed
        if not dst.exists() or dst.stat().st_size != src.stat().st_size or dst.stat().st_mtime < src.stat().st_mtime: shutil.copy(src, dst)
        return kind, a
    def shots(rows, total, beats):
        for i, (t, what, *label) in enumerate(rows):
            b = max((k for k, x in enumerate(beats) if x["start"] <= t + .3), default=0)
            s = dict(beat=b, section=beats[b].get("section", ""), start=round(t, 3), end=round(rows[i + 1][0] if i + 1 < len(rows) else total, 3), id=i)
            if isinstance(what, tuple):
                s |= dict(kind="text", query=what[0], on_screen=what[1] if len(what) > 1 else "", asset=dict(source="none", media_type="text", id="text", file=None))
            else:
                kind, a = asset(what); s |= dict(kind=kind, query=a["title"], on_screen=label[0] if label else "", asset=a)
                if what in c["FOCUS"]: s["focus"] = c["FOCUS"][what]
            yield s
    long = list(shots(snap(c["LONG"], lines("narration"), tl["duration"]), tl["duration"], tl["beats"]))
    shorts = [list(shots(snap(r, lines(f"short_{k}"), s["timeline"][-1]["end"]), s["timeline"][-1]["end"], s["timeline"])) for k, (r, s) in enumerate(zip(c["SHORTS"], tl["shorts"]), 1)]
    assert len(shorts) == len(tl["shorts"])
    json.dump(dict(long=long, shorts=shorts), open(A / "shots.json", "w"), indent=1, ensure_ascii=False)
    write_reports(A, long, shorts, SimpleNamespace(ai_count=0, clips_used=[], errors=[]))
    print(len(long), "long shots;", [len(x) for x in shorts], "in Shorts; longest", round(max(s["end"] - s["start"] for s in long), 1),
          "; not used:", sorted({*c["CLIPS"], *c["PHOTOS"], *c["DRAWN"], *c["OWN"], *c["AI"]} - used))

if __name__ == "__main__":
    assert [r[0] for r in snap([(0, "a"), (5, "b"), (9, "c")], [0, 5.8, 20], 12)] == [0, 5.8, 9]
    assert cc("CC BY-SA 4.0") == "https://creativecommons.org/licenses/by-sa/4.0/" and not cc("Public domain")
    main(*sys.argv[1:])
