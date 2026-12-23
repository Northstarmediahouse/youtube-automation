import json,subprocess,os
# Run in a folder that holds audio_plan.json, lines.json and tight1_report.json; ep1_edl.json is written there.
E1=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../06_Video_Production/Ep01_The_Great_Backyard_Orbit'))
C=E1+'/clips/'; LT=E1+'/audio/lines_tight/'
plan=json.load(open('audio_plan.json')); T=json.load(open('tight1_report.json'))
L=json.loads(open('lines.json').read().replace('/home/user/adiang/episode1_audio/',E1+'/audio/'))   # lines.json still holds the old folder
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
def ts(x):m,s=x.split(':');return int(m)*60+int(s)
shots=[]
for p in plan:
    n=p['shot'];a,b=p['tc'].split('–');a,b=ts(a),ts(b)
    ls=C+f'lipsync/ls{n:02d}.mp4'; lip=os.path.exists(ls)
    src=ls if lip else C+f'shot{n:02d}.mp4'
    trim=0.2 if lip and n!=37 else (0.05 if lip else 0.0)
    avail=dur(src)-trim-0.04
    if not lip and not L.get(str(n)): avail*=1.08   # silent shots may run up to 8% slower
    if n==42: avail+=3.0   # end card may hold on the final frame under the logo
    lines=[]
    for c,path,d in L.get(str(n),[]):
        if lip: lines.append({'c':c,'path':path,'off':(0.15 if n==37 else 0.3)-trim,'d':d})
        else:
            tp=LT+os.path.basename(path); lines.append({'c':c,'path':tp,'off':0.6 if n==1 else 0.1,'d':T[os.path.basename(path)][0]})
    shots.append(dict(n=n,a=a,b=b,slot=b-a,lip=lip,src=src,trim=trim,avail=avail,lines=lines))
BR={7:2.0,31:2.0,32:2.25}  # bridge/reaction shots inside conversations + the bark beat stay short
for s in shots:
    if s['lines']:
        end=max(l['off']+l['d'] for l in s['lines'])
        s['dur']=min(s['avail'],max(1.25,end+0.25)) if s['n']!=1 else s['slot']
        s['fixed']=True
    elif s['n'] in BR: s['dur']=BR[s['n']]; s['fixed']=True
    else: s['dur']=s['slot']; s['fixed']=False
for it in range(50):
    tot=sum(s['dur'] for s in shots); need=150-tot
    flex=[s for s in shots if not s['fixed'] and s['dur']<s['avail']-1e-6]
    if abs(need)<1e-6 or not flex: break
    sl=sum(s['dur'] for s in flex)
    for s in flex: s['dur']=min(s['avail'],s['dur']*(1+need/sl))
print('total before frame snap',round(sum(s['dur'] for s in shots),3))
fr=[round(s['dur']*24) for s in shots]; fr[-1]+=3600-sum(fr)
t=0
for s,f in zip(shots,fr):
    s['dur']=f/24; s['start']=t; t+=s['dur']
print('total',t)
json.dump(shots,open('ep1_edl.json','w'),indent=0)
prev=None
for s in shots:
    for l in s['lines']:
        st=s['start']+l['off']
        if prev is not None and 0.5<st-prev<5: print('gap',s['n'],round(st-prev,2))
        prev=max(prev or 0,st+l['d'])
for s in shots: print(s['n'],s['slot'],round(s['dur'],2),round(s['avail'],2),'L' if s['lip'] else '')
