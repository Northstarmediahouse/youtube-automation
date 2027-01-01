"""Quiet Wealth maps and diagrams for 007 and 008, drawn here (Natural Earth outlines, public domain). usage: python3 tools/quiet_wealth_drawings.py <countries.geojson> <out dir>"""
import json,sys,matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,FancyBboxPatch,FancyArrowPatch
from matplotlib import patheffects as pe
C=json.load(open(sys.argv[1]))['features']; OUT=sys.argv[2]
BG,SEA,LAND,GOLD,RED,INK,LINE='#0D0D0C','#18191c','#3a3832','#c9a24a','#8b4a3a','#f3e9d6','#a8966e'
halo=[pe.withStroke(linewidth=5,foreground=BG)]
def page(title,box):
    f=plt.figure(figsize=(19.2,10.8),dpi=100,facecolor=BG); a=f.add_axes(box); a.set_facecolor(SEA); a.set_xticks([]); a.set_yticks([]); [s.set_visible(False) for s in a.spines.values()]
    f.text(.5,.9,title,ha='center',va='center',fontsize=40,family='DejaVu Serif',color=INK,weight='bold'); return f,a
def txt(a,x,y,s,size=26,ha='center',c=INK,**k): a.text(x,y,s,fontsize=size,ha=ha,va='center',family='DejaVu Serif',color=c,weight='bold',path_effects=halo,zorder=9,**k)
def world(a,ext,hl):
    a.set_xlim(ext[0],ext[1]); a.set_ylim(ext[2],ext[3]); a.set_aspect('equal')
    for c in C:
        g=c['geometry']; P=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        for p in P: a.add_patch(Polygon(p[0],fc=hl.get(c['properties']['ADMIN'],LAND),ec=LINE,lw=1.2 if c['properties']['ADMIN'] in hl else .7,zorder=3 if c['properties']['ADMIN'] in hl else 1))
def save(f,n): f.savefig(f'{OUT}/{n}.png',facecolor=BG); plt.close(f); print(n)
B=[.12,.07,.76,.75]
f,a=page('Nigeria',B); world(a,(-4,20,3.2,14.7),{'Nigeria':'#6f5d30'})
for n,la,lo,dx,dy,ha in (('Kano',12.0,8.52,.35,.35,'left'),('Lagos',6.52,3.38,-.35,.35,'right'),('Lekki refinery',6.45,3.98,.1,-.95,'center'),('Obajana cement plant',7.92,6.43,.35,.35,'left')):
    a.plot(lo,la,'o',ms=15,mfc=GOLD,mec=INK,mew=2,zorder=8); txt(a,lo+dx,la+dy,n,24,ha)
save(f,'map_nigeria')
f,a=page('Dangote Cement across Africa',B); H=['Nigeria','Senegal','Ethiopia','Zambia','Cameroon','South Africa','United Republic of Tanzania']
assert all(any(c['properties']['ADMIN']==h for c in C) for h in H)
world(a,(-52,86,-36,22),{h:GOLD if h=='Nigeria' else '#8a7136' for h in H})
for n,x,y,ha in (('Senegal',-19,14,'right'),('Nigeria',8,2.0,'right'),('Cameroon',8,-2.5,'right'),('Ethiopia',50,8.5,'left'),('Tanzania',41.5,-6,'left'),('Zambia',11,-14,'right'),('South Africa',34,-31,'left')): txt(a,x,y,n,22,ha)
save(f,'map_africa')
def box(a,x,y,w,h,s,fc=LAND,size=26):
    a.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=0,rounding_size=.15',fc=fc,ec=GOLD,lw=2.5,zorder=5)); txt(a,x,y,s,size)
def arrow(a,p,q,s='',r=0,off=(0,0),c=GOLD):
    a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=34,lw=4,color=c,connectionstyle=f'arc3,rad={r}',zorder=4))
    if s: txt(a,(p[0]+q[0])/2+off[0],(p[1]+q[1])/2+off[1],s,22)
def board(t): f,a=page(t,B); a.set_xlim(0,16); a.set_ylim(0,8.9); return f,a
f,a=board("Debt moved off Enron's books"); box(a,3.4,4.45,4,3,'ENRON',RED,38)
for i,n in enumerate(('Chewco','JEDI','LJM1 and LJM2','The Raptors')):
    y=7.6-i*2.1; box(a,12.4,y,4.6,1.35,n); arrow(a,(5.5,4.45+(1-i*.65)),(10,y))
txt(a,7.9,.55,'debt and losses',24,c=GOLD); save(f,'dia_spe')
f,a=board('Insured with its own shares'); box(a,3.4,4.45,4.2,2.4,'ENRON',RED,36); box(a,12.6,4.45,4.2,2.4,'The Raptors',LAND,30)
arrow(a,(4.2,5.8),(11.8,5.8),"Enron's own shares",-.3,(0,1.9)); arrow(a,(11.8,3.1),(4.2,3.1),'"protection" against losses',-.3,(0,-1.9)); save(f,'dia_raptors')
f,a=board('Mark-to-market, a simple example')
for i in range(20): a.add_patch(plt.Rectangle((1.2+i*.7,1.5),.5,.45,fc=LAND,ec=LINE,zorder=4))
a.add_patch(plt.Rectangle((1.2,1.95),.5,5.4,fc=GOLD,ec=INK,zorder=5)); txt(a,2.2,6.6,'20 years of profit, booked now',26,'left',GOLD)
txt(a,1.45,.85,'Year 1',22); txt(a,14.7,.85,'Year 20',22); txt(a,8.9,3.1,'The cash arrives slowly, or not at all',26); save(f,'dia_mtm')
