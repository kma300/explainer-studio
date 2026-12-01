"""The film's effects stem: every event in out/events.json (src/sound.ts) as a designed, synthetic sound, placed on
its frame and mixed into public/sfx.wav at the film's length. render.sh's join mixes it under the voice.

usage: python3 -I audio/sfx.py        (after tools/dump-sound.mts)

Each event names a function in designed.py, or one of the film's own new sounds, and its settings, as the film's
sound plan gives them. The film's own sounds live in audio/own.py, which the film's builder writes: a dict
NEW = {"name": function} (functions take the event's args and return an (n, 2) or (n,) float array at dsp.SR).
Without own.py only designed.py's sounds are there.

An event's level is set against the voice: its loudest 0.3 s is put film.json "sound_levels"[level] dB under the
median loudness of the voice inside words. The join's loudness step is one gain for the whole mix, so these distances
hold in the delivered file.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))
import numpy as np  # noqa: E402
import designed as d  # noqa: E402
from dsp import SR, put, read, write  # noqa: E402
from film import settings  # noqa: E402

try:
    from own import NEW  # noqa: E402
except ModuleNotFoundError as e:
    if e.name != "own":
        raise
    NEW = {}

FPS = 30
EV = json.load(open(os.path.join(ROOT, "out", "events.json")))
LINES = json.load(open(os.path.join(ROOT, "src", "lines.json")))
WORDS = json.load(open(os.path.join(ROOT, "src", "words.json")))
total = LINES["end"]
UNDER = settings()["sound_levels"]  # dB under the voice's median inside words, by the plan's levels
bad = sorted({e["level"] for e in EV} - set(UNDER))
if bad:
    sys.exit(f"events use levels {bad} that film.json sound_levels does not give")


def loud_part(x):
    """rms of the loudest 0.3 s of a sound (10 ms slices)"""
    m = x.mean(axis=1) if x.ndim == 2 else x
    w = SR // 100
    e = np.array([np.sqrt((m[i:i + w] ** 2).mean()) for i in range(0, max(len(m) - w, 1), w)])
    top = np.sort(e)[-30:]
    return float(np.sqrt((top ** 2).mean()))


vo = read(os.path.join(ROOT, "public", "vo.wav"))
vm = vo.mean(axis=1) if vo.ndim == 2 else vo
w = SR // 100
inside = []
for x in WORDS:
    a, b = int(x["s"] * SR), int(x["e"] * SR)
    inside += [np.sqrt((vm[i:i + w] ** 2).mean()) for i in range(a, b - w, w)]
voice = float(np.median(inside))
buf = np.zeros((int(total * SR) + SR, 2))
for e in EV:
    make = NEW.get(e["make"]) or getattr(d, e["make"])
    x = np.asarray(make(**e.get("args", {})), dtype=np.float64)
    if x.ndim == 1:
        x = np.stack([x, x], axis=1)
    g = voice * 10 ** (-UNDER[e["level"]] / 20) / max(1e-9, loud_part(x))
    put(buf, x * g, e["fr"] / FPS)
    print(f"{e['id']:18s} frame {e['fr']:6.1f}  {e['make']:12s} {e['level']:5s} {len(x) / SR:5.2f} s  loudest 0.3 s at {20 * np.log10(voice * 10 ** (-UNDER[e['level']] / 20)):6.1f} dBFS")
buf = buf[: int(total * SR)]
write(os.path.join(ROOT, "public", "sfx.wav"), buf)
print(f"{len(EV)} events; voice median inside words {20 * np.log10(voice):.1f} dBFS; effects peak {20 * np.log10(np.abs(buf).max() + 1e-12):.1f} dBFS; {total:.2f} s")
