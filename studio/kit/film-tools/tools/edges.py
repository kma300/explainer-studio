"""How loud the take is around each line's start and end, in 10 ms slices, so a join can be judged without ears: is
the voice already down at a line's end, and not yet up at its start? Also the take's first 60 ms, for film.json
"lead1" (how much of the take before whisper's first word time the first word's own sound needs).

usage: python3 -I tools/edges.py [first_line last_line]     (every line of the take by default)
Reads the take named in film.json. Prints dBFS (rms of both channels) per 10 ms slice from 100 ms before to 100 ms
after each edge; the bar is at whisper's time.
"""
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import settings  # noqa: E402

take = settings()["take"]
rows = [r.split("\t") for r in open(f"{take}/lines.tsv").read().strip().split("\n")[1:]]
lo, hi = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (1, len(rows))
SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{take}/take.mp4", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2).mean(axis=1)
n = SR // 100
db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-9)  # noqa: E731
env = np.array([db(a[i:i + n]) for i in range(0, len(a) - n, n)])
sp = np.concatenate([env[int(float(r[1]) * 100):int(float(r[2]) * 100)] for r in rows])
print(f"{len(rows)} lines; speech median {np.median(sp):.1f} dBFS, quietest tenth of the whole take {np.percentile(env, 10):.1f} dBFS, first 60 ms {env[:6].round(0)}")
for r in rows:
    ln, ts, te = int(r[0]), float(r[1]), float(r[2])
    if not lo <= ln <= hi:
        continue
    for name, t in (("start", ts), ("end", te)):
        k = int(round(t * 100))
        s = env[max(k - 10, 0):k + 10]
        print(f"line {ln:2d} {name:5s} {t:7.2f}: " + " ".join(f"{v:4.0f}" for v in s[:min(10, k)]) + " | " + " ".join(f"{v:4.0f}" for v in s[min(10, k):]))
