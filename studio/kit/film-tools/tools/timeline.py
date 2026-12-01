"""The film's own timeline, made from the creator's take and the storyboard's gaps.

usage: python3 -I tools/timeline.py        (run after the take or film.json's gaps change)

Reads film.json (the take's folder, the gaps, the unbroken pairs, line 1's lead, the lead and tail floors) and the
take's lines.tsv, words.json and take.mp4 (its sound). Writes, in the project folder:
  src/words.json   every word as {w, s, e, line} in the film's time, so cue("phrase") and at(line, word) are film times
  src/lines.json   one row per line: its start and end in the take and in the film, the shift between them, its gap
  public/vo.wav    the voice in the film's time, 48 kHz stereo, exactly as long as the film

Line 1 starts lead1 seconds into the film. Each next line starts where the one before ended plus the gap after it
(film.json "gaps", from the storyboard's table). For an unbroken pair (the creator on camera across the join) the take's own
pause is used instead of the gap, so their picture and voice run on.

The sound, join by join (the pause is the take's own time between the two lines):
- The gap equals the pause (0 and 0 included, and every unbroken pair): the take runs on untouched across the join,
  sample for sample. Lines joined like this are cut out of the take as one piece.
- Otherwise the join is a cut, with a FADE-long fade on each side. Where the pause is at least min_lead + min_tail,
  each side keeps half the pause (at most 0.25 s), or, where the gap is shorter than the pause, half the gap but never
  less than min_tail after the line and min_lead before the next; where the gap is 0 those two overlap and are summed.
  Where the pause is shorter than that, both sides are cut at one point, the quietest 10 ms of the take within
  QUIET_SEARCH of the join, so no sound is heard twice.
- Where a gap is longer than the pause, the take's own room sound fills the rest. The room sound is every stretch of
  the take at least ROOM_MIN long that stays within ROOM_DB of the take's quietest twentieth (10 ms slices), wherever
  it is, joined in the take's order with 10 ms crossfades and looped with a crossfade at each repeat.
Prints how the take's words fall into lines (each line's words must be its text), every join, and the room sound.
"""
import json
import os
import re
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import ROOT, settings  # noqa: E402

S = settings()
take = S["take"]
SR = 48000
FPS = 30
FADE = 0.015  # seconds of fade at every cut
SAME = 0.0005  # a gap within this of the take's pause is the take's pause: the join runs on
QUIET_SEARCH = 0.12  # seconds each side of a join with almost no pause, searched for the quietest point to cut at
ROOM_DB, ROOM_MIN = 4.0, 0.08  # room sound: within ROOM_DB of the take's 5th percentile, for at least ROOM_MIN s

GAP = S["gaps"]
UNBROKEN = {tuple(p) for p in S["unbroken"]}
LEAD1, MIN_LEAD, MIN_TAIL = S["lead1"], S["min_lead"], S["min_tail"]

rows = [r.split("\t") for r in open(f"{take}/lines.tsv").read().strip().split("\n")[1:]]
L = [dict(line=int(r[0]), ts=float(r[1]), te=float(r[2]), text=r[4]) for r in rows]
if len(L) != len(GAP):
    sys.exit(f"film.json has {len(GAP)} gaps and the take has {len(L)} lines")
for p in UNBROKEN:
    if p[1] != p[0] + 1 or not 1 <= p[0] < len(L):
        sys.exit(f"film.json unbroken pair {list(p)} is not two lines in a row")
words = json.load(open(f"{take}/words.json"))

# the film's time of each line
on = []  # on[i]: the join after line i runs on untouched
fs = LEAD1
for i, x in enumerate(L):
    x["fs"] = round(fs, 4)
    x["fe"] = round(fs + (x["te"] - x["ts"]), 4)
    x["shift"] = round(x["fs"] - x["ts"], 4)
    if i + 1 < len(L):
        pause = L[i + 1]["ts"] - x["te"]
        run_on = (x["line"], x["line"] + 1) in UNBROKEN or abs(GAP[i] - pause) < SAME
        gap = pause if run_on else GAP[i]
        on.append(run_on)
        x["gap"] = round(gap, 4)
        fs = x["fe"] + gap
    else:
        x["gap"] = GAP[i]
END = L[-1]["fe"] + L[-1]["gap"]


# words in film time: each word belongs to the line its middle is in (the nearest line if it is in none)
def line_of(w):
    m = (w["s"] + w["e"]) / 2
    inside = [x for x in L if x["ts"] <= m <= x["te"]]
    return inside[-1] if inside else min(L, key=lambda x: max(x["ts"] - m, m - x["te"]))


fw = []
for w in words:
    x = line_of(w)
    fw.append({"w": w["w"], "s": round(w["s"] + x["shift"], 3), "e": round(w["e"] + x["shift"], 3), "line": x["line"]})
norm = lambda s: re.sub(r"[^a-z0-9' ]", "", s.lower().replace("-", " ")).split()  # noqa: E731
wrong = [x["line"] for x in L if norm(" ".join(w["w"] for w in fw if w["line"] == x["line"])) != norm(x["text"])]
os.makedirs(os.path.join(ROOT, "src"), exist_ok=True)
os.makedirs(os.path.join(ROOT, "public"), exist_ok=True)
json.dump(fw, open(os.path.join(ROOT, "src", "words.json"), "w"), indent=0)
json.dump({"end": round(END, 4), "lines": L}, open(os.path.join(ROOT, "src", "lines.json"), "w"), indent=1)

# sound
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{take}/take.mp4", "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2)
n_take = len(a) / SR
sl = SR // 100
mono = a[: len(a) // sl * sl].mean(axis=1)
env = 20 * np.log10(np.sqrt((mono.reshape(-1, sl) ** 2).mean(axis=1)) + 1e-9)  # 10 ms slices


def quietest(t0, t1):
    """the middle of the quietest 10 ms slice of the take between t0 and t1 (seconds), and its level"""
    k0, k1 = max(int(t0 * 100), 0), min(int(np.ceil(t1 * 100)), len(env))
    k = k0 + int(np.argmin(env[k0:k1]))
    return (k + 0.5) / 100, float(env[k])


# where each cut join is cut, in take time: the end of the line before (tA) and the start of the line after (tB)
cuts = {}
for i in range(len(L) - 1):
    if on[i]:
        continue
    x, y = L[i], L[i + 1]
    pause = y["ts"] - x["te"]
    if pause >= MIN_LEAD + MIN_TAIL:
        tail = lead = min(pause / 2, 0.25)
        if x["gap"] < pause:  # a film gap shorter than the take's pause shortens both halves
            tail = min(tail, max(x["gap"] / 2, MIN_TAIL))
            lead = min(lead, max(x["gap"] / 2, MIN_LEAD))
        cuts[i] = (x["te"] + tail, y["ts"] - lead, None)
    else:
        c, level = quietest(x["te"] - QUIET_SEARCH, y["ts"] + QUIET_SEARCH)
        cuts[i] = (c, c, level)

# pieces: runs of lines joined on, each cut out of the take whole: (take start, take end, film start)
seg = []
i = 0
while i < len(L):
    j = i
    while j + 1 < len(L) and on[j]:
        j += 1
    t0 = cuts[i - 1][1] if i else L[0]["ts"] - min(L[0]["ts"], LEAD1)
    t1 = cuts[j][0] if j + 1 < len(L) else L[j]["te"] + min(max(n_take - L[j]["te"], 0), 0.25)
    seg.append((t0, t1, L[i]["fs"] - (L[i]["ts"] - t0), i, j))
    i = j + 1

# room sound: the quiet stretches of the whole take
thr = float(np.percentile(env, 5)) + ROOM_DB
q = np.concatenate([[False], env <= thr, [False]])
edges = np.flatnonzero(np.diff(q.astype(int)))
stretches = [(k0 + 1, k1 - 1) for k0, k1 in zip(edges[::2], edges[1::2]) if k1 - k0 >= int(round(ROOM_MIN * 100))]  # 10 ms off each end
xf = int(0.01 * SR)
ramp = np.linspace(0, 1, xf, dtype=np.float32)[:, None]


def join(x, y):
    return np.concatenate([x[:-xf], x[-xf:] * (1 - ramp) + y[:xf] * ramp, y[xf:]])


bed = a[stretches[0][0] * sl : stretches[0][1] * sl].copy()
for k0, k1 in stretches[1:]:
    bed = join(bed, a[k0 * sl : k1 * sl])
n_film = int(np.ceil(END * SR))
n_out = n_film + SR // 3  # room for the last line's fade before the file is cut to the film's length
room = bed
while len(room) < n_out:
    room = join(room, bed)
room = room[:n_out]
room_rms = float(np.sqrt((bed ** 2).mean()))

out = np.zeros((n_out, 2), np.float32)
cover = np.zeros(n_out, np.float32)
nf = int(FADE * SR)
for t0, t1, f0, _, _ in seg:
    s = a[int(round(t0 * SR)) : int(round(t1 * SR))]
    w = np.ones(len(s), np.float32)
    n0 = min(nf, int(LEAD1 * SR) // 2) if f0 <= 0 else nf  # the film's first cut has only lead1 to fade in
    w[:n0] = np.linspace(0, 1, n0)
    w[-nf:] = np.linspace(1, 0, nf)
    k = max(int(round(f0 * SR)), 0)
    s, w = s[: n_out - k], w[: n_out - k]
    out[k : k + len(s)] += s * w[:, None]
    cover[k : k + len(s)] += w
cover = np.clip(cover, 0, 1)
out += room * (1 - cover)[:, None]
pcm = (np.clip(out[:n_film], -1, 1) * 32767).astype("<i2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", os.path.join(ROOT, "public", "vo.wav")],
               input=pcm.tobytes(), check=True)

print(f"film end {END:.3f} s = {int(round(END * FPS))} frames (take {n_take:.3f} s); voice file {n_film / SR:.3f} s")
print(f"room sound: {len(stretches)} quiet stretches, {len(bed) / SR:.2f} s in all, at or under {thr:.1f} dBFS, rms {20 * np.log10(room_rms + 1e-12):.1f} dBFS")
print(f"words: {len(fw)}; lines whose words are not their text: {wrong if wrong else 'none'}")
for i, x in enumerate(L):
    print(f"line {x['line']:2d}: take {x['ts']:7.2f}-{x['te']:7.2f}  film {x['fs']:7.2f}-{x['fe']:7.2f}  gap {x['gap']:.2f}  frames {int(round(x['fs'] * FPS))}-{int(round(x['fe'] * FPS))}", end="")
    if i + 1 == len(L):
        print()
    elif on[i]:
        print("  then runs on")
    else:
        tA, tB, level = cuts[i]
        print(f"  then cut: take to {tA:.3f}, from {tB:.3f}" + (f" (one point, {level:.0f} dBFS)" if level is not None else ""))
if wrong:
    sys.exit("some lines' words are not their text: at(line, word) would miss them")
