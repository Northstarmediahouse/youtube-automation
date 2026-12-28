"""Run from the repo root with PYTHONPATH=$PWD and WORK=<folder for its working files>.
buildcut.py <1-003>: long cut + Shorts cuts from cut<ep>.json ({"long":[[t,cue]],"1":..}) on a pristine base; "@x" = extra picture. Rewrites shots.json and credits."""
import json,glob,sys,os,shutil,copy
from pathlib import Path
from types import SimpleNamespace
from pipeline.stages.visuals import write_reports
S=os.environ["WORK"]+"/"; ep=sys.argv[1]; k=ep.replace("-",""); a=Path(glob.glob(f"channel-{ep[0]}-*/videos/{ep[2:]}-*/assets")[0]); base=S+f"base{k}.json"
if not os.path.exists(base): shutil.copy(a/"shots.json",base)
J=json.load(open(base)); C=json.load(open(S+f"cut{k}.json")); X=json.load(open(S+f"extra{k}.json")) if os.path.exists(S+f"extra{k}.json") else {}
pool=[s for s in J["long"]+sum(J["shorts"],[]) if s["kind"]=="text" or (s.get("asset") or {}).get("file")]
def build(cut,old):
    out=[]; end=old[-1]["end"]
    for i,(t,q,*lab) in enumerate(cut):
        e=cut[i+1][0] if i+1<len(cut) else end; assert 3<=e-t<=20,(t,q,e-t)
        if q[0]=="@": s={"kind":"archival","query":"UNESCO "+q[1:],"on_screen":"","asset":X[q[1:]]}
        elif q[0]=="#": s={"kind":"text","query":q[1:].split("|")[0],"on_screen":q[1:].split("|")[1],"asset":{"source":"none","media_type":"text","id":"text-added","file":None}}
        else:
            m=[s for s in pool if s["query"]==q] or [s for s in pool if s["query"].startswith(q)]; assert m,q
            s=copy.deepcopy(m[0])
        if lab: s["on_screen"]=lab[0]
        b=[x for x in old if x["start"]<=t+.01][-1]; s.update(start=t,end=e,beat=b["beat"],section=b["section"],id=i); out.append(s)
    seen={"Zimbabwe, 1980"}                       # those stamps are not dated 1980
    for s in out:
        if s["kind"]=="text": continue
        if s["kind"]=="map" or s["on_screen"] in seen or (s["on_screen"]=="Once upon a time" and s["start"]): s["on_screen"]=""   # maps carry their own title; a label shows once
        if s["on_screen"]: seen.add(s["on_screen"])
        if s["query"]=="flag of Zimbabwe": s["kind"]="map"                 # never zoomed in past its edges
    assert cut[0][0]==0; return out
cards={s["query"] for s in J["long"] if s["kind"]=="text"}
L=build(C["long"],J["long"]); Sh=[build(C[str(i+1)],o) for i,o in enumerate(J["shorts"])]
J["long"],J["shorts"]=L,Sh; json.dump(J,open(a/"shots.json","w"),indent=1,ensure_ascii=False)
write_reports(a,L,Sh,SimpleNamespace(ai_count=0,clips_used=[],errors=[]))
print(ep,len(L),"long,",[len(x) for x in Sh],"Shorts; unused cards:",cards-{s["query"] for s in L}); print((a/"credits.txt").read_text())
