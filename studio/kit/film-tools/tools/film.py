"""The film's settings: film.json at the project's root, filled in by the film's builder (README.md, "film.json").
Every tool reads its film's numbers and paths from here; no tool holds one.

As a script it prints one field, for the shell scripts:  python3 -I tools/film.py log
Paths in film.json may be absolute or relative to the project folder; settings() gives them absolute.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NEED = ("take", "log", "gaps", "unbroken", "lead1", "min_lead", "min_tail", "sound_levels")


def settings():
    p = os.path.join(ROOT, "film.json")
    if not os.path.exists(p):
        sys.exit(f"no {p}: copy film.example.json to film.json and fill it in (README.md, 'film.json')")
    s = json.load(open(p))
    missing = [k for k in NEED if k not in s]
    if missing:
        sys.exit(f"{p} has no {', '.join(missing)} (README.md, 'film.json')")
    for k in ("take", "log"):
        s[k] = os.path.normpath(os.path.join(ROOT, s[k]))
    return s


if __name__ == "__main__":
    print(settings()[sys.argv[1]])
