#!/usr/bin/env python3
"""Star Explorers / Backyard Orbiters YouTube channel banner (2560x1440).

Usage: python3 make_banner.py sky|ART.png OUT.png   ("sky" = designed sky + family portrait badges)
       [--guide] [--line1 "..."] [--line2 "..."]

YouTube display areas (centered):
  TV: full 2560x1440 | Desktop: 2560x423 | Tablet: 1855x423 | Phone/all devices (safe): 1546x423
All logo and text stay inside the 1546x423 safe area.
"""
import sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LOGO = os.path.join(ROOT, '04_Branding', 'backyard_orbiters_official_logo.png')
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
FS = '/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
YELLOW, NAVY, GOLD, WHITE = (255, 213, 74), (29, 43, 107), (245, 182, 40), (255, 255, 255)
W, H = 2560, 1440
SW, SH = 1546, 423
SX, SY = (W - SW) // 2, (H - SH) // 2

def cover(im, w, h, focus_y=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = (im.width - w) // 2; y = int((im.height - h) * focus_y)
    return im.crop((x, y, x + w, y + h))

def star(d, cx, cy, r, fill):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

import random

# Face crops in the Ep02 clean key art (2752x1536): (cx, cy, radius). Approved, on-model art.
PORTRAITS = {
    'chol': (610, 430, 165), 'maria': (1150, 520, 160), 'kamau': (880, 700, 175),
    'anyiel': (1660, 470, 180), 'sebastian': (1730, 1030, 165),
    'ocean': (250, 1080, 210), 'tiko': (2320, 1170, 190),
}
PORTRAIT_ART = os.path.join(ROOT, '06_Video_Production', 'Ep02_The_Cardboard_Starship', 'thumbnail_keyart_clean.png')

def sky():
    """Procedural daytime sky: gradient, soft clouds, sparkles, gold orbit arc."""
    im = Image.new('RGBA', (W, H)); px = im.load()
    top, bot = (36, 96, 200), (170, 220, 255)
    grad = Image.new('RGB', (1, H))
    for y in range(H):
        t = y / (H - 1); grad.putpixel((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    im = grad.resize((W, H)).convert('RGBA')
    rnd = random.Random(7)
    cl = Image.new('RGBA', (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cl)
    for (cx, cy, sc) in [(260, 250, 1.2), (2250, 200, 1.4), (1280, 1180, 1.8), (420, 1250, 1.3), (2150, 1230, 1.5), (1900, 330, 0.8)]:
        for _ in range(9):
            dx, dy, r = rnd.uniform(-160, 160) * sc, rnd.uniform(-35, 35) * sc, rnd.uniform(55, 95) * sc
            cd.ellipse((cx + dx - r, cy + dy - r * 0.8, cx + dx + r, cy + dy + r * 0.8), fill=(255, 255, 255, 200))
    im.alpha_composite(cl.filter(ImageFilter.GaussianBlur(22)))
    d = ImageDraw.Draw(im)
    # gold orbit arc around the centre
    orb = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(orb)
    od.ellipse((260, 330, W - 260, H - 330), outline=GOLD + (230,), width=10)
    im.alpha_composite(orb.filter(ImageFilter.GaussianBlur(1.2)))
    for _ in range(70):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        star(d, x, y, rnd.uniform(6, 16), (255, 236, 150, 255))
    return im

def medallion(name, d):
    cx, cy, r = PORTRAITS[name]
    src = Image.open(PORTRAIT_ART).convert('RGB').crop((cx - r, cy - r, cx + r, cy + r)).resize((d, d), Image.LANCZOS)
    m = Image.new('L', (d * 4, d * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, d * 4 - 1, d * 4 - 1), fill=255)
    src.putalpha(m.resize((d, d), Image.LANCZOS))
    ring = 14; out = Image.new('RGBA', (d + ring * 2, d + ring * 2), (0, 0, 0, 0)); rd = ImageDraw.Draw(out)
    rd.ellipse((0, 0, d + ring * 2 - 1, d + ring * 2 - 1), fill=GOLD)
    rd.ellipse((6, 6, d + ring * 2 - 7, d + ring * 2 - 7), fill=WHITE)
    out.alpha_composite(src, (ring, ring)); return out

def place_portraits(im):
    """Two clusters in the desktop-visible strips left and right of the safe area."""
    d = 162; c = d + 28; y1 = SY + 8; y2 = SY + SH - c - 8   # two rows inside the 423 px strip
    left = [('chol', d, 48, y1), ('maria', d, 48 + c + 18, y1), ('kamau', d, 48, y2), ('ocean', d, 48 + c + 18, y2)]
    rx = W - 48 - 2 * c - 18
    right = [('anyiel', d, rx, y1), ('sebastian', d, rx + c + 18, y1), ('tiko', d, rx + (c + 18) // 2, y2)]
    for (n, d, x, y) in left + right:
        md = medallion(n, d); shadowed(im, md, (x, y), blur=12, off=(0, 8), alpha=120)

def shadowed(base, layer, xy, blur=10, off=(0, 6), alpha=150):
    a = layer.getchannel('A').point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    pad = Image.new('RGBA', base.size, (0, 0, 0, 0)); pad.alpha_composite(sh, (xy[0] + off[0], xy[1] + off[1]))
    base.alpha_composite(pad); base.alpha_composite(layer, xy)

def make(art, out, guide=False, line1='Family adventures & songs for kids', line2='NEW EVERY WEEK'):
    if art == 'sky':
        im = sky(); place_portraits(im)
    else:
        im = cover(Image.open(art).convert('RGB'), W, H).convert('RGBA')
    # panel inside safe area
    pad = 10
    panel = Image.new('RGBA', (W, H), (0, 0, 0, 0)); pd = ImageDraw.Draw(panel)
    box = (SX + pad, SY + pad, SX + SW - pad, SY + SH - pad)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((box[0], box[1] + 12, box[2], box[3] + 12), 60, fill=(0, 0, 0, 120))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(18)))
    pd.rounded_rectangle(box, 60, fill=NAVY + (225,), outline=GOLD, width=8)
    im.alpha_composite(panel)
    d = ImageDraw.Draw(im)
    # logo, left half of panel
    lg = Image.open(LOGO).convert('RGBA'); lg = lg.crop(lg.getchannel('A').getbbox())
    lh = SH - 70; lw = round(lg.width * lh / lg.height)
    if lw > 700: lw = 700; lh = round(lg.height * lw / lg.width)
    lg = lg.resize((lw, lh), Image.LANCZOS)
    im.alpha_composite(lg, (SX + 50, SY + (SH - lh) // 2))
    # text, right side
    tx = SX + 50 + lw + 60; tw = SX + SW - 50 - tx
    f1 = ImageFont.truetype(FS, 60)
    while f1.getbbox(line1)[2] > tw and f1.size > 30: f1 = ImageFont.truetype(FS, f1.size - 2)
    f2 = ImageFont.truetype(FB, 92)
    while f2.getbbox(line2, stroke_width=8)[2] > tw - 90 and f2.size > 40: f2 = ImageFont.truetype(FB, f2.size - 2)
    cy = SY + SH // 2
    d.text((tx, cy - 40), line1, font=f1, fill=WHITE, anchor='ls')
    b = d.textbbox((tx, cy + 25), line2, font=f2, anchor='lt', stroke_width=8)
    d.text((tx, cy + 25), line2, font=f2, fill=YELLOW, anchor='lt', stroke_width=8, stroke_fill=(15, 22, 60))
    star(d, b[2] + 52, (b[1] + b[3]) / 2, 38, GOLD)
    d.text((tx, cy - 128), 'STAR EXPLORERS PRESENTS', font=ImageFont.truetype(FB, 34), fill=GOLD, anchor='ls')
    if guide:
        g = ImageDraw.Draw(im)
        for (w, h, c, lab) in [(2560, 423, (0, 200, 255), 'Desktop 2560x423'), (1855, 423, (0, 255, 120), 'Tablet 1855x423'), (1546, 423, (255, 60, 60), 'SAFE AREA (all devices) 1546x423')]:
            x0, y0 = (W - w) // 2, (H - h) // 2
            g.rectangle((x0, y0, x0 + w - 1, y0 + h - 1), outline=c, width=6)
            g.text((x0 + 14, y0 - 50), lab, font=ImageFont.truetype(FB, 36), fill=c)
        g.text((30, 30), 'TV: full 2560x1440', font=ImageFont.truetype(FB, 44), fill=(255, 255, 255))
    im.convert('RGB').save(out)
    print(out)

if __name__ == '__main__':
    a = sys.argv[1:]
    kw = {}
    if '--line1' in a: kw['line1'] = a[a.index('--line1') + 1]
    if '--line2' in a: kw['line2'] = a[a.index('--line2') + 1]
    make(a[0], a[1], '--guide' in a, **kw)
