"""one_short.py <channel id> <video folder number> <short number>: rebuild one Short only"""
import sys,json,glob
from pipeline import video
from pipeline.stages import assemble as a
from pipeline.config import load_channel
ch=load_channel(sys.argv[1]); d=sorted(ch.dir.glob(f"videos/{int(sys.argv[2]):03d}-*"))[0]; n=int(sys.argv[3])
s=json.load(open(d/"assets/shots.json"))["shorts"][n-1]; tl=json.load(open(d/"audio/timeline.json"))["shorts"][n-1]; m=video.read_meta(d)
mu=ch.dir/"music"/m["music"] if m.get("music") else a.pick_music(ch,int(sys.argv[2]))
print(a.build(ch,s,d/"audio"/tl["file"],[b["text"] for b in tl["timeline"]],mu,True,d/"assets",d/"render",f"short_{n}"),mu.name)
