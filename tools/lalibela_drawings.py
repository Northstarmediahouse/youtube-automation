"""Chronicles 010 maps and diagrams (Natural Earth outlines, public domain; diagrams are ours, not to scale).
usage: cd tools && python3 lalibela_drawings.py <countries.geojson> <out dir>   each comes wide and "_v" (tall, for Shorts)"""
from chronicles_draw import *
from matplotlib.patches import Rectangle,FancyBboxPatch
A,L,J=(38.72,14.13),(39.04,12.03),(35.22,31.78)
ROCK,ROCK2,AIR='#a5522f','#7d3b22','#cfe0e4'
def dot(a,p,n,dx,dy,size=32): a.plot(*p,'o',ms=22,mfc=GOLD,mec=INK,mew=2,zorder=8); txt(a,p[0]+dx,p[1]+dy,n,size)
def box(a,x,y,w,h,c,z=3): a.add_patch(Rectangle((x,y),w,h,fc=c,ec='none',zorder=z))
def step(a,x,y,n,t):
    """one 10-wide cross-section of the hillside with its bottom left at x,y"""
    box(a,x,y,10,6,ROCK); box(a,x,y+6,10,1.6,AIR)
    for s in (1.2,7.6): box(a,x+s,y+1,1.2,5,AIR,4)          # trenches
    if n>1:                                                # roof and walls shaped
        for s in (2.4,7.3): box(a,x+s,y+1.0,.3,4.6,AIR,4)
        box(a,x+2.4,y+5.6,5.2,.4,AIR,4); box(a,x+2.7,y+5.3,4.6,.3,ROCK2,5); box(a,x+2.7,y+1,4.6,.3,ROCK2,5)
        if n==2: [box(a,x+w,y+3.6,.5,.8,ROCK2,5) for w in (3.3,4.75,6.2)]
    if n>2:                                                # hollowed inside, pillars left
        for w in (3.1,4.55,6.0): box(a,x+w,y+1.3,.95,3.1,BG,5); a.add_patch(Ellipse((x+w+.475,y+4.4),.95,.8,fc=BG,ec='none',zorder=5))
    txt(a,x+5,y-.9,t,27)
for v in (False,True):
    X,Y=((32.5,48.5),(1.2,20.5)) if v else ((26,55),(2.6,16.4))
    f,a=page('Lalibela, Ethiopia',v,X,Y); a.set_aspect('equal'); land(a,{'Ethiopia':'#a5762a'}); dot(a,L,'Lalibela',4.3 if v else 2.6,0,38); dot(a,A,'Aksum',-1.9,.5,32); txt(a,40,8,'Ethiopia',34); txt(a,38.6,16.0,'Eritrea',24); txt(a,*((39.5,19) if v else (42.3,15.6)),'Red Sea',22,c=BLUE); save(f,'map_lali',v)
    X,Y=((27,52),(6,36)) if v else ((10,66),(7,35))
    f,a=page('From Jerusalem to Lalibela',v,X,Y); a.set_aspect('equal'); land(a,{'Ethiopia':'#a5762a'}); a.plot(*zip(J,L),c=GOLD,lw=6,ls=(0,(2,2)),zorder=6); dot(a,J,'Jerusalem',0,1.8,34); dot(a,L,'Lalibela',0,-1.9,34); txt(a,46 if not v else 44.5,23.5,'over 2,000 km\nin a straight line',26); save(f,'map_jer',v)
    T=('1. Cut trenches','2. Shape the outside','3. Hollow the inside')
    if v:
        f=plt.figure(figsize=(10.8,19.2),dpi=100,facecolor=BG); a=f.add_axes([.06,.16,.88,.72]); a.axis('off'); a.set_xlim(0,10); a.set_ylim(-1.8,28.2); f.text(.5,.92,'Carved from the top down',ha='center',fontsize=42,family='DejaVu Serif',color=INK,weight='bold'); [step(a,0,20.4-10*i,i+1,t) for i,t in enumerate(T)]
    else: f,a=page('Carved from the top down',v,(-.5,33.5),(-3.5,10.5)); a.set_facecolor(BG); a.set_aspect('equal'); [step(a,11.5*i,1,i+1,t) for i,t in enumerate(T)]
    save(f,'dia_steps',v)
    f,a=page('Eleven churches',v,(0,10) if v else (0,16),(0,9)); k=10/16 if v else 1; a.set_facecolor('#3a2616'); t=np.linspace(0,1,80)
    curve(a,(7.1+1.0*np.sin(4*t)+1.2*t)*k,9*t,BLUE,14); txt(a,9.7*k,.7,'The Jordan',24,c=BLUE)
    for x0,y0 in ((4.2,5.1),(10.2,2.6)): [box(a,(x0+1.25*(i%3)+(.6 if i>2 else 0))*k,y0+1.25*(i//3),.8*k,.8,GOLD,6) for i in range(5)]
    txt(a,(5.7 if not v else 5.0)*k,7.9,'Five churches',27); txt(a,12.1*k,5.6,'Five churches',27)
    gx,gy=2.3*k,2.5; box(a,gx-.25*k,gy-.75,.5*k,1.5,'#e8734a',6); box(a,gx-.75*k,gy-.25,1.5*k,.5,'#e8734a',6); txt(a,gx+(.3 if v else 0),gy-1.35,'Bete Giyorgis',24 if v else 27); txt(a,2 if v else 2.3,.35,'Sketch, not to scale',16,c=LINE); save(f,'dia_site',v)
