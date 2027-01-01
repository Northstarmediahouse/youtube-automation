"""Quiet Wealth maps and diagrams for 007 and 008, drawn here (Natural Earth outlines, public domain). usage: (from tools/) python3 quiet_wealth_drawings.py <countries.geojson> <out dir>"""
from quiet_draw import *
f,a=page('Nigeria'); world(a,(-6.5,22.5,3,15),{'Nigeria':'#6f5d30'})
for n,la,lo,dx,dy,ha in (('Kano',12.0,8.52,.35,.45,'left'),('Lagos',6.52,3.38,-.35,.5,'right'),('Lekki refinery',6.45,3.98,.1,-1.1,'center'),('Obajana cement plant',7.92,6.43,.35,.45,'left')):
    a.plot(lo,la,'o',ms=20,mfc=GOLD,mec=INK,mew=2,zorder=8); txt(a,lo+dx,la+dy,n,38,ha)
save(f,'map_nigeria')
H=['Nigeria','Senegal','Ethiopia','Zambia','Cameroon','South Africa','United Republic of Tanzania']
assert all(any(c['properties']['ADMIN']==h for c in C) for h in H)
for v in (False,True):
    f,a=page('Dangote Cement\nacross Africa' if v else 'Dangote Cement across Africa',v); world(a,(-39,65,-37,38) if v else (-44,76,-36,22),{h:GOLD if h=='Nigeria' else '#8a7136' for h in H})
    for n,x,y,ha in (('Senegal',-19,14,'right'),('Nigeria',5,1.5,'right'),('Cameroon',6,-4,'right'),('Ethiopia',49,8.5,'left'),('Tanzania',41.5,-6,'left'),('Zambia',10,-14,'right'),('South Africa',34,-31,'left')):
        if v and n=='Ethiopia': x,y,ha=40,17.5,'center'
        txt(a,x,y-1.5*(v and n=='Cameroon'),n,28 if v else 32,ha)
    save(f,'map_africa'+'_v'*v)
for v in (False,True):
    f,a=board("Debt moved off\nEnron's books" if v else "Debt moved off Enron's books",v); bx,bw,nx,nw=(1.9,3.1,7.3,4.9) if v else (3.2,4.6,12.6,5.6); box(a,bx,4.2,bw,3,'ENRON',RED,36 if v else 54)
    for i,n in enumerate(('Chewco','JEDI','LJM1 and LJM2','The Raptors')): y=7-i*1.95; box(a,nx,y,nw,1.45,n,size=30 if v else 40); arrow(a,(bx+bw/2+.1,4.2+(1-i*.65)),(nx-nw/2-.1,y))
    txt(a,bx if v else 7.6,1.5 if v else .5,'debt and\nlosses' if v else 'debt and losses',34,c=GOLD); save(f,'dia_spe'+'_v'*v)
    f,a=board('Insured with\nits own shares' if v else 'Insured with its own shares',v); l,r,w=(2.15,7.85,3.9) if v else (3.2,12.8,4.8); box(a,l,4,w,2.3,'ENRON',RED,40 if v else 54); box(a,r,4,w,2.3,'The Raptors',LAND,31 if v else 42)
    arrow(a,(l+.6,5.3),(r-.6,5.3),-.22); arrow(a,(r-.6,2.7),(l+.6,2.7),-.22); txt(a,(l+r)/2,7.2,"Enron's own shares",36); txt(a,(l+r)/2,.8,'"protection" against losses',36); save(f,'dia_raptors'+'_v'*v)
f,a=board('Mark-to-market, a simple example')
for i in range(20): a.add_patch(plt.Rectangle((.9+i*.72,1.5),.52,.5,fc=LAND,ec=LINE,zorder=4))
a.add_patch(plt.Rectangle((.9,2),.52,5.2,fc=GOLD,ec=INK,zorder=5)); txt(a,2,6.3,'20 years of profit, booked now',40,'left',GOLD)
txt(a,1.5,.7,'Year 1',34); txt(a,14.3,.7,'Year 20',34); txt(a,8.9,3.2,'The cash arrives slowly, or not at all',38); save(f,'dia_mtm')
