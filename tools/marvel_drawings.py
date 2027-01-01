"""Marvel diagrams for Quiet Wealth 009, drawn here; figures are the script's. usage: (from tools/) python3 marvel_drawings.py <countries.geojson> <out dir>"""
from quiet_draw import *
for v in (False,True):
    w=10 if v else 16
    f,a=board('Who owned\nthe film rights' if v else 'Who owned the film rights',v)
    for i,(h,s) in enumerate((('X-Men','20th Century Fox'),('Blade','New Line Cinema'),('Spider-Man','Sony'))):
        y=6.5-i*2.5; box(a,2.2 if v else 3.4,y,3.6 if v else 5,1.6,h,RED,30 if v else 46); box(a,7.4 if v else 12.2,y,4.7 if v else 6.2,1.6,s,LAND,26 if v else 42); arrow(a,(4.1 if v else 6.1,y),(4.95 if v else 8.9,y))
    save(f,'dia_rights'+'_v'*v)
    f,a=board('Licensing vs. owning',v)
    for i,(t,r,k) in enumerate((('Licensing','Studio takes the risk','Studio keeps most of the reward'),('Owning','Marvel takes the risk','Marvel keeps the reward'))):
        x=w*(.25+.5*i); W=4.6 if v else 7.2; box(a,x,6.7,W,1.5,t,RED if i==0 else '#6f5d30',34 if v else 50)
        for y,s in ((4.3,r),(1.7,k)): box(a,x,y,W,1.9,s.replace(' takes ','\ntakes ').replace(' keeps ','\nkeeps ').replace('most of the','most of\nthe') if v else s.replace(' keeps most',' keeps\nmost'),LAND,25 if v else 34)
    save(f,'dia_licence'+'_v'*v)
    f,a=board('The 2005 loan',v); l,r,W=(2.5,7.5,4.4) if v else (3.6,12.4,6)
    box(a,l,4,W,2.2,'Merrill Lynch',LAND,30 if v else 44); box(a,r,4,W,2.2,'Marvel',RED,40 if v else 54)
    arrow(a,(l+.4,5.2),(r-.4,5.2),-.22); arrow(a,(r-.4,2.8),(l+.4,2.8),-.22); txt(a,w/2,7.3,'up to $525 million',40,c=GOLD); txt(a,w/2,.7,'film rights to about 10 heroes\nas security' if v else 'film rights to about 10 heroes, as security',32 if v else 38); save(f,'dia_loan'+'_v'*v)
    f,a=board('Growth paid for with debt',v) if not v else board('Growth paid\nfor with debt',v)
    for i,n in enumerate(('Fleer','SkyBox','Panini','Heroes World')): y=7-i*1.95; box(a,7.3 if v else 12.4,y,4.4 if v else 5.6,1.45,n,size=30 if v else 42); arrow(a,(4 if v else 6.2,4.1+(1.5-i)*.5),(5 if v else 9.5,y))
    box(a,2.1 if v else 3.6,4.1,3.6 if v else 5,2.8,'MARVEL',RED,36 if v else 56); txt(a,2.1 if v else 3.6,1.7,'borrowed\nmoney' if v else 'borrowed money',32 if v else 36,c=GOLD); save(f,'dia_buy'+'_v'*v)
