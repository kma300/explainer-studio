"""Numbers for a delivered piece's sound, taken from the joined files (after the loudness step).

usage: python3 -I tools/measure.py <with effects .mp4> <voice only .mp4> <first frame>
  <first frame> is the piece's first film frame (the first <from> given to render.sh join); the piece runs as long as
  the shorter of the two files.

Prints: which lines the piece holds whole and which it cuts through; the voice's median level inside words; for each second
the effects alone (the two files' difference, after matching their voice level) against that median, the low part
(30 to 90 Hz) and the bright part (4 to 12 kHz) of the whole against the whole, and the mix's quietest tenth; and how
far the delivered voice is from the take, line by line, for every line with at least 0.7 s inside the piece (it
should equal the line's shift in src/lines.json; the join's limiter adds about 1 ms).
"""
import json
import os
import subprocess
import sys

import numpy as np
from scipy.signal import butter, correlate, sosfilt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import ROOT, settings  # noqa: E402

SR = 48000
FPS = 30


def load(p):
    cmd = ["ffmpeg", "-v", "error", "-i", p, "-vn", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).astype(np.float64)


db = lambda x: 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)  # noqa: E731
mix, vo, take = load(sys.argv[1]), load(sys.argv[2]), load(settings()["take"] + "/take.mp4")
t0 = int(sys.argv[3]) / FPS
n = min(len(mix), len(vo))
mix, vo = mix[:n], vo[:n]
t1 = t0 + n / SR
L = json.load(open(os.path.join(ROOT, "src", "lines.json")))["lines"]
whole = [x["line"] for x in L if x["fs"] >= t0 and x["fe"] <= t1]
cut = [x["line"] for x in L if x["fs"] < t1 and x["fe"] > t0 and x["line"] not in whole]
print(f"piece: film {t0:.2f} to {t1:.2f} s; lines whole {whole[0] if whole else '-'} to {whole[-1] if whole else '-'}; lines it cuts through: {cut if cut else 'none'}")
W = [w for w in json.load(open(os.path.join(ROOT, "src", "words.json"))) if w["s"] >= t0 and w["e"] <= t1]
sl = SR // 100
r = lambda t: int(round((t - t0) * SR))  # noqa: E731  film time to a sample of the piece
inside = np.concatenate([[db(vo[i:i + sl]) for i in range(r(w["s"]), r(w["e"]) - sl, sl)] for w in W])
med = float(np.median(inside))
print(f"The voice inside words, voice-only file: median {med:.1f} dBFS (10 ms slices, {len(W)} words)")
g = np.dot(mix, vo) / np.dot(vo, vo)  # the voice's gain in the mix against the voice-only file
fx = mix - g * vo
print(f"voice in the mix sits {20 * np.log10(g):+.2f} dB against the voice-only file; so inside words it is {med + 20 * np.log10(g):.1f} dBFS")
low = sosfilt(butter(4, [30, 90], btype="band", fs=SR, output="sos"), mix)
hi = sosfilt(butter(4, [4000, 12000], btype="band", fs=SR, output="sos"), mix)
hiv = sosfilt(butter(4, [4000, 12000], btype="band", fs=SR, output="sos"), vo)
secs = range(n // SR)
print("bright part under the whole, the voice alone, by second:", " ".join(f"{db(vo[s * SR:(s + 1) * SR]) - db(hiv[s * SR:(s + 1) * SR]):.1f}" for s in secs))
print("film second | effects alone under the voice median | low part under the whole | bright part under the whole | quietest tenth of the mix under the voice median")
for s in secs:
    a, b = s * SR, (s + 1) * SR
    q = np.percentile([db(mix[i:i + sl]) for i in range(a, b - sl, sl)], 10)
    print(f"  {t0 + s:6.1f}  | {med + 20 * np.log10(g) - db(fx[a:b]):6.1f} dB | {db(mix[a:b]) - db(low[a:b]):6.1f} dB | {db(mix[a:b]) - db(hi[a:b]):6.1f} dB | {med + 20 * np.log10(g) - q:6.1f} dB")
print("voice against the take (lag found by matching the sound, and the lag the timeline gives):")
for x in L:
    a, b = max(x["fs"], t0) + 0.1, min(x["fe"], t1) - 0.1  # the part of the line inside the piece, in film time
    if b - a < 0.5:
        continue
    seg = vo[r(a):r(b)]
    k0 = max(0, int((a - x["shift"] - 0.2) * SR))
    ref = take[k0:k0 + len(seg) + int(0.4 * SR)]
    c = correlate(ref, seg, mode="valid")
    lag = (k0 + int(np.argmax(np.abs(c)))) / SR - a
    part = "" if x["fs"] >= t0 and x["fe"] <= t1 else " (the part inside the piece)"
    print(f"  line {x['line']}{part}: take is {lag * 1000:+.1f} ms from the film; the timeline says {-x['shift'] * 1000:+.1f} ms; off by {abs(lag + x['shift']) * 1000:.1f} ms")
