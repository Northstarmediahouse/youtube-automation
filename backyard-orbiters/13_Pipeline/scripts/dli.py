# usage: dli.py outdir NN=taskid ... ; downloads finished images found in transcript, records kf3_tasks.json
import sys,subprocess,re,json,os
T='/root/.claude/projects/-home-user/384349a3-618f-5043-9e2e-6d1eee814107.jsonl'
out=sys.argv[1]; want=dict(a.split('=',1) for a in sys.argv[2:]); urls={}
for l in open(T):
    if 'kind' not in l: continue
    s=l.replace('\\\\','\\').replace('\\"','"').replace('\\u0026','&')
    for n,tid in want.items():
        for m in re.finditer(r'"kind":"image","url":"(https://[^"]+)","taskId":"'+tid+'"',s): urls[n]=m.group(1)
TJ='/tmp/claude-0/s/804626795225/scratchpad/kf3_tasks.json'
tj=json.load(open(TJ)) if os.path.exists(TJ) else {}
for n in want:
    u=urls.get(n)
    if not u: print(n,'NO URL'); continue
    f=f'{out}/{n}.png'; subprocess.run(['curl','-s','-o',f,u],check=True)
    tj[n]=want[n]
    print(n, subprocess.run(['identify','-format','%wx%h',f],capture_output=True,text=True).stdout)
json.dump(tj,open(TJ,'w'),indent=0)
