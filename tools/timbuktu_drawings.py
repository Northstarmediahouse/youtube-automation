"""Chronicles 009 maps (Natural Earth outlines, public domain; the river is drawn through its main towns).
usage: cd tools && python3 timbuktu_drawings.py <countries.geojson> <out dir>   each comes wide and "_v" (tall, for Shorts)"""
from chronicles_draw import *
T,B,M,G,K,D=(-3.0,16.77),(-8.0,12.64),(-4.2,14.49),(-.04,16.27),(1.41,18.44),(-4.3,22.9)
NIGER=[(-9.2,11.9),B,(-6.27,13.45),(-5.3,13.9),M,(-4.1,15.3),(-3.4,16.26),(-2.9,16.72),(-1.6,16.85),(-.35,16.95),G,(.6,15.2),(2.1,13.5),(3.4,11.9)]
def river(a): a.plot(*zip(*NIGER),c=BLUE,lw=7,solid_capstyle='round',solid_joinstyle='round',zorder=4)
def dot(a,p,n,dx,dy,size=32,c=INK): a.plot(*p,'o',ms=22,mfc=GOLD,mec=INK,mew=2,zorder=8); txt(a,p[0]+dx,p[1]+dy,n,size,c=c)
def arrow(a,p,q,r=0,c=GOLD): a.add_patch(FancyArrowPatch(p,q,arrowstyle='-|>',mutation_scale=42,lw=8,color=c,connectionstyle=f'arc3,rad={r}',shrinkA=14,shrinkB=18,zorder=6))
MALI={'Mali':'#a5762a'}
for v in (False,True):
    X,Y=((-12.6,4.9),(7.0,25.8)) if v else ((-17.5,11.9),(9.9,23.9))
    def m(title): f,a=page(title,v,X,Y); a.set_aspect('equal'); land(a,MALI); return f,a
    f,a=m('Timbuktu, Mali'); river(a); dot(a,T,'Timbuktu',0,1.3,40); dot(a,B,'Bamako',1.0,-1.0,30); txt(a,-1.2,20.9,'Sahara',32); txt(a,-1.2,14.9,'Niger River',24,c=BLUE); save(f,'map_timb',v)
    f,a=m('Salt and gold' if v else 'Where the desert meets the river'); river(a); arrow(a,D,T); arrow(a,(-6.5,11.0),(-3.2,16.5),-.15); dot(a,T,'Timbuktu',3.4,1.0,36); txt(a,-1.9,21.2,'Salt',38); txt(a,-3.6,11.2,'Gold, grain',34); txt(a,-4 if v else 6.5,8.0 if v else 10.6,'Arrows show direction only',18,c=LINE); save(f,'map_trade',v)
    f,a=m('Northern Mali, 2012'); river(a); dot(a,T,'Timbuktu',-1.4,1.2,36); dot(a,G,'Gao',1.5,-.1,34); dot(a,K,'Kidal',-.2,1.1,34); dot(a,B,'Bamako',1.0,-1.0,30); save(f,'map_north',v)
    f,a=m('From Timbuktu to Bamako'); river(a); arrow(a,(T[0]+.5,T[1]-.3),(B[0]+.7,B[1]-.1),-.28); dot(a,T,'Timbuktu',0,1.3,38); dot(a,B,'Bamako',-.3,-1.1,36); txt(a,-1.0,12.7,'by road\nand river',28); save(f,'map_bamako',v)
