#!/usr/bin/env python3
"""Backyard Orbiters thumbnail template (1280x720).

Usage:
  python3 make_thumbnail.py ART.png "HOOK TEXT" EPISODE_NUMBER OUT.jpg [--guide]

Layout (locked):
  - Clean episode art, full bleed (no baked text)
  - Official logo, top-left
  - Episode badge (navy disc, gold ring), top-right
  - Hook: 2-5 words, yellow with navy outline, bottom-left, one line (<=96 px) so faces stay clear
  - Bottom-right 220x80 kept clear for YouTube's duration stamp
"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
LOGO = os.path.join(ROOT, '04_Branding', 'backyard_orbiters_official_logo.png')
FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
YELLOW, NAVY, GOLD, WHITE = (255, 213, 74), (29, 43, 107), (245, 182, 40), (255, 255, 255)
W, H = 1280, 720

def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))

def shadowed(base, layer, xy, blur=10, off=(0, 6), alpha=150):
    a = layer.getchannel('A').point(lambda v: v * alpha // 255)
    sh = Image.new('RGBA', layer.size, (0, 0, 0, 0)); sh.putalpha(a)
    sh = sh.filter(ImageFilter.GaussianBlur(blur))
    base.alpha_composite(sh, (xy[0] + off[0], xy[1] + off[1]))
    base.alpha_composite(layer, xy)

def logo(width):
    lg = Image.open(LOGO).convert('RGBA'); lg = lg.crop(lg.getchannel('A').getbbox())
    return lg.resize((width, round(lg.height * width / lg.width)), Image.LANCZOS)

def wrap(text, font, maxw, stroke):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if font.getbbox(t, stroke_width=stroke)[2] <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def make(art, hook, ep, out, guide=False):
    im = cover(Image.open(art).convert('RGB'), W, H).convert('RGBA')
    # bottom gradient for text legibility
    g = Image.new('L', (1, H)); [g.putpixel((0, y), int(max(0, (y - H * 0.55) / (H * 0.45)) ** 1.6 * 150)) for y in range(H)]
    im.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), c) for c in (10, 18, 60)] + [g.resize((W, H))]))
    shadowed(im, logo(330), (26, 20))
    # episode badge
    d = ImageDraw.Draw(im); cx, cy, r = W - 92, 88, 66
    d.ellipse((cx - r - 7, cy - r - 7 + 5, cx + r + 7, cy + r + 7 + 5), fill=(0, 0, 0, 90))
    d.ellipse((cx - r - 7, cy - r - 7, cx + r + 7, cy + r + 7), fill=GOLD)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=NAVY)
    f1, f2 = ImageFont.truetype(FB, 26), ImageFont.truetype(FB, 64 if int(ep) < 10 else 54)
    d.text((cx, cy - 30), 'EP', font=f1, fill=YELLOW, anchor='mm')
    d.text((cx, cy + 14), str(ep), font=f2, fill=WHITE, anchor='mm')
    # hook text
    stroke, maxw = 11, 1010
    for size in range(96, 56, -2):          # one line preferred; faces must stay clear
        f = ImageFont.truetype(FB, size); lines = wrap(hook.upper(), f, maxw, stroke)
        if len(lines) == 1: break
    else:
        f = ImageFont.truetype(FB, 80); size = 80; lines = wrap(hook.upper(), f, maxw, stroke)[:2]
    lh = int(size * 1.02); y = H - 34 - lh * len(lines)
    txt = Image.new('RGBA', (W, H), (0, 0, 0, 0)); td = ImageDraw.Draw(txt)
    for i, ln in enumerate(lines):
        ln = ln.replace(' ', '  ')  # extra word spacing so the outline doesn't merge words
        td.text((40, y + i * lh), ln, font=f, fill=YELLOW, stroke_width=stroke, stroke_fill=NAVY, anchor='la')
    shadowed(im, txt, (0, 0), blur=8, off=(0, 7), alpha=170)
    if guide:
        gd = ImageDraw.Draw(im)
        gd.rectangle((W - 220, H - 80, W - 1, H - 1), outline=(255, 60, 60), width=4)
        gd.text((W - 210, H - 60), 'keep clear\n(duration)', font=ImageFont.truetype(FB, 20), fill=(255, 60, 60))
    im.convert('RGB').save(out, quality=93)
    print(out, size, lines)

if __name__ == '__main__':
    a = sys.argv[1:]
    make(a[0], a[1], a[2], a[3], '--guide' in a)
