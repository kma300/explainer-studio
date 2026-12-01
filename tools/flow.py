"""How steadily a video's picture changes: when it stops dead and when it hard-cuts.

Usage: python3 -I tools/flow.py <video> <band_top> <band_bottom> [--events]
band_top and band_bottom are fractions of the frame height: the caption band, which is
left out (for example 0.60 0.86 when the captions sit low, 0.08 0.32 when they sit high).
--events also lists each dead stop and each hard cut by its second.

The measure is motion energy: the mean
absolute difference of consecutive 180x320 grey frames on a 0 to 255 scale. Needs
ffmpeg and PIL only: run it with a python3 that has PIL.
"""
import statistics
import subprocess
import sys

from PIL import Image, ImageChops, ImageStat

W, H = 180, 320
STILL = 0.35   # energy under this: nothing in the picture is moving
JUMP = 30.0    # energy over this, on one frame alone: the whole picture was replaced
STOP_S = 0.5   # a dead stop is at least this long


def frame_rate(video):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=r_frame_rate", "-of", "csv=p=0", video],
        check=True, capture_output=True, text=True).stdout.strip().splitlines()[0].strip(",")
    num, den = out.split("/")
    return float(num) / float(den)


def energies(video, top, bottom):
    mask = Image.new("L", (W, H), 255)
    mask.paste(0, (0, int(top * H), W, int(bottom * H)))
    proc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", video, "-vf", f"scale={W}:{H},format=gray",
         "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    size = W * H
    prev = None
    out = []
    while True:
        buf = proc.stdout.read(size)
        if len(buf) < size:
            break
        frame = Image.frombytes("L", (W, H), buf)
        if prev is not None:
            out.append(ImageStat.Stat(ImageChops.difference(frame, prev), mask).mean[0])
        prev = frame
    proc.wait()
    return out


def dead_stops(energy, fps):
    stops, start = [], None
    for i in range(len(energy) + 1):
        still = i < len(energy) and energy[i] < STILL
        if still and start is None:
            start = i
        if not still and start is not None:
            if i - start >= fps * STOP_S:
                stops.append(((start + 1) / fps, i / fps))
            start = None
    return stops


def hard_cuts(energy, fps):
    cuts = []
    for i in range(2, len(energy) - 2):
        around = sorted([energy[i - 2], energy[i - 1], energy[i + 1], energy[i + 2]])
        if energy[i] > JUMP and energy[i] > 4 * (around[1] + around[2]) / 2:
            cuts.append((i + 1) / fps)
    return cuts


def main():
    video, top, bottom = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    fps = frame_rate(video)
    energy = energies(video, top, bottom)
    seconds = len(energy) / fps
    stops = dead_stops(energy, fps)
    cuts = hard_cuts(energy, fps)
    still_share = 100 * sum(1 for e in energy if e < STILL) / len(energy)
    longest = max((b - a for a, b in stops), default=0.0)
    print(f"{seconds:.1f} s at {fps:.0f} fps | median energy {statistics.median(energy):.2f} | "
          f"dead still {still_share:.1f}% of the time | dead stops: {len(stops)} "
          f"({len(stops) / seconds * 60:.1f} a minute), longest {longest:.2f} s | "
          f"hard cuts: {len(cuts)} ({len(cuts) / seconds * 60:.1f} a minute)")
    if "--events" in sys.argv:
        print("dead stops:", ", ".join(f"{a:.1f} to {b:.1f}" for a, b in stops) or "none")
        print("hard cuts at:", ", ".join(f"{t:.1f}" for t in cuts) or "none")


if __name__ == "__main__":
    main()
