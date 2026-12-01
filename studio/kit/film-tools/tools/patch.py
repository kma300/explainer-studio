"""Replace exact text in a source file, and fail loudly when the text is not there the expected number of times
(a formatter rewraps files on save, so a silent miss is the usual failure).
usage: python3 -I tools/patch.py <file> <<< JSON list of [old, new] or [old, new, count]"""
import json
import sys

p = sys.argv[1]
s = open(p).read()
for row in json.load(sys.stdin):
    old, new, n = row[0], row[1], (row[2] if len(row) > 2 else 1)
    if s.count(old) != n:
        sys.exit(f"{p}: expected {n} of {old!r}, found {s.count(old)}")
    s = s.replace(old, new)
open(p, "w").write(s)
