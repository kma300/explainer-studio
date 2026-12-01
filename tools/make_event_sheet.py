"""Event sheet: frames of one stretch of a reel at N fps, each labelled with its time
and the word being spoken, with a red border where the picture jumps (cut or whip).

Usage:
  python3 -I make_event_sheet.py VIDEO START END FPS WORDS OUT.jpg [COLS]
WORDS is either a reference/<id>/<id>.words.tsv (i, word, start, end) or a
words.json list of {"w","s","e"}.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageStat

video, t0, t1, fps, words_path, out = sys.argv[1:7]
cols = int(sys.argv[7]) if len(sys.argv) > 7 else 10
t0, t1, fps = float(t0), float(t1), float(fps)

if words_path.endswith(".tsv"):
    rows = [l.split("\t") for l in Path(words_path).read_text().splitlines()[1:]]
    words = [(r[1], float(r[2]), float(r[3])) for r in rows]
else:
    words = [(x["w"], float(x["s"]), float(x["e"])) for x in json.load(open(words_path))]


def word_at(t):
    cur = ""
    for w, s, e in words:
        if s <= t:
            cur = w
        else:
            break
    return cur


TW, TH = 108, 192
tmp = Path(tempfile.mkdtemp())
subprocess.run(
    ["ffmpeg", "-v", "error", "-ss", f"{t0}", "-to", f"{t1}", "-i", video,
     "-vf", f"fps={fps},scale={TW}:{TH}", str(tmp / "f_%04d.png")],
    check=True,
)
frames = sorted(tmp.glob("f_*.png"))
font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial.ttf", 13)
LH = 32
n = len(frames)
nrows = (n + cols - 1) // cols
sheet = Image.new("RGB", (cols * (TW + 4), nrows * (TH + LH + 4)), "white")
d = ImageDraw.Draw(sheet)
prev = None
for i, f in enumerate(frames):
    im = Image.open(f).convert("RGB")
    a = im.convert("L")
    jump = prev is not None and ImageStat.Stat(ImageChops.difference(a, prev)).mean[0] > 38
    prev = a
    t = t0 + i / fps
    x = (i % cols) * (TW + 4)
    y = (i // cols) * (TH + LH + 4)
    if jump:
        d.rectangle([x, y, x + TW + 3, y + TH + 3], fill="red")
    sheet.paste(im, (x + 2, y + 2))
    d.text((x + 2, y + TH + 4), f"{t:.1f}s", fill="black", font=font)
    d.text((x + 2, y + TH + 17), word_at(t)[:14], fill="blue", font=font)
sheet.save(out, quality=85)
print(out, n, "frames", sheet.size)
