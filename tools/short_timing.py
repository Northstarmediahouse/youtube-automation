"""usage: python3 tools/short_timing.py <short_shots.json>, from the repo root, after the visuals stage and before assemble.  {"2-001": {"1": [[start, "query" | {"card":..,"sub":..}], ...]}}
Sets each Short's pictures to change on the words they match. Queries are cues already filled in the episode."""
import json,glob,sys
CH={"1":"channel-1-african-history","2":"channel-2-business-money-docs"}
for ep,sh in json.load(open(sys.argv[1])).items():
    p=glob.glob(f"{CH[ep[0]]}/videos/{ep[2:]}-*/assets/shots.json")[0]; J=json.load(open(p))
    have={s["query"]:s for l in [J["long"],*J["shorts"]] for s in l if (s.get("asset") or {}).get("file")}
    for n,rows in sh.items():
        old=J["shorts"][int(n)-1]; end=old[-1]["end"]; new=[]
        assert rows[0][0]==0 and [r[0] for r in rows]==sorted({r[0] for r in rows}) and rows[-1][0]<end,(ep,n)
        for i,(t,q) in enumerate(rows):
            e=rows[i+1][0] if i+1<len(rows) else end
            base={"beat":0,"section":old[0]["section"],"start":t,"end":e,"id":i}
            if isinstance(q,dict): new.append({**base,"kind":"text","query":q["card"],"on_screen":q.get("sub","")})
            else: new.append({**base,"kind":have[q]["kind"],"query":q,"on_screen":"","asset":have[q]["asset"]})
        J["shorts"][int(n)-1]=new; print(ep,n,len(new),"shots, longest",max(r["end"]-r["start"] for r in new))
    json.dump(J,open(p,"w"),indent=1,ensure_ascii=False)
