"""Regression test for check_banned.py against the real list in studio/PROFILE.md.

2026-11-29: two banned fill-in phrases reached finished films: the Formula 1 film's
"So here's the move that ends up beating the car." (script and take) and magnesium's
"and somehow it just works." (the take only). Both must fail; the lines the profile
allows, which share their words, must pass.

usage: python3 -I test_check_banned.py [path to check_banned.py]
"""
import json
import os
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.abspath(__file__))
tool = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "check_banned.py")

MUST_FAIL = [
    "11. So here's the move that ends up beating the car. This is a helper cell.",
    "You can't build anything smaller and somehow it just works.",
    "And the signal just jumps.",
    "and the helper cell just wraps it",
    "So here’s the move that ends up winning.",
    "That idea sticks.",
]
MUST_PASS = [
    "You just made myelin.",
    "About 90% of the oxygen you use ends up right here.",
    "The signal only gets rebuilt at the gaps, and the signal jumps from gap to gap.",
    "The pumps stop, the crowd drains, and every turbine you have just stops.",
    "You can't build with anything smaller, and somehow it works.",
    "So instead of making it thicker, you wrap it, and that's what beats the car.",
    "You can't build with anything smaller than one atom, and that one atom decides what you keep.",
    "The pumps stop, the protons run out, and every turbine you have stops.",
    "And not just a little faster.",
]


def run(*args):
    return subprocess.run([sys.executable, "-I", tool, *args], capture_output=True, text=True)


failures = []
with tempfile.TemporaryDirectory() as d:
    for k, line in enumerate(MUST_FAIL + MUST_PASS):
        path = os.path.join(d, f"s{k}.txt")
        open(path, "w", encoding="utf-8").write(line + "\n")
        want = 1 if line in MUST_FAIL else 0
        got = run(path).returncode
        if got != want:
            failures.append(f"exit {got}, want {want}: {line}")

    # a take's words.json reports the time of the first banned word
    words = [{"w": w, "s": 10.0 + 0.3 * i, "e": 10.2 + 0.3 * i}
             for i, w in enumerate("You can't build anything smaller and somehow it just works.".split())]
    wpath = os.path.join(d, "words.json")
    json.dump(words, open(wpath, "w", encoding="utf-8"))
    r = run(wpath)
    if r.returncode != 1 or "11.80 s" not in r.stdout:
        failures.append(f"words.json: exit {r.returncode}, output {r.stdout.strip()!r}, want exit 1 at 11.80 s")

    # a profile without the section stops the check loudly
    bare = os.path.join(d, "PROFILE.md")
    open(bare, "w", encoding="utf-8").write("# Profile\n\n## Words\n\n- nothing banned here\n")
    r = run("--profile", bare, os.path.join(d, "s0.txt"))
    if r.returncode != 2:
        failures.append(f"profile without the section: exit {r.returncode}, want 2")

if failures:
    print("FAIL")
    for f in failures:
        print(" ", f)
    sys.exit(1)
print(f"PASS  {len(MUST_FAIL)} banned lines fail, {len(MUST_PASS)} allowed lines pass, words.json timed, missing list exits 2")
