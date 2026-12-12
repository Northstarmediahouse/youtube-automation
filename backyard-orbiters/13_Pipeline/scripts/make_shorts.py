#!/usr/bin/env python3
"""Cut vertical YouTube Shorts (1080x1920) from a finished 16:9 episode master.

Layout: blurred full-frame background, the whole 16:9 frame (nothing cropped)
in the middle, logo + hook on top, burned-in captions under the picture, and a
"full episode" tag kept clear of the Shorts UI (right-side buttons, bottom text).

Usage: python3 make_shorts.py   (cuts every short defined in SHORTS)
"""
import os, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
VP = os.path.join(ROOT, "06_Video_Production")
LOGO = os.path.join(ROOT, "04_Branding", "backyard_orbiters_official_logo.png")
BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
BOLD = "/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf"
W, H = 1080, 1920
FG_Y = 770                      # top of the 1080x608 episode picture
YELLOW, NAVY, GOLD = (255, 213, 74), (29, 43, 107), (245, 182, 40)

EPS = {
    1: "Ep01_The_Great_Backyard_Orbit/final/Backyard_Orbiters_Ep01_The_Great_Backyard_Orbit",
    2: "Ep02_The_Cardboard_Starship/final/Backyard_Orbiters_Ep02_The_Cardboard_Starship",
}
# (episode, number, start, end, hook lines, slug) -- start/end snapped to shot cuts
SHORTS = [
    (1, 1, 18.792, 57.125, ["WHAT IS", "AN ORBIT?"], "What_Is_An_Orbit"),
    (1, 2, 81.292, 126.542, ["SPACE PUPS,", "FETCH!"], "Space_Pups_Fetch"),
    (1, 3, 131.333, 150.10, ["ORBIT QUIZ", "+ BLAST OFF!"], "Orbit_Quiz_Blast_Off"),
    (2, 1, 9.667, 29.375, ["LEARN", "SHAPES!"], "Learn_Shapes"),
    (2, 2, 68.042, 123.958, ["POWER CORE", "DELIVERY!"], "Power_Core_Delivery"),
    (2, 3, 123.958, 150.10, ["3... 2... 1...", "LIFTOFF!"], "Countdown_Liftoff"),
]


def stroke_text(d, xy, text, font, fill, stroke, sw, anchor="mm"):
    d.text(xy, text, font=font, fill=fill, stroke_width=sw, stroke_fill=stroke, anchor=anchor)


def overlay_png(ep, hook, out):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    logo = Image.open(LOGO).convert("RGBA")
    lw = 560
    logo = logo.resize((lw, int(logo.height * lw / logo.width)), Image.LANCZOS)
    sh = Image.new("RGBA", logo.size, (0, 0, 0, 0))
    sh.putalpha(logo.split()[3].point(lambda a: int(a * 0.55)))
    sh = sh.filter(ImageFilter.GaussianBlur(8))
    lx, ly = (W - lw) // 2, 150
    im.alpha_composite(sh, (lx + 6, ly + 10)); im.alpha_composite(logo, (lx, ly))
    y = ly + logo.height + 20
    for line in hook:
        size = 118
        while size > 60:
            f = ImageFont.truetype(BLACK, size)
            if d.textlength(line, font=f) <= W - 120: break
            size -= 4
        stroke_text(d, (W // 2, y + size // 2), line, f, YELLOW, NAVY, 12)
        y += int(size * 1.02)
    # thin gold frame around the picture
    d.rounded_rectangle((0, FG_Y - 6, W - 1, FG_Y + 608 + 5), radius=4, outline=GOLD, width=6)
    # No on-screen 'full episode' tag: link the episode with the Short's Related Video setting instead.
    im.save(out)


def srt_cues(path):
    txt = open(path, encoding="utf-8").read().strip()
    cues = []
    for blk in re.split(r"\n\s*\n", txt):
        ln = blk.strip().splitlines()
        if len(ln) < 3: continue
        a, b = [x.strip() for x in ln[1].split("-->")]
        ts = lambda s: (lambda h, m, r: int(h) * 3600 + int(m) * 60 + float(r.replace(",", ".")))(*s.split(":"))
        text = " ".join(ln[2:])
        text = re.sub(r"^[A-Z ,&]+:\s*", "", text)     # drop speaker labels
        cues.append((ts(a), ts(b), text))
    return cues


def ass_time(t):
    t = max(t, 0); h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def write_ass(cues, start, end, out):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display Black,66,&H00FFFFFF,&H00FFFFFF,&H006B2B1D,&H64000000,0,0,0,0,100,100,0,0,1,7,2,8,90,90,{FG_Y + 608 + 34},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for a, b, t in cues:
        if b <= start or a >= end: continue
        lines.append(f"Dialogue: 0,{ass_time(a - start)},{ass_time(min(b, end) - start)},Cap,,0,0,0,,{t}")
    open(out, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")


def main():
    for ep, n, s, e, hook, slug in SHORTS:
        base = os.path.join(VP, EPS[ep])
        outdir = os.path.join(os.path.dirname(os.path.dirname(base)), "shorts")
        os.makedirs(outdir, exist_ok=True)
        name = f"Backyard_Orbiters_Ep{ep:02d}_Short{n}_{slug}"
        png = os.path.join(outdir, f".{name}_overlay.png"); ass = os.path.join(outdir, f".{name}.ass")
        overlay_png(ep, hook, png)
        write_ass(srt_cues(base + ".en.srt"), s, e, ass)
        dur = e - s
        vf = (f"[0:v]split[a][b];"
              f"[a]scale=-2:{H},crop={W}:{H},boxblur=22:3,eq=brightness=-0.10:saturation=1.15[bg];"
              f"[b]scale={W}:608[fg];[bg][fg]overlay=0:{FG_Y}[v1];[v1][1:v]overlay=0:0[v2];"
              f"[v2]ass='{ass}',fade=t=in:st=0:d=0.25,fade=t=out:st={dur - 0.35:.3f}:d=0.35,format=yuv420p[v]")
        af = f"afade=t=in:st=0:d=0.2,afade=t=out:st={dur - 0.4:.3f}:d=0.4"
        out = os.path.join(outdir, name + ".mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{s:.3f}", "-t", f"{dur:.3f}",
                        "-i", base + ".mp4", "-i", png, "-filter_complex", vf, "-map", "[v]", "-map", "0:a",
                        "-af", af, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-r", "24",
                        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], check=True)
        os.remove(png); os.remove(ass)
        print(f"{out}  {dur:.1f}s")


if __name__ == "__main__":
    main()
