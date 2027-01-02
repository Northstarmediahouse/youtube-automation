"""Chronicles 011 maps and lost-wax steps (Natural Earth outlines, public domain; the steps are ours, simplified).
usage: cd tools && python3 benin_drawings.py <countries.geojson> <out dir>   each comes wide and "_v" (tall, for Shorts)"""
from chronicles_draw import *
from matplotlib.patches import Rectangle
CLAY,WAX,MOULD,BRASS,FIRE='#8a5a3c','#f2e2a8','#b9805a','#E0A43A','#e8734a'
B=(5.62,6.34)
def head(a,x,y,k,c,z): a.add_patch(Ellipse((x,y+.5*k),2.3*k,2.9*k,fc=c,ec='none',zorder=z)); a.add_patch(Rectangle((x-.95*k,y-1.9*k),1.9*k,1.7*k,fc=c,ec='none',zorder=z))
def step(a,x,y,n,t):
    if n>1: head(a,x,y,1.5,MOULD,3); a.add_patch(Rectangle((x-.25,y+2.5),.5,1.0,fc=MOULD,ec='none',zorder=3)); a.add_patch(Rectangle((x-.12,y+1.7),.24,1.9,fc={2:WAX,3:BG,4:BRASS}[n],ec='none',zorder=4))
    c={1:WAX,2:WAX,3:BG,4:BRASS,5:BRASS}[n]
    if n<5: head(a,x,y,1.15,c,5); head(a,x,y,.85,CLAY,6)
    if n==3: a.add_patch(FancyArrowPatch((x+.9,y-3.0),(x+1.9,y-3.9),arrowstyle='-|>',mutation_scale=32,lw=6,color=WAX,zorder=8)); [a.add_patch(Polygon([(x+d-.3,y-4.1),(x+d+.3,y-4.1),(x+d,y-3.2)],fc=FIRE,zorder=7)) for d in (-1,-.4,.2)]
    txt(a,x,y-5.3,t,25)
T=('1. Wax over\na clay core','2. Cover it\nwith clay','3. Heat it:\nwax runs out','4. Pour in\nthe metal')
for v in (False,True):
    if v:
        f=plt.figure(figsize=(10.8,19.2),dpi=100,facecolor=BG); a=f.add_axes([.05,.42,.9,.51]); a.axis('off'); a.set_xlim(-4,11.2); a.set_ylim(-17.9,4.6); a.set_aspect('equal'); f.text(.5,.95,'Lost-wax casting',ha='center',fontsize=46,family='DejaVu Serif',color=INK,weight='bold'); [step(a,7.2*(i%2),-11.2*(i//2),i+1,t) for i,t in enumerate(T)]
    else: f,a=page('Lost-wax casting',v,(-4,25),(-6.3,4.8)); a.set_facecolor(BG); a.set_aspect('equal'); [step(a,7*i,0,i+1,t) for i,t in enumerate(T)]
    save(f,'dia_wax',v)
    X,Y=((-1.5,15.5),(2.5,20.5)) if v else ((-9,23),(1.8,15.9))
    f,a=page('Two different places',v,X,Y); a.set_aspect('equal'); land(a,{'Nigeria':'#a5762a','Benin':'#7d3b22'}); a.plot(*B,'o',ms=24,mfc=GOLD,mec=INK,mew=2,zorder=8); txt(a,B[0]-(0 if v else .6),B[1]-(2.9 if v else 2.6),'Benin City',34); a.plot([B[0]]*2,[B[1]-.5,B[1]-(2.3 if v else 2.0)],c=INK,lw=3,zorder=7); txt(a,8.3,10.3,'Nigeria',36)
    txt(a,1.9 if v else -2.6,13.1 if v else 12.6,'Republic of\nBenin',25); a.add_patch(FancyArrowPatch((1.9 if v else -1.0,12.2 if v else 12.0),(2.3,10.0),arrowstyle='-|>',mutation_scale=30,lw=5,color=INK,zorder=8)); save(f,'map_benin',v)
