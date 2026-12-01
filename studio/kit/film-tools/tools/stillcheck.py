"""Catch a run of broken frames in a render: compare stills rendered on their own with the same frames of the video.

usage: python3 -I tools/stillcheck.py <video> <its first film frame> <still.png> [<still.png> ...]
Each still's film frame is read from its name, out/st/<name>_<frame>.png (as stills.sh writes it). Render the stills
with the same props and scale as the video (for a chunk: PROPS="$(cat props/clean.json)"), at frames spread through
the piece; a still renders one frame in its own page, so it does not share a broken capture with the video.

Both pictures are cut to 270 by 480 gray; prints the mean difference per frame (0 to 255) and flags any over LIMIT.
tools/badframes.py finds a single frame (or every other frame) that jumps away and back; it cannot see a run of
broken frames (the run's two ends look like cuts). This check sees a run if a still falls inside it: with stills every
N frames, any run longer than N frames holds one.
"""
import re
import subprocess
import sys

import numpy as np
from PIL import Image

LIMIT = 8.0  # mean gray difference; compression alone gives about 1 (README.md, "Broken frames")
W, H = 270, 480
video, first, stills = sys.argv[1], int(sys.argv[2]), sys.argv[3:]


def frame(n):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", f"select='eq(n,{n})',scale={W}:{H},format=gray", "-fps_mode", "passthrough",
                          "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    if len(raw) != W * H:
        sys.exit(f"{video} has no frame {n}")
    return np.frombuffer(raw, np.uint8).reshape(H, W).astype(np.float64)


bad = []
for p in stills:
    m = re.search(r"_(\d+)\.png$", p)
    if not m:
        sys.exit(f"{p}: name must end in _<frame>.png")
    fr = int(m.group(1))
    s = np.asarray(Image.open(p).convert("L").resize((W, H), Image.BILINEAR), dtype=np.float64)
    d = float(np.abs(s - frame(fr - first)).mean())
    print(f"frame {fr}: mean difference {d:5.1f}" + ("  <- not the same picture" if d > LIMIT else ""))
    if d > LIMIT:
        bad.append(fr)
print(f"{len(stills)} stills; frames whose video picture is not the still: {bad if bad else 'none'}")
sys.exit(1 if bad else 0)
