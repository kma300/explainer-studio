"""Mute-test frames: extract 2 fps frames from a muted, caption-free render and tile them into
timestamped contact sheets (10 s per sheet) for a fresh judge.

usage: python3 -I mute_sheets.py <mute.mp4> <outdir>
writes: <outdir>/frames/fNN.png (fNN = frame NN at 2 fps, f01 is t = 0.0 s), <outdir>/mute_sheet_K.jpg
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont

video, out = sys.argv[1], sys.argv[2]
frames = os.path.join(out, "frames")
os.makedirs(frames, exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", "fps=2,scale=270:480",
                os.path.join(frames, "f%02d.png")], check=True)
names = sorted((f for f in os.listdir(frames) if f.endswith(".png")), key=lambda f: int(f[1:-4]))
try:
    font = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 22)
except OSError:
    font = ImageFont.load_default()

per_sheet, cols, w, h = 20, 5, 270, 480
for k in range(0, len(names), per_sheet):
    chunk = names[k:k + per_sheet]
    rows = (len(chunk) + cols - 1) // cols
    img = Image.new("RGB", (cols * w, rows * (h + 30)), "black")
    d = ImageDraw.Draw(img)
    for i, n in enumerate(chunk):
        x, y = (i % cols) * w, (i // cols) * (h + 30)
        img.paste(Image.open(os.path.join(frames, n)), (x, y + 30))
        idx = int(n[1:-4]) - 1
        d.text((x + 6, y + 4), f"t = {idx * 0.5:.1f} s", fill="white", font=font)
    path = os.path.join(out, f"mute_sheet_{k // per_sheet + 1}.jpg")
    img.save(path, quality=88)
    print(f"{path} (t = {(int(chunk[0][1:-4]) - 1) * 0.5:.1f} to {(int(chunk[-1][1:-4]) - 1) * 0.5:.1f} s)")
