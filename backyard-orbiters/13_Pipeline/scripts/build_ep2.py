import json,subprocess,os,sys
from concurrent.futures import ThreadPoolExecutor
# Run in a work folder that holds gfx/wipe and gfx/logo (made by gfx.py); all output is written there.
S=os.getcwd()+'/'; P=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))+'/'
E1=P+'06_Video_Production/Ep01_The_Great_Backyard_Orbit/'; E2=P+'06_Video_Production/Ep02_The_Cardboard_Starship/'; A1=E1+'audio/'; A2=E2+'audio/'
E=json.loads(open(P+'13_Pipeline/data/ep2_build_edl.json').read().replace('/home/user/adiang/episode2_clips/',E2+'clips/').replace('/home/user/adiang/episode2_audio/',A2))   # the edit list still holds the old folders
OUT=sys.argv[1] if len(sys.argv)>1 else S+'ep2_pre.mp4'
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
st={s['n']:s['start'] for s in E}; du={s['n']:s['dur'] for s in E}
FONT='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
os.makedirs(S+'slow2',exist_ok=True)
MI='minterpolate=fps=48:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
def pre(s):
    n=s['n']; d=s['dur']; raw=s['avail']; o=S+f'slow2/{n:02d}.mkv'; key=f"{s['src']}:{s['trim']}:{d}"
    if os.path.exists(o+'.ok') and open(o+'.ok').read()==key: return
    subprocess.run(['ffmpeg','-v','error','-y','-threads','1','-i',s['src'],'-vf',
      f"trim={s['trim']}:{s['trim']+raw},setpts=PTS-STARTPTS,{MI},setpts=PTS*{d/raw:.4f},fps=24",
      '-an','-c:v','libx264','-preset','veryfast','-crf','10',o],check=True)
    open(o+'.ok','w').write(key)
SL=[s for s in E if s['n']!=49 and s['dur']>s['avail']+0.01]
with ThreadPoolExecutor(4) as ex: list(ex.map(pre,SL))
SLN={s['n'] for s in SL}; print('slowed',sorted(SLN),flush=True)
args=['ffmpeg','-v','error','-y']; fc=[]
for i,s in enumerate(E):
    n=s['n']; d=s['dur']; raw=s['avail']
    sc='scale=1920:1242,crop=1920:1080:0:70' if s['lip'] else 'scale=1920:1098,crop=1920:1080'
    if n==5:   # Maria's mouth is closed while she speaks, so frame the blueprint and keep her mouth out of shot
        k='min(on/51,1)'; sc=f"scale=3840:2196,crop=3840:2160,zoompan=z='1/(0.58+0.22*{k})':x='(iw-iw/zoom)/2':y='ih*(0.30-0.18*{k})':d=1:s=1920x1080:fps=24"
    if n in SLN:
        args+=['-i',S+f'slow2/{n:02d}.mkv']
        fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=24,tpad=stop_mode=clone:stop_duration=0.2,trim=0:{d},setpts=PTS-STARTPTS,{sc},setsar=1[v{n}]"); continue
    args+=['-i',s['src']]
    f=f"[{i}:v]trim={s['trim']}:{s['trim']+min(raw,d)+0.1},setpts=PTS-STARTPTS,fps=24"
    if d>raw+0.01: f+=f",tpad=stop_mode=clone:stop_duration={d-raw+0.2:.3f}"   # end card holds under the logo
    fc.append(f+f",trim=0:{d},setpts=PTS-STARTPTS,{sc},setsar=1[v{n}]")
G=S+'gfx/'; OV={}
for k,name in enumerate(('wipe','logo')):
    OV[name]=len(E)+k; args+=['-framerate','24','-i',G+name+'/%03d.png']
fc.append(''.join(f"[v{s['n']}]" for s in E)+f'concat=n={len(E)}:v=1:a=0[cat]')
def alpha(t0,t1,f=0.35): return f"'if(lt(t,{t0:.3f}),0,if(lt(t,{t0+f:.3f}),(t-{t0:.3f})/{f},if(lt(t,{t1-f:.3f}),1,if(lt(t,{t1:.3f}),({t1:.3f}-t)/{f},0))))'"
def txt(s,size,y,t0,t1,x='(w-tw)/2',fg='0x1d2b6b',bd='0xffd54a',b=9,f=0.35):
    return (f"drawtext=fontfile={FONT}:text='{s}':fontsize={size}:fontcolor={fg}:borderw={b}:bordercolor={bd}:"
            f"shadowx=0:shadowy=6:shadowcolor=black@0.35:x={x}:y={y}:alpha={alpha(t0,t1,f)}")
s6=st[6]+0.1; e6=st[6]+du[6]-0.05     # Maria: "A rectangle body, a triangle top, and a circle window."
dt=[txt('The Cardboard Starship',104,'h*0.12',2.0,6.0),
    txt('RECTANGLE',92,'h*0.08',s6+0.30,e6,x='w*0.20-tw/2',fg='0xffd54a',bd='0x1d2b6b',b=7),
    txt('TRIANGLE',92,'h*0.08',s6+1.70,e6,x='w*0.50-tw/2',fg='0xffd54a',bd='0x1d2b6b',b=7),
    txt('CIRCLE',92,'h*0.08',s6+3.30,e6,x='w*0.80-tw/2',fg='0xffd54a',bd='0x1d2b6b',b=7),
    txt('S.S.  Star  Explorer',62,'292',147.4,150.6,x='1551-tw/2',b=7)]
COUNT=[st[45]+0.1+o for o in (0.03,1.13,2.23,3.32)]   # "Three... two... one... we have"
dt+=[txt(k,380,'h*0.03',a,b,fg='0xffd54a',bd='0x1d2b6b',b=16,f=0.08) for k,a,b in zip('321',COUNT,COUNT[1:])]
WIPE=st[11]-0.4; LOGO=147.0
for name,t0 in (('wipe',WIPE),('logo',LOGO)): fc.append(f"[{OV[name]}:v]format=rgba,setpts=PTS-STARTPTS+{t0:.3f}/TB[o_{name}]")
fc.append('[cat]'+','.join(dt)+'[t0]')
fc.append('[t0][o_wipe]overlay=eof_action=pass:format=auto[t1]')
fc.append('[t1][o_logo]overlay=eof_action=repeat:format=auto,fade=t=out:st=149:d=1,format=yuv420p[vout]')
# ---------------- audio ----------------
ain=len(E)+2; aud=[]; vl=[]; sl=[]
def add(p,pre=None):
    global ain
    if pre: args.extend(pre)
    args.extend(['-i',p]); ain+=1; return ain-1
for s in E:
    for l in s['lines']:
        t=s['start']+l['off']; i=add(l['path'])
        aud.append(f"[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(t*1000)}:all=1[vo{i}]"); vl.append(f'[vo{i}]')
def sx(nm): return A2+'sfx/'+nm+'.wav' if os.path.exists(A2+'sfx/'+nm+'.wav') else A1+'sfx/'+nm+'.wav'
q=lambda n,o,nm,v:[nm,st[n]+o,v]
# line-relative helpers
def lend(n,c=None): return max(l['off']+l['d'] for l in [x for x in E if x['n']==n][0]['lines'] if c is None or l['c']==c)
CUES=[q(1,0.5,'cardboard_thump',0.35),['swirl_whoosh',1.7,0.35],['sparkle_twinkle',2.0,0.35],
 q(2,0.4,'paper_rustle',0.4),q(2,2.4,'helmet_thunk',0.45),
 q(5,0.25,'harp_gliss',0.3),
 q(6,0.4,'soft_chime',0.45),q(6,1.8,'soft_chime',0.45),q(6,3.4,'soft_chime',0.45),
 q(7,0.3,'sparkle_twinkle',0.45),
 q(8,0.35,'woodblock',0.4),q(8,1.35,'woodblock',0.35),
 q(9,0.12,'highfive_slap',0.45),
 q(10,du[10]-0.55,'brass_sting',0.45),['sparkle_twinkle',WIPE,0.45],
 q(11,0.6,'cardboard_thump',0.6),
 q(12,0.45,'tape_rrrip',0.5),q(12,1.75,'tape_rrrip',0.5),
 q(13,0.25,'slide_whistle',0.45),
 q(15,0.7,'tape_rrrip',0.5),q(15,1.9,'cardboard_thump',0.3),q(15,2.6,'cardboard_thump',0.3),
 q(16,0.95,'discovery_ding',0.5),
 q(17,0.8,'tail_thump',0.3),q(17,1.6,'tail_thump',0.3),q(17,2.4,'tail_thump',0.3),q(17,3.2,'sparkle_twinkle',0.4),
 q(18,0.3,'swirl_whoosh',0.4),q(18,1.6,'tape_rrrip',0.45),q(18,2.7,'brass_sting',0.35),
 q(20,1.0,'bell_ding',0.45),
 q(21,0.3,'footsteps',0.4),q(21,1.6,'paper_rustle',0.25),
 q(22,1.0,'cushion_puff',0.6),
 q(23,0.2,'celesta_shimmer',0.4),q(23,0.25,'swirl_whoosh',0.3),
 q(24,lend(24)+0.02,'cartoon_beeps',0.45),
 q(25,1.0,'tags_jingle',0.5),
 q(26,0.6,'launch_whoosh',0.45),q(26,1.5,'ball_boing',0.5),
 q(27,0.2,'paw_patter',0.5),q(28,1.2,'foam_boop',0.6),q(29,1.0,'ball_squish',0.5),
 q(31,0.3,'paw_patter',0.45),q(32,0.65,'woodblock',0.35),
 q(34,1.0,'foam_boop',0.55),q(34,1.8,'tail_thump',0.5),q(34,2.6,'tail_thump',0.5),
 q(35,0.2,'tick_tock',0.35),
 q(39,0.0,'victory_jingle',0.45),q(39,0.8,'claps',0.5),
 q(40,2.5,'ball_plop',0.55),
 q(42,0.15,'cardboard_thump',0.35),q(42,lend(42)+0.02,'cartoon_beeps',0.3),
 q(43,0.3,'sparkle_twinkle',0.45),
 q(44,0.25,'drum_roll',0.4),
 q(45,0.1+3.9,'brass_hit',0.55),
 q(46,0.1,'rocket_rumble',0.55),q(46,1.5,'launch_whoosh',0.45),q(46,2.1,'celesta_shimmer',0.35),
 q(47,lend(47)+0.05,'rocket_whoosh',0.45),
 q(48,1.6,'highfive_slap',0.6),q(48,0.1+3.23,'brass_hit',0.45),
 ['celesta_shimmer',147.0,0.4]]
for nm,t,v in CUES:
    i=add(sx(nm)); aud.append(f'[{i}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={int(t*1000)}:all=1[sx{i}]'); sl.append(f'[sx{i}]')
# countdown beeps on "Three... two... one..." (word onsets from the read)
for k,o in enumerate((0.0,1.13,2.24)):
    i=add('sine=frequency=880:duration=0.16:sample_rate=48000',['-f','lavfi']); t=st[45]+0.1+o
    aud.append(f'[{i}:a]afade=t=in:d=0.01,afade=t=out:st=0.11:d=0.05,aformat=sample_rates=48000:channel_layouts=stereo,volume=0.16,adelay={int(t*1000)}:all=1[sx{i}]'); sl.append(f'[sx{i}]')
# one synchronized bark: onsets aligned, lands at 1:52.00
BK=112.0
for nm,a0,a1,on in (('ocean_bark',0.35,1.0,0.05),('tiko_bark',0.0,0.6,0.10)):
    i=add(A1+nm+'.mp3'); aud.append(f'[{i}:a]atrim={a0}:{a1},asetpts=PTS-STARTPTS,afade=t=out:st={a1-a0-0.08:.2f}:d=0.08,aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0,adelay={int((BK-on)*1000)}:all=1[sx{i}]'); sl.append(f'[sx{i}]')
mt=add(A1+'music_theme.mp3'); mm=add(A2+'music/cue_montage.mp3'); mc=add(A2+'music/cue_chase.mp3'); bi=add(A1+'sfx/ambience_backyard.wav')
def env(kf):
    kf=sorted(kf); e=f'{kf[-1][1]}'
    for (t0,v0),(t1,v1) in reversed(list(zip(kf,kf[1:]))):
        e=f'if(lt(t,{t1:.2f}),{v0}+({v1}-{v0})*(t-{t0:.2f})/{max(t1-t0,0.01):.2f},{e})'
    return f"'if(lt(t,{kf[0][0]:.2f}),{kf[0][1]},{e})'"
M0=st[11]-0.3; M1=st[19]+0.4; C0=st[25]; C1=st[35]+0.5
theme=[(0,1),(M0-0.2,1),(M0+0.8,0),(M1-0.8,0),(M1+0.4,0.35),(st[21]-0.3,0.35),(st[21]+0.7,1),(C0-0.2,1),(C0+0.8,0),
       (C1-0.6,0),(C1+0.4,0.4),(st[37]-0.15,0.4),(st[37]+0.05,0),(st[38]+0.05,0),(st[38]+0.5,1),(147,1),(147.5,1.15)]
mont=[(M0,0),(M0+0.5,1),(st[13]+0.35,1),(st[13]+0.75,0.08),(st[14]+0.2,0.08),(st[14]+1.6,0.85),(st[16]+0.8,0.85),(st[16]+1.3,1),(M1-0.8,1),(M1+0.2,0)]
chase=[(C0,0),(C0+0.6,1),(st[34]+1.0,1),(C1+0.4,0)]
aud.append(f'[{bi}:a]aformat=sample_rates=48000:channel_layouts=stereo,aloop=loop=-1:size=2000000,atrim=0:150,volume=0.12[amb]')
aud.append(''.join(vl)+f'amix=inputs={len(vl)}:normalize=0:duration=longest,apad=whole_dur=150[voices]')
aud.append('[voices]asplit[vmix][vkey]')
aud.append(''.join(sl)+f'amix=inputs={len(sl)}:normalize=0:duration=longest,apad=whole_dur=150[sfx]')
aud.append(f"[{mt}:a]aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur=150,volume={env(theme)}:eval=frame[m1]")
aud.append(f"[{mm}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.2,adelay={int(M0*1000)}:all=1,apad=whole_dur=150,volume={env(mont)}:eval=frame[m2]")
aud.append(f"[{mc}:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(C0*1000)}:all=1,apad=whole_dur=150,volume={env(chase)}:eval=frame[m3]")
aud.append('[m1][m2][m3]amix=inputs=3:normalize=0:duration=longest,atrim=0:150,volume=0.5[mus0]')
aud.append('[mus0][vkey]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450:makeup=1[mus]')
aud.append('[vmix][sfx][mus][amb]amix=inputs=4:normalize=0:duration=longest,atrim=0:150,afade=t=out:st=148.5:d=1.5,volume=2.2dB,alimiter=limit=0.85:level=false[aout]')
open(S+'fc_ep2.txt','w').write(';\n'.join(fc+aud))
args+=['-filter_complex_script',S+'fc_ep2.txt','-map','[vout]','-map','[aout]','-c:v','libx264','-preset','medium','-crf','18','-r','24','-pix_fmt','yuv420p',
       '-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-t','150','-movflags','+faststart',OUT]
r=subprocess.run(args); print('rc',r.returncode)
json.dump({'bark':BK,'logo':LOGO,'wipe':WIPE,'starts':st},open(S+'ep2_marks.json','w'))
