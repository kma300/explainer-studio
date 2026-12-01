"""Regression test for mute_sheets.py tile order.

2026-11-14: frames past f99 (videos over 49.5 s) were sorted as text, so sheet 1 of a 64 s
video showed t = 0.0 to 4.5 s and then t = 49.5 to 54.0 s. Each sheet must cover one
contiguous 10 s run, in order.

usage: python3 -I test_mute_sheets.py [path to mute_sheets.py]
"""
import os
import re
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
tool = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "mute_sheets.py")

with tempfile.TemporaryDirectory() as d:
    video = os.path.join(d, "t64.mp4")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    "testsrc=duration=64:size=270x480:rate=10", "-pix_fmt", "yuv420p", video], check=True)
    out = subprocess.run([sys.executable, "-I", tool, video, os.path.join(d, "o")],
                         check=True, capture_output=True, text=True).stdout
    got = [(float(a), float(b)) for a, b in re.findall(r"\(t = ([\d.]+) to ([\d.]+) s\)", out)]
    want = [(10.0 * k, min(10.0 * k + 9.5, 63.5)) for k in range(7)]
    if got != want:
        print(f"FAIL: sheet ranges {got}, want {want}")
        sys.exit(1)
    print(f"PASS: {len(got)} sheets, each one contiguous 10 s run in order")
