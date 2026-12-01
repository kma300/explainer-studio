"""The creator's on-camera frames for the film, cut from the take and timed to the film.

usage: python3 -I tools/presenter_frames.py [<last film frame>]

Reads src/presenter.json, src/lines.json and src/words.json, and the take named in film.json, and writes
public/presenter/<film frame>.jpg, the take's whole frame, for every film frame the footage is on screen. A block starts on
the frame its first word starts in and ends before its closing word; inside it the take runs in step with the film
(film time minus the line's shift), so their lips are only ever seen saying the words that are heard. A block must sit
inside lines that run on (film.json "unbroken", or a gap equal to the take's pause), or the picture and the voice
part. Frames past <last film frame> are not written. Prints each block's film frames and the take times they come from.
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from film import ROOT, settings  # noqa: E402

take = settings()["take"] + "/take.mp4"
last = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 9
K = json.load(open(os.path.join(ROOT, "src", "presenter.json")))
L = json.load(open(os.path.join(ROOT, "src", "lines.json")))["lines"]
W = json.load(open(os.path.join(ROOT, "src", "words.json")))
FPS = 30
norm = lambda s: "".join(c for c in s.lower() if c.isalnum() or c == "'")  # noqa: E731


def word(ln, w):
    hits = [x for x in W if x["line"] == ln and norm(x["w"]) == norm(w)]
    if not hits:
        sys.exit(f"src/presenter.json: '{w}' is not said in line {ln}")
    return hits[0]


out = os.path.join(ROOT, "public", "presenter")
os.makedirs(out, exist_ok=True)
for b in K["blocks"]:
    f0 = round(word(b["from"]["line"], b["from"]["word"])["s"] * FPS)
    f1 = min(round(word(b["to"]["line"], b["to"]["word"])["s"] * FPS) - 1, last)
    if f1 < f0:
        continue
    shifts = {L[x["line"] - 1]["shift"] for x in W if f0 <= x["s"] * FPS <= f1}  # the lines of the words heard under the block
    if len(shifts) > 1:
        print(f"warning: block {b['from']} to {b['to']} crosses a cut join (shifts {sorted(shifts)}): the lips and voice part after it", file=sys.stderr)
    shift = L[b["from"]["line"] - 1]["shift"]
    n0 = round((f0 / FPS - shift) * FPS)  # the take's frame for film frame f0 (the take is 30 frames a second)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", take, "-vf", f"select='between(n,{n0},{n0 + f1 - f0})'", "-fps_mode", "passthrough", "-q:v", "2",
                    "-start_number", str(f0), os.path.join(out, "%d.jpg")], check=True)
    print(f"block {b['from']['line']} {b['from']['word']} to {b['to']['line']} {b['to']['word']}: film frames {f0}-{f1} from take frames {n0}-{n0 + f1 - f0} "
          f"(take {n0 / FPS:.3f}-{(n0 + f1 - f0) / FPS:.3f} s; film time minus shift = {f0 / FPS - shift:.3f} s, off by {abs(n0 / FPS - (f0 / FPS - shift)) * 1000:.0f} ms)")
