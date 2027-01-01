"""Quiet Wealth look for maps and diagrams: colours, page, board, box, arrow, world, save. A drawing script does `from quiet_draw import *` and is run from tools/ with <countries.geojson> <out dir>"""
import json,sys,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,FancyBboxPatch,FancyArrowPatch
from matplotlib import patheffects as pe
C=json.load(open(sys.argv[1]))['features']; OUT=sys.argv[2]
BG,SEA,LAND,GOLD,RED,INK,LINE='#0D0D0C','#18191c','#3a3832','#c9a24a','#8b4a3a','#f3e9d6','#a8966e'
halo=[pe.withStroke(linewidth=5,foreground=BG)]
def txt(a,x,y,s,size=26,ha='center',c=INK,**k): a.text(x,y,s,fontsize=size,ha=ha,va='center',family='DejaVu Serif',color=c,weight='bold',path_effects=halo,zorder=9,**k)
def world(a,ext,hl):
    a.set_xlim(ext[0],ext[1]); a.set_ylim(ext[2],ext[3]); a.set_aspect('equal')
    for c in C:
        g=c['geometry']; P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for p in P: a.add_patch(Polygon(p[0],fc=hl.get(c['properties']['ADMIN'],LAND),ec=LINE,lw=1.2 if c['properties']['ADMIN'] in hl else .7,zorder=3 if c['properties']['ADMIN'] in hl else 1))
def save(f,n): f.savefig(f'{OUT}/{n}.png',facecolor=BG); plt.close(f); print(n)
# Each drawing comes twice: wide for the long video, and "_v" (tall, bigger words) for the 9:16 Shorts, so a phone can read it. The tall ones leave the bottom empty for captions.
B,BV=[.04,.03,.92,.82],[.03,.32,.94,.52]
def page(title,v=False):
    f=plt.figure(figsize=(10.8,13.5) if v else (19.2,10.8),dpi=100,facecolor=BG); a=f.add_axes(BV if v else B); a.set_facecolor(SEA); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    f.text(.5,.93,title,ha='center',va='center',fontsize=44,family='DejaVu Serif',color=INK,weight='bold'); return f,a
def box(a,x,y,w,h,s,fc=LAND,size=26):
    a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0,rounding_size=.15',fc=fc,ec=GOLD,lw=2.5,zorder=5)); txt(a,x,y,s,size)
def arrow(a,p,q,r=0): a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=44,lw=5,color=GOLD,connectionstyle=f'arc3,rad={r}',zorder=4))
def board(t,v=False): f,a=page(t,v); a.set_xlim(0,10 if v else 16); a.set_ylim(0,8); return f,a
