"""Prove the free, local studio tools work: python3 tools/studio_check.py  (about 30 s, no credits).

Makes a real voice line, picture, captioned video and transcript in a temp folder.
`pipeline doctor` only checks that packages import; this runs them.
"""
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

LINE = "Good morning. This voice was made on our own machine."
CACHE = Path.home() / ".cache" / "kokoro"
PAGE = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
const p=await b.newPage({viewport:{width:1080,height:1350}});
await p.setContent('<body style="background:#1b2a41;color:#f5c542;font:700 90px sans-serif">Studio check');
await p.screenshot({path:process.argv[1]});await b.close()})()"""


def voice(d: Path) -> str:
    import numpy as np
    from kokoro_onnx import Kokoro
    k = Kokoro(str(next(CACHE.glob("*.onnx"))), str(next(CACHE.glob("voices*.bin"))))
    audio, rate = k.create(LINE, voice="am_michael", lang="en-us")
    with wave.open(str(d / "v.wav"), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes((audio * 32767).astype(np.int16).tobytes())
    return f"{len(k.get_voices())} voices"


def picture(d: Path) -> str:
    subprocess.run(["node", "-e", PAGE, str(d / "p.png")], check=True, capture_output=True, timeout=60)
    from PIL import Image
    return "web page to picture, %dx%d" % Image.open(d / "p.png").size


def video(d: Path) -> str:
    (d / "c.srt").write_text("1\n00:00:00,000 --> 00:00:03,000\nStudio check\n")
    subprocess.run(["ffmpeg", "-v", "error", "-loop", "1", "-i", "p.png", "-i", "v.wav", "-vf", "subtitles=c.srt",
                    "-r", "30", "-shortest", "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14", "o.mp4"],
                   cwd=d, check=True, capture_output=True, timeout=60)
    return "captioned mp4 at -14 LUFS"


def transcript(d: Path) -> str:
    from faster_whisper import WhisperModel
    segs, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(str(d / "v.wav"))
    text = " ".join(s.text for s in segs).strip()
    assert "good morning" in text.lower() and "machine" in text.lower(), f"heard: {text!r}"
    return "speech to text matches"


def main() -> int:
    bad = 0
    with tempfile.TemporaryDirectory() as t:
        for step in (voice, picture, video, transcript):  # video and transcript need the first two
            try:
                print(f"OK    {step.__name__}: {step(Path(t))}")
            except Exception as e:  # report every tool, not only the first broken one
                bad += 1
                print(f"FAIL  {step.__name__}: {type(e).__name__}: {str(e)[:200]}")
    return bad


if __name__ == "__main__":
    sys.exit(main())
