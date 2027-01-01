# Run in the folder that holds tight_report.json; ep2_edl.json is written there. Optional argument: path to the Episode 2 shot list.
import json,os,sys
SL=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../06_Video_Production/Ep02_The_Cardboard_Starship/shotlist.json')
S=json.load(open(SL,encoding='utf-8')); R=json.load(open('tight_report.json'))
L={}
for n,(d,_) in R.items():
    c,s=n[:-4].split('_shot'); L.setdefault(int(s),[]).append((c,d))
def ts(x):m,s=x.split(':');return int(m)*60+int(s)
slot={}
for k in S:
    sh=int(k)-1
    if sh<1: continue
    a,b=S[k][1].split('–'); slot[sh]=ts(b)-ts(a)
LEAD,TAIL=0.10,0.25
dur={};fixed={}
for sh in sorted(slot):
    if sh in L:
        d=max(x for _,x in L[sh])
        v=LEAD+d+TAIL
        if sh==19: v+=1.15          # call-and-response beat for viewers (music + sparkle fill)
        dur[sh]=max(1.25,v); fixed[sh]=True
    else:
        dur[sh]=slot[sh]; fixed[sh]=False
free=150-sum(v for k,v in dur.items() if fixed[k]); sil=sum(v for k,v in dur.items() if not fixed[k])
f=free/sil
for k in dur:
    if not fixed[k]: dur[k]*=f
# snap to frames, keep exact 150 s
fr={k:round(v*24) for k,v in dur.items()}; diff=3600-sum(fr.values()); fr[1]+=diff
t=0;out=[]
for k in sorted(fr):
    out.append({'shot':k,'start':round(t/24,4),'dur':round(fr[k]/24,4),'slot':slot[k],'dialogue':k in L})
    t+=fr[k]
json.dump(out,open('ep2_edl.json','w'),indent=0)
print('silent-shot stretch factor %.3f'%f)
for o in out: print(o['shot'],o['start'],o['dur'],o['slot'],'D' if o['dialogue'] else '')
# gaps between consecutive dialogue lines inside conversation runs
prev=None
for o in out:
    if o['dialogue']:
        s=o['start']+LEAD
        if prev and s-prev<4: print('gap before shot',o['shot'],round(s-prev,2))
        prev=s+max(x for _,x in L[o['shot']])
