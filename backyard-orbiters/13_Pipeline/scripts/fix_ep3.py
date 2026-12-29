"""Free paint-out repairs for Episode 3 clips. Writes clips/shotNN_fixed.mp4 (silent); originals are kept.
Usage: python3 fix_ep3.py CLIPS_DIR NN..."""
import sys, subprocess, cv2, numpy as np

def frames(p):
    c = cv2.VideoCapture(p); out = []
    while True:
        ok, f = c.read()
        if not ok: break
        out.append(f)
    assert out, p
    return out, c.get(cv2.CAP_PROP_FPS)

def feather(shape, poly, r=9):
    m = np.zeros(shape[:2], np.uint8); cv2.fillPoly(m, [np.int32(poly)], 255)
    return cv2.GaussianBlur(m, (0, 0), r / 2)[..., None] / 255.0

def blend(f, src, m): return (f * (1 - m) + src * m).astype(np.uint8)

def fix22(fs, d):  # extra standing cone: cover with grass from the same rows further left
    m = feather(fs[0].shape, [(548,308),(582,308),(596,395),(650,400),(622,416),(600,430),(505,428),(508,395),(538,390)])
    return [blend(f, np.roll(f, (-45, 290), (0, 1)), m) for f in fs]

def fix49(fs, d):  # extra right-hand cone: cover with the same spot from shot 19 (same camera)
    plate = frames(f'{d}/shot19.mp4')[0][0]
    m = feather(fs[0].shape, [(1155,305),(1205,305),(1282,395),(1282,440),(1105,440),(1105,395)])
    return [blend(f, plate, m) for f in fs]

def fix36(fs, d):  # second star on the hoodie: cover with plain cloth from just below it
    out = []
    for f in fs:
        h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV); m = cv2.inRange(h, (16,110,120), (34,255,255))
        k = np.zeros_like(m); k[430:505, 984:1040] = m[430:505, 984:1040]
        k = cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (15,15))); k[:, :982] = 0
        out.append(blend(f, np.roll(f, -46, 0), cv2.GaussianBlur(k, (0,0), 1.5)[..., None] / 255.0))
    return out

def fix32(fs, d):  # both takes float the ball back out of the hoop: throw from take 1, drawn ball through the hoop, cheer from take 2
    t1 = frames(f'{d}/shot32_take1.mp4')[0]; K = 22  # frame 8 of the throw is t1[30]
    at = {3:(530,304), 4:(565,292), 5:(596,288), 6:(626,290), 7:(654,297), 8:(682,306)}; r = 40; R = r + 3
    yy, xx = np.mgrid[-R:R+1, -R:R+1]; disc = cv2.GaussianBlur(np.clip(r - 2.5 - np.hypot(xx, yy), 0, 1), (0, 0), .8)
    sprite = t1[K+8][306-R:306+R+1, 682-R:682+R+1]
    path = [(711,321),(738,341),(762,367),(783,398),(801,434),(815,474),(825,518),(830,538),(834,526),(838,521),(842,527),(845,538)]
    out = list(t1[K:K+9])
    for n, (x, y) in enumerate(path):
        k = [8,7,6,5,6,7][n % 6]; f = t1[K+k].copy(); bx, by = at[k]
        m = np.zeros(f.shape[:2]); cv2.circle(m, (bx, by), r + 9, 1, -1); m[:, 722:] = 0
        f = blend(f, t1[K+(3 if k > 5 else 8)], cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]); h = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        front = cv2.morphologyEx(cv2.inRange(h, (100,90,90), (125,255,255)), cv2.MORPH_CLOSE, np.ones((5,5))); front[:, :752] = 0  # near rim
        hand = np.array([[777,373],[788,370],[805,369],[819,379],[825,385],[855,388],[867,394],[867,414],[825,408],[805,411],[780,407]])
        cv2.fillPoly(front, [hand], 255)
        leg = cv2.inRange(h, (8,40,30), (27,175,215)); leg[:, :836] = 0; leg[:440] = 0
        front |= cv2.morphologyEx(leg, cv2.MORPH_CLOSE, np.ones((9,9)))
        sh = np.zeros(f.shape[:2]); cv2.ellipse(sh, (x + 8, 578), (38, 8), 0, 0, 360, max(0, (y - 420) / 260), -1); sh[front > 0] = 0
        f = (f * (1 - cv2.GaussianBlur(sh, (0, 0), 4)[..., None])).astype(np.uint8)
        spin = cv2.warpAffine(sprite, cv2.getRotationMatrix2D((R, R), -9 * n, 1), (2*R+1, 2*R+1), borderMode=cv2.BORDER_REPLICATE)
        w = slice(y-R, y+R+1), slice(x-R, x+R+1); a = (disc * (1 - cv2.GaussianBlur(front[w], (0, 0), .8) / 255.0))[..., None]
        f[w] = blend(f[w], spin, a); out.append(f)
    H, W = fs[0].shape[:2]; cw, ch = int(W / 1.2), int(H / 1.2); x0, y0 = 60, 95  # closer cut hides the change of take
    return out + [cv2.resize(f[y0:y0+ch, x0:x0+cw], (W, H), interpolation=cv2.INTER_LANCZOS4) for f in fs[37:]]

def fix16(fs, d):  # gold side stripe on both sneakers: repaint in the navy of the shoe next to it
    out = []
    for f in fs:
        b = f[606:656, 868:910]; h = cv2.cvtColor(b, cv2.COLOR_BGR2HSV); L = cv2.cvtColor(b, cv2.COLOR_BGR2LAB).astype(np.float32)
        gold = cv2.inRange(h, (6,95,70), (24,255,255)); navy = cv2.inRange(h, (108,60,40), (135,255,190))
        m = cv2.dilate(gold, np.ones((5,5), np.uint8)) & (cv2.dilate(gold, np.ones((3,3), np.uint8)) | cv2.inRange(h, (100,0,0), (179,255,110)))
        w = ((navy > 0) & (m == 0)).astype(np.float32); n = L.copy(); n[..., 1:] = np.median(L[navy > 0], 0)[1:]
        n[..., 0] = cv2.GaussianBlur(L[..., 0]*w, (0,0), 6) / (cv2.GaussianBlur(w, (0,0), 6) + 1e-3)  # shoe shading carried across
        g = f.copy(); g[606:656, 868:910] = blend(b, cv2.cvtColor(n.clip(0,255).astype(np.uint8), cv2.COLOR_LAB2BGR), cv2.GaussianBlur(m, (0,0), .8)[..., None] / 255.0)
        out.append(blend(g, np.roll(f, -5, 1), feather(f.shape, [(1020,663),(1022,663),(1024,674),(1025,690),(1024,691),(1021,682),(1020,674)], 1.2)))  # sliver on the near shoe
    return out

def fix54(fs, d):  # a third dog appears from frame 48: closer cut on the four at the right, above the dogs
    H, W = fs[0].shape[:2]
    return fs[:48] + [cv2.resize(f[73:457, 567:1250], (W, H), interpolation=cv2.INTER_LANCZOS4) for f in fs[48:]]

d = sys.argv[1]
for n in sys.argv[2:]:
    fs, fps = frames(f'{d}/shot{n}.mp4'); out = globals()['fix' + n](fs, d); assert n == '32' or len(out) == len(fs)
    H, W = out[0].shape[:2]
    p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(fps),'-i','-',
        '-vf','scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',  # same colours as the Kling clips
        '-c:v','libx264','-crf','12','-pix_fmt','yuv420p',f'{d}/shot{n}_fixed.mp4'], stdin=subprocess.PIPE)
    for f in out: p.stdin.write(f.tobytes())
    p.stdin.close(); assert p.wait() == 0; print(n, len(out), 'frames')
