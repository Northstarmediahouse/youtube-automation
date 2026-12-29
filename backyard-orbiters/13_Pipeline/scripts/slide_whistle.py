"""Our own cartoon slide whistle (falling), made from sine waves and noise. No samples used.
Usage: python3 slide_whistle.py out.wav   -> 48 kHz stereo 16-bit, 1.25 s, peak -3 dBFS"""
import math, random, struct, sys, wave

SR, DUR, HI, LO = 48000, 1.25, 1650.0, 560.0

def samples():
    rnd = random.Random(7)  # fixed seed: every render is identical
    n, phase, breath, out = int(SR * DUR), 0.0, 0.0, []
    for i in range(n):
        t = i / SR
        x = t / DUR
        slide = min(1.0, max(0.0, (x - 0.06) / 0.86))
        slide = slide * slide * (3 - 2 * slide)
        f = HI * (LO / HI) ** slide
        f *= 1 + (0.006 + 0.012 * x) * math.sin(2 * math.pi * 6.5 * t)
        phase += 2 * math.pi * f / SR
        tone = math.sin(phase) + 0.10 * math.sin(2 * phase) + 0.16 * math.sin(3 * phase)
        breath += 0.35 * (rnd.uniform(-1, 1) - breath)
        env = min(1.0, t / 0.025) * min(1.0, (DUR - t) / 0.16) ** 1.5
        out.append(env * (tone + 0.10 * breath))
    peak = max(map(abs, out))
    return [s / peak * 10 ** (-3 / 20) for s in out]

if __name__ == '__main__':
    s = samples()
    assert len(s) == int(SR * DUR) and abs(max(map(abs, s)) - 0.7079) < 1e-3 and abs(s[-1]) < 0.01
    with wave.open(sys.argv[1], 'wb') as w:
        w.setparams((2, 2, SR, 0, 'NONE', ''))
        w.writeframes(b''.join(struct.pack('<hh', *(round(v * 32767),) * 2) for v in s))
