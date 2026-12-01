"""What sits under and between the voice in a video: the bed (music) and any hits.

Usage: python3 -I tools/sound.py <video> <words file> [--hits]
The words file is a reference/<id>/<id>.words.tsv (i, word, start, end) or a
words.json list of {"w","s","e"}. Loudness is measured in 20 ms slices of the mono
track, in dB below full scale. Slices inside a spoken word count as voice; slices at
least 80 ms away from any word count as gaps. --hits lists the loudest moments
inside the gaps, which are sound effects or music accents, never the voice.

Needs ffmpeg only. A model cannot listen to this; it can only measure it.
"""
import array
import json
import math
import statistics
import subprocess
import sys

RATE = 16000
SLICE = 320  # 20 ms
MARGIN = 0.08


def load_words(path):
    if path.endswith(".tsv"):
        rows = [line.split("\t") for line in open(path, encoding="utf-8").read().splitlines()[1:]]
        return [(float(r[2]), float(r[3])) for r in rows]
    return [(float(x["s"]), float(x["e"])) for x in json.load(open(path, encoding="utf-8"))]


def levels(video):
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", video, "-ac", "1", "-ar", str(RATE), "-f", "s16le", "-"],
        check=True, capture_output=True).stdout
    samples = array.array("h")
    samples.frombytes(raw[: len(raw) // 2 * 2])
    out = []
    for i in range(0, len(samples) - SLICE, SLICE):
        chunk = samples[i:i + SLICE]
        rms = math.sqrt(sum(s * s for s in chunk) / SLICE)
        out.append(20 * math.log10(max(rms, 1.0) / 32768.0))
    return out


def main():
    video, words_path = sys.argv[1], sys.argv[2]
    words = load_words(words_path)
    db = levels(video)
    step = SLICE / RATE
    voice, gap, gap_times = [], [], []
    wi = 0
    for i, level in enumerate(db):
        t = i * step
        while wi < len(words) and words[wi][1] < t - MARGIN:
            wi += 1
        near = wi < len(words) and words[wi][0] - MARGIN <= t <= words[wi][1] + MARGIN
        inside = wi < len(words) and words[wi][0] <= t <= words[wi][1]
        if inside:
            voice.append(level)
        elif not near:
            gap.append(level)
            gap_times.append(t)
    total = len(db) * step
    v_med, g_med = statistics.median(voice), statistics.median(gap)
    quiet = sum(1 for g in gap if g < -55) / max(len(gap), 1)
    print(f"{total:.0f} s | voice {v_med:.0f} dB | between words {g_med:.0f} dB, so the bed sits "
          f"{v_med - g_med:.0f} dB under the voice | gaps are {100 * len(gap) * step / total:.0f}% of the "
          f"time | {100 * quiet:.0f}% of the gap time is near silent")
    if "--hits" in sys.argv:
        loud = sorted(zip(gap, gap_times), reverse=True)
        picked = []
        for level, t in loud:
            if level < g_med + 8:
                break
            if all(abs(t - p) > 0.4 for _, p in picked):
                picked.append((level, t))
            if len(picked) == 14:
                break
        picked.sort(key=lambda x: x[1])
        print("loudest moments between words (s: dB over the bed): " +
              ", ".join(f"{t:.1f}: +{level - g_med:.0f}" for level, t in picked))


if __name__ == "__main__":
    main()
