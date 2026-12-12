import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB').resize((1280, 720), Image.LANCZOS)
F = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
text = 'THE CARDBOARD STARSHIP!'
size = 120
while True:
    f = ImageFont.truetype(F, size)
    l, t, r, b = f.getbbox(text, stroke_width=10)
    if r - l <= 1200: break
    size -= 2
x = (1280 - (r - l)) // 2 - l; y = 22 - t
sh = Image.new('L', im.size, 0); ImageDraw.Draw(sh).text((x, y + 7), text, font=f, fill=150, stroke_width=10, stroke_fill=150)
im.paste((0, 0, 0), (0, 0), sh.filter(ImageFilter.GaussianBlur(6)))
ImageDraw.Draw(im).text((x, y), text, font=f, fill=(255, 213, 74), stroke_width=10, stroke_fill=(29, 43, 107))
im.save(dst, quality=92)
print(size, r - l)
