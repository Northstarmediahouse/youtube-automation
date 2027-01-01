import math, os, random
from PIL import Image, ImageDraw, ImageFilter
# Run in the work folder used for the build; frames are written to gfx/ inside it.
S = os.getcwd() + '/gfx/'
LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../04_Branding/backyard_orbiters_official_logo.png')
W, H, FPS = 1920, 1080, 24
YEL = (255, 213, 74)

def ease_out(x): return 1 - (1 - x) ** 3
def ease_back(x, s=1.7): x -= 1; return x * x * ((s + 1) * x + s) + 1

def star(d, cx, cy, r, fill, rot=0.0):
    pts = []
    for k in range(10):
        a = rot + math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(a), cy - rr * math.sin(a)))
    d.polygon(pts, fill=fill)

# 1) dotted orbit trace: 4 s (96 frames), around the chalk loop
def orbit():
    os.makedirs(S + 'orbit', exist_ok=True)
    cx, cy, rx, ry = 1020, 885, 690, 128
    N = 96; ndots = 54
    for f in range(N):
        p = min(1, ease_out(f / 72))           # trace finishes at 3 s
        fade = 1 if f < 84 else (N - f) / 12   # fade last 0.5 s
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        shown = int(ndots * p)
        for k in range(shown):
            a = math.pi / 2 + 2 * math.pi * k / ndots   # start at front, go around
            x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
            r = 9 if k % 2 == 0 else 6
            d.ellipse((x - r, y - r, x + r, y + r), fill=YEL + (int(235 * fade),))
        # leading "Earth" glow dot
        a = math.pi / 2 + 2 * math.pi * p
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); g = ImageDraw.Draw(glow)
        g.ellipse((x - 34, y - 34, x + 34, y + 34), fill=(255, 255, 200, int(160 * fade)))
        glow = glow.filter(ImageFilter.GaussianBlur(14))
        im = Image.alpha_composite(glow, im); d = ImageDraw.Draw(im)
        d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=(70, 150, 255, int(255 * fade)), outline=(255, 255, 255, int(255 * fade)), width=4)
        im.save(S + f'orbit/{f:03d}.png')

# 2) star-sparkle wipe centred on the cut at 0:30 (29.6 -> 30.4, 20 frames)
def wipe():
    os.makedirs(S + 'wipe', exist_ok=True)
    random.seed(7)
    stars = [(random.uniform(-200, 200), random.uniform(0, H), random.uniform(14, 46), random.uniform(0, 1.2), random.random() < 0.35) for _ in range(90)]
    N = 20
    for f in range(N):
        t = f / (N - 1)
        bx = -300 + t * (W + 600)               # band sweeps left -> right
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        band = Image.new('RGBA', (W, H), (0, 0, 0, 0)); b = ImageDraw.Draw(band)
        b.rectangle((bx - 140, 0, bx + 140, H), fill=(255, 240, 180, 150))
        band = band.filter(ImageFilter.GaussianBlur(60))
        im = Image.alpha_composite(im, band); d = ImageDraw.Draw(im)
        for ox, y, r, rot, white in stars:
            x = bx + ox + (y - H / 2) * 0.18
            col = (255, 255, 255) if white else YEL
            star(d, x, y, r, col + (240,), rot + t * 2)
        flash = max(0, 1 - abs(t - 0.5) / 0.18)  # white flash at the cut
        if flash:
            im = Image.alpha_composite(im, Image.new('RGBA', (W, H), (255, 255, 240, int(120 * flash))))
        im.save(S + f'wipe/{f:03d}.png')

# 3) logo scale-in for the end card (shot 42, 147.0 -> 150.0, 72 frames)
def logo(opt=2):
    os.makedirs(S + 'logo', exist_ok=True)
    src = Image.open(LOGO).convert('RGBA')
    src = src.crop(src.split()[3].point(lambda v: 255 if v > 8 else 0).getbbox())
    tw = 640; base = src.resize((tw, int(src.height * tw / src.width)), Image.LANCZOS)
    cx, top = 1550, 14
    N = 72
    for f in range(N):
        t = f / FPS
        p = min(1, t / 0.7)
        s = 0.55 + 0.45 * ease_back(p) if p < 1 else 1.0
        a = min(1, t / 0.35)
        im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        w, h = max(2, int(base.width * s)), max(2, int(base.height * s))
        lg = base.resize((w, h), Image.LANCZOS)
        if a < 1:
            al = lg.split()[3].point(lambda v: int(v * a)); lg.putalpha(al)
        im.alpha_composite(lg, (cx - w // 2, top + (base.height - h) // 2))
        im.save(S + f'logo/{f:03d}.png')
    return base.height

if __name__ == '__main__':
    orbit(); wipe(); print('logo h', logo(2))
