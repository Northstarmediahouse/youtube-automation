import json,subprocess,re,glob,os
import sys
SRC,DST,REP=sys.argv[1],sys.argv[2],sys.argv[3]; CD=sys.argv[4] if len(sys.argv)>4 else '_shot45'; GR=sys.argv[5] if len(sys.argv)>5 else '_shot48'
def segs(p):
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
    e=subprocess.run(['ffmpeg','-hide_banner','-i',p,'-af','silencedetect=n=-38dB:d=0.12','-f','null','-'],capture_output=True,text=True).stderr
    s=[float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)]; t=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]
    sil=list(zip(s,t+[d]*(len(s)-len(t))))
    out=[];cur=0.0
    for a,b in sil:
        if a>cur+0.01: out.append([cur,a])
        cur=b
    if cur<d-0.01: out.append([cur,d])
    return [[max(0,a-0.03),min(d,b+0.06)] for a,b in out]
def render(p,parts,dst):
    # parts: list of (start,end,tempo,place_at)
    fc=[];lab=[]
    for i,(a,b,tp,at) in enumerate(parts):
        f=f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS'+(f',atempo={tp:.3f}' if abs(tp-1)>0.01 else '')+f',afade=t=in:d=0.015,areverse,afade=t=in:d=0.03,areverse,adelay={int(at*1000)}:all=1[p{i}]'
        fc.append(f);lab.append(f'[p{i}]')
    fc.append(''.join(lab)+f'amix=inputs={len(lab)}:normalize=0[o]')
    subprocess.run(['ffmpeg','-v','error','-y','-i',p,'-filter_complex',';'.join(fc),'-map','[o]','-ar','48000','-ac','1',dst],check=True)
    return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',dst],capture_output=True,text=True).stdout)
rep={}
for p in sorted(glob.glob(SRC+'*.wav')):
    n=os.path.basename(p); S=segs(p); parts=[]
    if CD in n:   # countdown: 3 / 2 / 1 on a 1.0 s grid, final phrase at 3.0, all voices in unison
        assert len(S)==4,(n,S)
        for k,(a,b) in enumerate(S):
            cap=1.0 if k<3 else 1.9; tp=max(1.0,(b-a)/cap); parts.append((a,b,tp,k*1.1))
    elif GR in n: # "Star Explorers, | blast off!" split at the largest gap, phrase 2 at 1.6 s
        gaps=[(S[i+1][0]-S[i][1],i) for i in range(len(S)-1)]; g=max(gaps)[1]
        A=(S[0][0],S[g][1]); B=(S[g+1][0],S[-1][1])
        parts=[(A[0],A[1],max(1.0,(A[1]-A[0])/1.5),0.0),(B[0],B[1],max(1.0,(B[1]-B[0])/1.15),1.6)]
    else:                # trim edges, cap internal pauses at 0.3 s
        t=0.0
        for i,(a,b) in enumerate(S):
            if i: t+=min(0.3,max(0.0,a-S[i-1][1]))
            parts.append((a,b,1.0,t)); t+=b-a
        # merge back-to-back parts so natural breaths stay intact
    tps=[round(x[2],2) for x in parts]
    rep[n]=(round(render(p,parts,DST+n),2),tps)
for k,v in rep.items(): print(k,v)
json.dump(rep,open(REP,'w'))
