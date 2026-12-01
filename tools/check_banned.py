"""Fail a script or a take's words on any banned word or phrase from studio/PROFILE.md.

The list's one home is PROFILE.md, section "Banned words and phrases": every backticked
item in it is banned. Inside an item, `___` and any `<word>` placeholder stand for the
blank: one to three words in the middle of a phrase, one word at its end.

usage: python3 -I check_banned.py [--profile PROFILE.md] FILE [FILE ...]
  FILE is a script (films/<film>/take/script-vN.txt, or any text file) or a take's
  words.json ([{w, s, e}]). Exit 0: no hits. Exit 1: a hit. Exit 2: the list is unreadable.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_PROFILE = os.path.join(HERE, "..", "studio", "PROFILE.md")
SECTION = "### Banned words and phrases"
WORD = r"[\w'-]+"


def normalize(text):
    return text.replace("’", "'").replace("‘", "'")


def load_items(profile):
    lines = open(profile, encoding="utf-8").read().splitlines()
    if SECTION not in lines:
        raise ValueError(f'no "{SECTION}" heading in {profile}')
    body = []
    for line in lines[lines.index(SECTION) + 1:]:
        if line.startswith("#"):
            break
        body.append(line)
    items = re.findall(r"`([^`]+)`", "\n".join(body))
    if not items:
        raise ValueError(f'"{SECTION}" in {profile} has no backticked items')
    return [normalize(i.strip()) for i in items]


def is_blank(token):
    return token == "___" or bool(re.fullmatch(r"<[^<>]+>", token))


def to_pattern(item):
    tokens = item.split()
    parts = []
    for k, tok in enumerate(tokens):
        if is_blank(tok):
            last = k == len(tokens) - 1
            parts.append(WORD if last else rf"(?:{WORD}\s+){{0,2}}{WORD}")
        else:
            parts.append(re.escape(tok))
    return re.compile(r"(?<![\w'])" + r"\s+".join(parts) + r"(?![\w'])", re.IGNORECASE)


def read_units(path):
    """Yield (where, text, word starts): one per line of a text file, or one for a whole
    words.json, whose word starts [(char offset, seconds)] give each hit its time."""
    if path.endswith(".json"):
        words = json.load(open(path, encoding="utf-8"))
        text, starts = "", []
        for w in words:
            if text:
                text += " "
            starts.append((len(text), w.get("s", 0.0)))
            text += normalize(str(w.get("w", "")).strip())
        yield ("words", text, starts)
        return
    for n, line in enumerate(open(path, encoding="utf-8").read().splitlines(), 1):
        numbered = re.match(r"\s*(\d+)\.", line)
        where = f"line {n} (script line {numbered.group(1)})" if numbered else f"line {n}"
        yield (where, normalize(line), None)


def time_at(starts, offset):
    t = starts[0][1] if starts else 0.0
    for pos, s in starts:
        if pos > offset:
            break
        t = s
    return t


def check(path, patterns):
    hits = []
    for where, text, starts in read_units(path):
        for item, pat in patterns:
            for m in pat.finditer(text):
                at = f"{time_at(starts, m.start()):.2f} s" if starts is not None else where
                hits.append((at, item, m.group(0)))
    return hits


def main(argv):
    profile = DEFAULT_PROFILE
    if len(argv) > 1 and argv[0] == "--profile":
        profile, argv = argv[1], argv[2:]
    if not argv:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    try:
        patterns = [(i, to_pattern(i)) for i in load_items(profile)]
    except (OSError, ValueError) as e:
        print(f"CANNOT READ THE LIST: {e}", file=sys.stderr)
        return 2
    failed = False
    for path in argv:
        hits = check(path, patterns)
        if hits:
            failed = True
            for at, item, said in hits:
                print(f"FAIL  {path}  {at}: \"{said}\" is banned ({item})")
        else:
            print(f"PASS  {path}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
