"""The words heard in a piece of the film, timed from the piece's start, as a words file for the explainer's own
tools (tools/make_event_sheet.py and tools/sound.py read this i, word, start, end table).

usage: python3 -I tools/clipwords.py <first frame> <last frame> <out.tsv>
Reads src/words.json; writes every word that starts inside the piece, its times less the first frame's time.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import ROOT  # noqa: E402

FPS = 30
f0, f1, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
t0, t1 = f0 / FPS, (f1 + 1) / FPS
W = [w for w in json.load(open(os.path.join(ROOT, "src", "words.json"))) if t0 <= w["s"] < t1]
with open(out, "w") as f:
    f.write("i\tword\tstart\tend\n")
    for i, w in enumerate(W):
        f.write(f"{i}\t{w['w']}\t{w['s'] - t0:.3f}\t{min(w['e'], t1) - t0:.3f}\n")
print(f"{out}: {len(W)} words from film {t0:.2f} to {t1:.2f} s")
