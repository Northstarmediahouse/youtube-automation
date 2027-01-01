"""Toys R Us diagrams for Quiet Wealth 010, drawn here; figures are the script's. usage: (from tools/) python3 toys_drawings.py <countries.geojson> <out dir>"""
from quiet_draw import *
for v in (False,True):
    w=10 if v else 16; l,r=(2.6,7.5) if v else (4,12); W=4.5 if v else 6.6
    f,a=board('The 2005 buyout',v)
    box(a,l,6.3,W,2,'The buyers\nabout $1.3 billion',LAND,26 if v else 38); box(a,l,2.9,W,3,'Lenders\nmost of the money',RED,27 if v else 42); box(a,r,4.5,W,3,'Toys R Us\nbought for about\n$6.6 billion',LAND,27 if v else 42)
    for y in (6,3.2): arrow(a,(l+W/2+.05,y),(r-W/2-.1,4.5+(y-4.6)*.45))
    txt(a,w/2,.7,'The debt lands on\nthe company that was bought' if v else 'The debt lands on the company that was bought',30 if v else 40,c=GOLD); save(f,'dia_lbo'+'_v'*v)
    f,a=board('A house that pays\nits own mortgage' if v else 'A house that pays its own mortgage',v)
    box(a,l,6.9,W,1.2,'Small deposit',LAND,28 if v else 38); box(a,l,3.6,W,4.9,'Huge mortgage',RED,32 if v else 50); arrow(a,(l+W/2+.05,4.5),(r-W/2+(.1 if v else .6),4.5))
    a.add_patch(Polygon([(r-1.9,2.2),(r+1.9,2.2),(r+1.9,5),(r,7),(r-1.9,5)],fc=LAND,ec=GOLD,lw=2.5,zorder=5)); txt(a,r,3.9,'makes the\npayments',26 if v else 36); save(f,'dia_house'+'_v'*v)
    f,a=board('Where the cash went first',v)
    box(a,l,4.3,W,2.4,'Toys R Us',LAND,34 if v else 52); box(a,r,6.5,W,2,'Lenders\nabout $400 million\na year',RED,25 if v else 36); arrow(a,(l+W/2+.05,4.8),(r-W/2-.1,6.3))
    for i,s in enumerate(('Newer stores?','A better website?','Lower prices?')): box(a,r,4.3-i*1.45,W,1.1,s,BG,24 if v else 34)
    save(f,'dia_cash'+'_v'*v)
