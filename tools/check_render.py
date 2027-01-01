"""Run from the repo root with PYTHONPATH=$PWD and WORK=<folder for its working files>.
check_render.py <002, or 2-006 for channel 2> <0|1|2|3|long|shorts>: 0-3 decode, loudness, black and silence of the long video or a Short; long, shorts = one frame per shot on a sheet"""
import json,glob,os,sys,subprocess,io,re
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image,ImageDraw
S=os.environ["WORK"]+"/"; n=sys.argv[1]; ch,num=n.split("-") if "-" in n else ("1",n); d=glob.glob(f"channel-{ch}*/videos/{num}-*")[0]; J=json.load(open(d+"/assets/shots.json"))
def run(*a): return subprocess.run(a,capture_output=True)
def grab(f,t): return Image.open(io.BytesIO(run("ffmpeg","-v","error","-ss",str(t),"-i",f,"-frames:v","1","-vf","scale=480:-2","-f","mjpeg","-").stdout))
vids=[(d+"/render/final.mp4",J["long"])]+[(sorted(glob.glob(d+f"/render/*short*{i+1}*.mp4"))[0],s) for i,s in enumerate(J["shorts"])]
def info(v):
    f=v[0]; e=run("ffmpeg","-hide_banner","-nostats","-i",f,"-vf","scale=160:-2,blackdetect=d=0.4","-af","silencedetect=n=-50dB:d=1.2,ebur128=peak=true","-f","null","-").stderr.decode()
    p=run("ffprobe","-v","error","-show_entries","stream=codec_name,width,height,avg_frame_rate:format=duration","-of","csv=p=0",f).stdout.decode().split()
    return f.split("/")[-1],p,"planned %.1f"%v[1][-1]["end"],re.findall(r"I:\s+(-[\d.]+) LUFS",e)[-1:],re.findall(r"Peak:\s+(-?[\d.]+)",e)[-1:],"black",re.findall(r"black_start:\S+",e),"silent",re.findall(r"silence_start: \S+",e),"errors",[l for l in e.splitlines() if "rror" in l or "corrupt" in l][:3]
def sheet(f,L,out,cols,W,H):
    fr=list(T(3).map(lambda s:grab(f,min(s["start"]+2.2,(s["start"]+s["end"])/2)),L)); im=Image.new("RGB",(W*cols,(H+14)*((len(L)+cols-1)//cols))); dr=ImageDraw.Draw(im)
    for i,(s,r) in enumerate(zip(L,fr)): im.paste(r.resize((W,H)),(i%cols*W,i//cols*(H+14))); dr.text((i%cols*W+2,i//cols*(H+14)+H),f"{s['start']:.0f}s",fill="yellow")
    im.save(out,quality=85)
M=sys.argv[2]
if M in '0123': print(*info(vids[int(M)])); sys.exit()
if M=='long': sheet(*vids[0],S+f"fr{n}.jpg",7,320,180); sys.exit()
al=[(f,s) for f,L in vids[1:] for s in L]; fr=[grab(f,s["start"]+min(2.2,(s["end"]-s["start"])/2)) for f,s in al]
im=Image.new("RGB",(14*216,384*3)); y=0
i=0
for r,(f,L) in enumerate(vids[1:]):
    for c,s in enumerate(L):
        if c<14: im.paste(fr[i].resize((216,384)),(c*216,r*384))
        i+=1
im.save(S+f"fs{n}.jpg",quality=85)
