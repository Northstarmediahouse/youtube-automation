"""Warren Buffett diagrams for Quiet Wealth 012, drawn here; figures are the script's. usage: (from tools/) python3 buffett_drawings.py <countries.geojson> <out dir>"""
from quiet_draw import *
for v in (False,True):
    w=10 if v else 16; l,r=(2.6,7.5) if v else (4,12); W=4.5 if v else 6.6; k=.68 if v else 1
    f,a=board('The plan: one last puff',v)
    for x,s,c in ((l,'Buy\nabout $7.50',LAND),(r,'Sell back\n$11.50',LAND)): box(a,x,4.6,W,2.6,s,c,46*k)
    arrow(a,(l+W/2+.05,4.6),(r-W/2-.1,4.6)); txt(a,w/2,1.5,'A quick profit of\nabout 50%' if v else 'A quick profit of about 50%',44*k,c=GOLD); save(f,'dia_plan'+'_v'*v)
    f,a=board('The eighth of a dollar',v)
    box(a,l,5.4,W,2.4,'Agreed\n$11.50',LAND,50*k); box(a,r,5.4,W,2.4,'In writing\n$11.375',RED,50*k); arrow(a,(l+W/2+.05,5.4),(r-W/2-.1,5.4))
    txt(a,w/2,2.6,'225,000 shares x 12.5 cents',(38 if v else 42)*(.8 if v else 1)); txt(a,w/2,1.1,'= about $28,000',54*(.8 if v else 1),c=GOLD); save(f,'dia_offer'+'_v'*v)
    f,a=board('Who owned Berkshire?',v)   # bar lengths are the real shares: 61 and 39
    x0,T=(.5,9) if v else (1,14); a.add_patch(Polygon([(x0,4),(x0+T*.61,4),(x0+T*.61,6.4),(x0,6.4)],fc=LAND,ec=GOLD,lw=2.5,zorder=5)); a.add_patch(Polygon([(x0+T*.61,4),(x0+T,4),(x0+T,6.4),(x0+T*.61,6.4)],fc=RED,ec=GOLD,lw=2.5,zorder=5))
    txt(a,x0+T*.305,5.2,'61%\nhis partnership',44*k); txt(a,x0+T*.805,5.2,'39%\nother\nshareholders' if v else '39%\nother shareholders',(30 if v else 36)*(.85 if v else 1))
    box(a,w/2,1.5,w*.8,1.5,'National Indemnity, 1967',BG,40*k); arrow(a,(w/2,2.35),(w/2,3.9)); save(f,'dia_split'+'_v'*v)
    f,a=board('Why the savings vanished',v)
    for i,s in enumerate(('Every mill buys the new machine','Costs fall for everyone','Prices fall for everyone','The savings go to the customers')):
        y=7-i*1.95; box(a,w/2,y,w*.86 if v else 10.5,1.25,s,RED if i==3 else LAND,(31 if v else 38))
        if i<3: arrow(a,(w/2,y-.65),(w/2,y-1.3))
    save(f,'dia_machines'+'_v'*v)
    f,a=board('Net worth of the company',v)   # bar heights to scale
    for x,h,s,y in ((l,5,'$55 million','1955'),(r,2,'$22 million','1964')):
        b=W*.3; a.add_patch(Polygon([(x-b,1.3),(x+b,1.3),(x+b,1.3+h),(x-b,1.3+h)],fc=RED if x==r else LAND,ec=GOLD,lw=2.5,zorder=5)); txt(a,x,1.3+h+.6,s,44*k); txt(a,x,.65,y,38*k,c=GOLD)
    save(f,'dia_worth'+'_v'*v)
