"""Find frames of a render that are not a picture of the film: frames whose mean brightness jumps away from both
neighbors and back (one frame, or every other frame), which is what a broken capture looks like.
usage: python3 -I tools/badframes.py <video>"""
import subprocess
import sys

out = subprocess.run(["ffprobe", "-v", "error", "-f", "lavfi", "-i", f"movie={sys.argv[1]},signalstats", "-show_entries", "frame_tags=lavfi.signalstats.YAVG", "-of", "csv=p=0"],
                     capture_output=True, text=True, check=True).stdout
y = [float(v.strip().strip(",")) for v in out.splitlines() if v.strip()]
bad = [i for i in range(1, len(y) - 1) if abs(y[i] - y[i - 1]) > 12 and abs(y[i] - y[i + 1]) > 12 and (y[i] - y[i - 1]) * (y[i] - y[i + 1]) > 0]
print(f"{len(y)} frames; frames that jump away from both neighbors and back: {bad if bad else 'none'}")
