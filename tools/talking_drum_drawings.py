"""Chronicles 007 map and diagrams, drawn here (Natural Earth outlines, public domain). usage: python3 tools/talking_drum_drawings.py <countries.geojson> <out dir>
Each comes twice: wide, and "_v" (tall, for Shorts; the bottom is left empty for captions)."""
import json,sys,numpy as np,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,FancyArrowPatch,Ellipse
from matplotlib import patheffects as pe
C=json.load(open(sys.argv[1]))['features']; OUT=sys.argv[2]
BG,SEA,LAND,GOLD,INK,LINE,BLUE,SKIN='#2E1C10','#24160c','#5a4229','#E0A43A','#FFF4E0','#a8845a','#7fb0c0','#e9d3ab'
halo=[pe.withStroke(linewidth=5,foreground=BG)]
def txt(a,x,y,s,size=30,ha='center',c=INK): a.text(x,y,s,fontsize=size,ha=ha,va='center',family='DejaVu Serif',color=c,weight='bold',path_effects=halo,zorder=9)
def page(t,v,x,y):
    f=plt.figure(figsize=(10.8,13.5) if v else (19.2,10.8),dpi=100,facecolor=BG); a=f.add_axes([.03,.3,.94,.54] if v else [.04,.03,.92,.82]); a.set_facecolor(SEA); a.set_xticks([]); a.set_yticks([])
    [s.set_visible(False) for s in a.spines.values()]; a.set_xlim(*x); a.set_ylim(*y); f.text(.5,.93,t,ha='center',va='center',fontsize=44,family='DejaVu Serif',color=INK,weight='bold'); return f,a
def save(f,n,v): n+='_v'*v; f.savefig(f'{OUT}/{n}.png',facecolor=BG); plt.close(f); print(n)
def curve(a,x,y,c,lw=9,**k): a.plot(x,y,c=c,lw=lw,solid_capstyle='round',zorder=6,**k)
def drum(a,x,y,w,h,waist):   # hourglass drum on its side: two skins, cords between them, waist = how far the cords are pressed in
    t=np.linspace(-1,1,60); e=.5*h*(waist+(1-waist)*np.abs(t)**1.6)
    a.fill_between(x+t*w/2,y-e*.62,y+e*.62,color='#7a4a22',zorder=3)
    for k in np.linspace(-1,1,9): a.plot(x+t*w/2,y+k*e,c=SKIN,lw=3,zorder=5)
    for s in (-1,1): a.add_patch(Ellipse((x+s*w/2,y),w*.16,h*1.04,fc=SKIN,ec=GOLD,lw=4,zorder=7))
for v in (False,True):
    f,a=page('West Africa',v,(-19,17) if v else (-26,24),(-4,28) if v else (0,24.5)); a.set_aspect('equal')
    for c in C:
        g=c['geometry']; n=c['properties']['ADMIN']
        for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]): a.add_patch(Polygon(p[0],fc={'Nigeria':'#a5762a','Ghana':'#a5762a'}.get(n,LAND),ec=LINE,lw=1.2,zorder=1))
    for n,x,y in (('Nigeria',8.2,10.3),('Ghana',-1.2,8.3)): txt(a,x,y,n,28 if v else 34)
    for n,la,lo,X,Y in (('Yoruba\n(Nigeria and Benin)',7.9,4.0,5.5,2.2),('Akan',6.5,-1.9,-9 if v else -6,2.2)):
        a.plot(lo,la,'o',ms=20,mfc=GOLD,mec=INK,mew=2,zorder=8); a.plot([lo,X],[la,Y+(1.7 if 'Y' in n else .9)],c=GOLD,lw=3,zorder=7); txt(a,X,Y,n,28 if v else 34,c=GOLD)
    save(f,'map_west',v)
    # Yoruba spellings: low = grave, high = acute, mid = no mark
    W=(('ìgbà','time',0,0),('igba','two hundred',1,1),('igbá','calabash',1,2),('ìgbá','garden egg',0,2)); cols=2 if v else 4
    f,a=page('Same letters,\ndifferent tones' if v else 'Same letters, different tones',v,(0,cols*4),(0,16 if v else 8))
    for i,(w,m,p,q) in enumerate(W):
        X,Y=i%cols*4+2.15,(8 if v and i<2 else 0)+1.9
        for k,l in enumerate(('low','mid','high')): a.plot([X-1.2,X+1.5],[Y+1.2+k*1.3]*2,c=LINE,lw=2,ls=':'); txt(a,X-1.62,Y+1.2+k*1.3,l,20,c=LINE)
        for s,o in ((p,-.75),(q,.75)): curve(a,[X+o-.38,X+o+.38],[Y+1.2+s*1.3]*2,GOLD,18)
        txt(a,X,Y+.05,w,44); txt(a,X,Y-1,m,28,c=GOLD)
    save(f,'dia_tones',v)
    x=np.linspace(0,10,400); s=4+1.5*np.sin(x*1.3)+.8*np.sin(x*2.9+1)+.2*np.sin(x*6)
    f,a=page('The drum follows the voice',v,(-.3,10.3),(-.6,8.4)); curve(a,x,s+.9,BLUE); curve(a,x,s-.3+.12*np.sin(x*8),GOLD); txt(a,1.4,7.5,'speech',38,c=BLUE); txt(a,1.4,.9,'drum',38,c=GOLD); txt(a,10.1,.1,'Drawing to show the idea, not measured data',18 if v else 22,'right',LINE); save(f,'dia_pitch',v)
    f,a=page('Squeeze the cords,\nraise the pitch' if v else 'Squeeze the cords, raise the pitch',v,(0,10) if v else (0,20),(0,17) if v else (0,8.5))
    for (X,Y),w,l,n in zip(((5,12.4),(5,4.6)) if v else ((5,4.8),(15,4.8)),(.62,.2),('relaxed','squeezed'),('low note','high note')):
        drum(a,X,Y,6,4,w); txt(a,X,Y-3.1,f'{l}: {n}',34 if v else 38,c=GOLD)
        if l=='squeezed': [a.add_patch(FancyArrowPatch((X,Y+d*2.4),(X,Y+d*.75),arrowstyle='-|>',mutation_scale=46,lw=7,color=INK,zorder=8)) for d in (-1,1)]
    save(f,'dia_squeeze',v)
    f,a=page('Village to village',v,(0,10) if v else (0,20),(0,11.5) if v else (0,8.5)); P=[(1.6,1.9),(4.3,4.6),(2.6,7.4),(6.4,8.7),(8.5,5.6)] if v else [(2,2.4),(6,5.8),(10,2.9),(14,6.2),(18,3.2)]
    for p,q in zip(P,P[1:]): a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=40,lw=6,color=GOLD,connectionstyle='arc3,rad=-.18',shrinkA=52,shrinkB=52,zorder=4))
    for X,Y in P:
        for r in (1,1.45,1.9): a.plot(X,Y,'o',ms=46*r,mfc='none',mec=GOLD,mew=2,alpha=.8/r**2,zorder=3)
        for dx in (-.33,.33): a.add_patch(Polygon([(X+dx-.34,Y),(X+dx,Y+.42),(X+dx+.34,Y)],fc=SKIN,zorder=6)); a.fill_between([X+dx-.24,X+dx+.24],Y-.4,Y,color='#9a6a38',zorder=5)
    txt(a,P[0][0]+(.3 if v else 0),P[0][1]-1.45,'first drum',28,c=INK); save(f,'dia_relay',v)
