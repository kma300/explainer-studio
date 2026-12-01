"""Key-word strip: 5 frames from 0.4 s before to 0.4 s after a key word, side by side,
so a judge can see an event (a change), which one still cannot show.

Usage:
  python3 -I tools/key_strip.py VIDEO T OUT.png [--mask A,B ...] [--span 0.4] [--n 5]
T is the key word's start in seconds. Each --mask A,B greys the band from A to B
(fractions of the frame height), for burned-in titles and captions. Frames are
numbered 1..N under the strip; no words, no times, so a stranger reads the picture only.
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("t", type=float)
ap.add_argument("out")
ap.add_argument("--mask", action="append", default=[])
ap.add_argument("--span", type=float, default=0.4)
ap.add_argument("--n", type=int, default=5)
a = ap.parse_args()

W, H, LH = 216, 384, 22
bands = [tuple(float(x) for x in m.split(",")) for m in a.mask]
tmp = Path(tempfile.mkdtemp())
times = [a.t - a.span + i * (2 * a.span / (a.n - 1)) for i in range(a.n)]
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 15)
strip = Image.new("RGB", (a.n * (W + 4), H + LH), "white")
d = ImageDraw.Draw(strip)
for i, t in enumerate(times):
    f = tmp / f"f{i}.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{max(t, 0):.3f}", "-i", a.video,
                    "-frames:v", "1", "-vf", f"scale={W}:{H}", str(f)], check=True)
    im = Image.open(f).convert("RGB")
    di = ImageDraw.Draw(im)
    for lo, hi in bands:
        di.rectangle([0, int(lo * H), W, int(hi * H)], fill=(96, 96, 96))
    strip.paste(im, (i * (W + 4) + 2, 0))
    d.text((i * (W + 4) + W // 2 - 4, H + 3), str(i + 1), fill="black", font=font)
strip.save(a.out)
print(a.out, strip.size)
