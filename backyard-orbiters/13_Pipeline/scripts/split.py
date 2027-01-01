# Cuts the Episode 1 voice tracks into lines. Run in a work folder: lines/ and lines.json are written there, so the project's own lines stay safe.
import subprocess,re,json,sys,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]  # the Backyard_Orbiters folder
V=str(ROOT/'06_Video_Production/Ep01_The_Great_Backyard_Orbit/audio/voices')+'/'; O=os.getcwd()+'/lines/'
os.makedirs(O,exist_ok=True)
files={'chol':('chol_charon.wav',[5,8,14,18,22,36,40]),'maria':('maria_kore.wav',[6,13,27,39,40]),
'kamau':('kamau_fenrir.wav',[10,16,25,38,40]),'anyiel':('anyiel_zephyr.wav',[11,17,26,33,37,40]),'sebastian':('sebastian_puck.wav',[1,19,41])}
out={}
for c,(f,shots) in files.items():
    dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',V+f]))
    log=subprocess.run(['ffmpeg','-i',V+f,'-af','silencedetect=n=-35dB:d=0.45','-f','null','-'],capture_output=True,text=True).stderr
    s=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',log)]; e=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',log)]
    segs=[];cur=0.0
    for a,b in zip(s,e):
        if a-cur>0.25: segs.append((cur,a))
        cur=b
    if dur-cur>0.25: segs.append((cur,dur))
    print(c,len(segs),len(shots),[(round(a,2),round(b,2)) for a,b in segs])
    if len(segs)!=len(shots): sys.exit('mismatch '+c)
    for (a,b),sh in zip(segs,shots):
        a=max(0,a-0.06);b=min(dur,b+0.08);p=f'{O}{c}_shot{sh:02d}.wav'
        subprocess.run(['ffmpeg','-v','error','-y','-i',V+f,'-ss',f'{a:.3f}','-to',f'{b:.3f}','-af','afade=t=in:d=0.03,areverse,afade=t=in:d=0.05,areverse','-ar','48000','-ac','2',p],check=True)
        out.setdefault(sh,[]).append((c,p,round(b-a,2)))
json.dump(out,open('lines.json','w'),indent=1)
