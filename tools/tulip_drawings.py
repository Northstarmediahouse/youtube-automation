"""Tulip mania diagrams for Quiet Wealth 011, drawn here; facts are the script's. usage: (from tools/) python3 tulip_drawings.py <countries.geojson> <out dir>"""
from quiet_draw import *
for v in (False,True):
    w=10 if v else 16
    def chain(title,items,note,name,col=lambda i:LAND):
        f,a=board(title,v); n=len(items)
        if v:
            for i,s in enumerate(items):
                y=7.4-i*(5.3/(n-1)); box(a,5,y,7,1.15,s.replace("\n",": ",1).replace("\n"," ") if n==3 else s,col(i),25)
                if i<n-1: arrow(a,(5,y-.6),(5,y-5.3/(n-1)+.62))
        else:
            W=14.6/n-.45
            for i,s in enumerate(items):
                x=.7+W/2+i*(W+.6); box(a,x,4.6,W,3,s,col(i),34 if n<4 else 30)
                if i<n-1: arrow(a,(x+W/2+.03,4.6),(x+W/2+.57,4.6))
        txt(a,w/2,.55 if v else 1.4,note[v],28 if v else 38,c=GOLD); save(f,name+'_v'*v)
    chain('The tulip year',['Spring\nthe flower\nblooms','Summer\nbulbs are\nlifted','Winter\nbulbs in\nthe ground'],['In the 1630s, buyers traded bulbs they could not see','Winter buyers could not see\nwhat they were buying'],'dia_year',lambda i:RED if i==2 else LAND)
    chain('One bulb, many promises',['Grower','Buyer 1','Buyer 2','Buyer 3'],['Each one promises to pay. The bulb stays in the ground.','Each one signs a promise to pay.\nThe bulb stays in the ground.'],'dia_chain',lambda i:RED if i==3 else LAND)
    chain('How the legend travelled',['1637\npamphlets','1700s\nBeckmann','1841\nMackay','Today\nretold'],['Warnings, repeated until they sounded like facts','Warnings, repeated until\nthey sounded like facts'],'dia_legend',lambda i:RED if i==2 else LAND)
