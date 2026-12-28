"""usage: python3 tools/handoff.py <channel folder> <NNN> <out dir> <short name> <A|B|C>
Copies an approved video's upload files under plain names and writes the copy-and-paste guide, times in Pacific."""
import datetime as dt, glob, pathlib, shutil, sys, zoneinfo
import yaml
ch, n, out, name, thumb = sys.argv[1:]
d = pathlib.Path(glob.glob(f"{ch}/videos/{n}*")[0]); o = pathlib.Path(out); o.mkdir(parents=True, exist_ok=True)
v, u, c = (yaml.safe_load(open(p)) for p in (d/"video.yaml", d/"upload/youtube.yaml", f"{ch}/channel.yaml"))
assert v.get("video_approved_by"), "not approved yet"
assert len(v["shorts_publish_at"]) == len(u["shorts"])
def pt(s):
    t = dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(zoneinfo.ZoneInfo("America/Los_Angeles"))
    return t.strftime("%a %b %-d, %Y at %-I:%M %p Pacific")
def put(src, dst):
    shutil.copy(d/src, o/dst); return dst
V = put("render/final.mp4", f"{name}_1_Full_Video.mp4"); T = put(f"thumbnails/{thumb}.jpg", f"{name}_Thumbnail_{thumb}.jpg")
C = put("render/final.srt", f"{name}_Captions.srt")
line = "=" * 60; box = lambda t: f"--- copy from here ---\n{t.strip()}\n--- to here ---\n"
assert len(u["video"]["description"]) <= 5000 and len(u["video"]["title"]) <= 100
g = [f"{name.upper()} UPLOAD GUIDE\nChannel: {c['name']} ({c['handle']})\n",
f"""{line}\nPART 1: THE FULL VIDEO\n{line}
1. Go to studio.youtube.com. Check the channel picture, top right, is {c['name']}.
2. Click Create, then Upload videos. Pick {V}
3. Title:\n{box(u['video']['title'])}
4. Description:\n{box(u['video']['description'])}
5. Thumbnail: upload {T}
6. Audience: No, it's not made for kids.
7. Click Show more. Altered content: Yes.
8. Tags:\n{box(', '.join(u['video']['tags']))}
9. Language: English. Category: Education.
10. Click Next. Add subtitles: Upload file, With timing, pick {C}
11. Keep clicking Next to Visibility. Choose Schedule:
    {pt(v['publish_at'])}
12. Click Schedule. Copy the video link. You need it for the Shorts.
"""]
for i, (s, w) in enumerate(zip(u["shorts"], v["shorts_publish_at"]), 1):
    f = put("render/" + s["file"], f"{name}_{i+1}_Short_{i}.mp4")
    g.append(f"""{line}\nPART {i+1}: SHORT {i}\n{line}
1. Create, Upload videos. Pick {f}
2. Title:\n{box(s['title'])}
3. Description. Replace {{FULL_VIDEO}} with the full video's link:\n{box(s['description'])}
4. Audience: No, it's not made for kids. Show more, Altered content: Yes.
5. Schedule: {pt(w)}
""")
g.append(f"""{line}\nON LAUNCH DAY, after the full video goes live\n{line}
1. On each Short: Edit, Related video, pick the full video.
2. Post this comment on the full video, then click the three dots and Pin:\n{box(u['video']['pinned_comment'])}
3. The end screen comes later. Batman will send those steps once the other videos are up.
""")
(o/f"{name}_UPLOAD_GUIDE.txt").write_text("\n".join(g), encoding="utf-8-sig", newline="\r\n")
