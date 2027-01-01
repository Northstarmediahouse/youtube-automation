"""Soften bystanders' faces: softfaces.soft(path, [(cx,cy,rx,ry), ...]) in pixels; keeps one untouched copy as <name>.orig"""
import os,shutil
from PIL import Image,ImageDraw,ImageFilter
def soft(p,E,r=26):
    if not os.path.exists(p+'.orig'): shutil.copy(p,p+'.orig')
    im=Image.open(p+'.orig').convert('RGB'); m=Image.new('L',im.size,0); d=ImageDraw.Draw(m)
    for x,y,a,b in E: d.ellipse((x-a,y-b,x+a,y+b),fill=255)
    im.paste(im.filter(ImageFilter.GaussianBlur(r)),(0,0),m.filter(ImageFilter.GaussianBlur(14))); im.save(p,quality=94,format='JPEG')
