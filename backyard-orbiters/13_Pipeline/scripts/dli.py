# usage: dli.py outdir NN=taskid ... ; downloads finished images found in transcript, records kf3_tasks.json
import sys,subprocess,re,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]  # the Backyard_Orbiters folder
# every Claude Code transcript on this machine, oldest first so the newest link wins
TS=sorted(Path.home().glob('.claude/projects/*/*.jsonl'),key=os.path.getmtime)
out=sys.argv[1]; want=dict(a.split('=',1) for a in sys.argv[2:]); urls={}
for l in (l for t in TS for l in open(t)):
    if 'kind' not in l: continue
    s=l.replace('\\\\','\\').replace('\\"','"').replace('\\u0026','&')
    for n,tid in want.items():
        for m in re.finditer(r'"kind":"image","url":"(https://[^"]+)","taskId":"'+tid+'"',s): urls[n]=m.group(1)
TJ=ROOT/'13_Pipeline/data/kf3_tasks.json'
tj=json.load(open(TJ)) if os.path.exists(TJ) else {}
for n in want:
    u=urls.get(n)
    if not u: print(n,'NO URL'); continue
    f=f'{out}/{n}.png'; subprocess.run(['curl','-s','-o',f,u],check=True)
    tj[n]=want[n]
    print(n, subprocess.run(['identify','-format','%wx%h',f],capture_output=True,text=True).stdout)
json.dump(tj,open(TJ,'w'),indent=0)
