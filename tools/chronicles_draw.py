"""Shared look for the Chronicles maps and diagrams. The script that imports this is run with <countries.geojson> <out dir>."""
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
def land(a,hot={}):
    for c in C:
        g=c['geometry']
        for p in (g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]): a.add_patch(Polygon(p[0],fc=hot.get(c['properties']['ADMIN'],LAND),ec=LINE,lw=1.2,zorder=1))
