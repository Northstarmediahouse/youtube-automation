"""Chronicles 008 maps and siege diagram (Natural Earth outlines, public domain). usage: python3 tools/yaa_asantewaa_drawings.py <countries.geojson> <out dir>
Each comes twice: wide, and "_v" (tall, for Shorts; the bottom is left empty for captions)."""
from chronicles_draw import *
def dot(a,lo,la,n,X,Y,size=32,c=INK):
    a.plot(lo,la,'o',ms=20,mfc=GOLD,mec=INK,mew=2,zorder=8); a.plot([lo,X],[la,Y],c=GOLD,lw=3,zorder=7); txt(a,X,Y,n,size,c=c)
for v in (False,True):
    f,a=page('Asante, in today\'s Ghana',v,(-5.2,3.2) if v else (-9.2,7.2),(3.6,11.9) if v else (3.9,11.9)); a.set_aspect('equal'); land(a,{'Ghana':'#a5762a'})
    txt(a,-1.2,9.4,'Ghana',38); dot(a,-1.62,6.69,'Kumasi',-3.6,7.5,36,GOLD); dot(a,-1.47,6.72,'Ejisu',1.0,7.6,36,GOLD); dot(a,-1.25,5.11,'Cape Coast',-1.25,4.3,30)
    txt(a,1.9 if v else 3.6,4.9,'Atlantic\nOcean' if v else 'Atlantic Ocean',24,c=BLUE); save(f,'map_asante',v)
    f,a=page('Sent into exile',v,(-24,66),(-42,48) if v else (-14,24)); a.set_aspect('equal'); land(a,{n:'#a5762a' for n in ('Ghana','Sierra Leone')})
    K,F,M=(-1.62,6.69),(-13.23,8.48),(55.45,-4.68)
    for p,q,r in ((K,F,.5),(F,M,.32)): a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=40,lw=6,color=GOLD,connectionstyle=f'arc3,rad={r}',shrinkA=14,shrinkB=18,zorder=6))
    a.plot(*M,'o',ms=20,mfc=GOLD,mec=INK,mew=2,zorder=8)
    txt(a,3.5,13.5,'Kumasi',32); txt(a,-15,2.6,'Sierra\nLeone',28); txt(a,54,1.2,'Seychelles',32); txt(a,55,-10.5,'Indian Ocean',24,c=BLUE); txt(a,*((4,-38) if v else (-2,-12)),'Order of places, not the route' if v else 'Arrows show the order of places, not the route',20,c=LINE); save(f,'map_exile',v)
    f,a=page('The siege of Kumasi',v,(0,10) if v else (0,20),(0,11.5) if v else (0,10)); X,Y=(5,5.9) if v else (10,5)
    for dx,dy in ((-1,0),(1,0),(0,1),(0,-1)):
        R=(4.1 if dx else 4.7) if v else (8.6 if dx else 4.4); a.plot([X+dx*1.2,X+dx*R],[Y+dy*1.2,Y+dy*R],c='#8a6a44',lw=30,solid_capstyle='butt',zorder=2)
        q=(3 if dx else 3.2) if v else (5 if dx else 2.9)
        for k in range(4): o=(k-1.5)*.24; a.plot([X+dx*q+(o if dx else -.95),X+dx*q+(o if dx else .95)],[Y+dy*q+(o if dy else -.95),Y+dy*q+(o if dy else .95)],c=GOLD,lw=11,solid_capstyle='round',zorder=5)
    a.add_patch(Polygon([(X-1.2,Y-1.2),(X+1.2,Y-1.2),(X+1.2,Y+1.2),(X-1.2,Y+1.2)],fc='#b9a58a',ec=INK,lw=5,zorder=6))
    for sx in (-1,1):
        for sy in (-1,1): a.plot(X+sx*1.2,Y+sy*1.2,'o',ms=42,mfc='#8f7c62',mec=INK,mew=4,zorder=7)
    txt(a,X,Y,'British\nfort',28); txt(a,*((7.9,9.6) if v else (15.6,8.3)),'log\nstockades' if v else 'Asante log stockades',28,c=GOLD); txt(a,*((1.7,.5) if v else (3.6,.6)),'Not to scale',18,c=LINE); save(f,'dia_siege',v)
