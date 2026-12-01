#!/bin/bash
# Stills from one bundle folder that is reused (out/bundle), and a contact sheet. Takes the Mac's one turn
# (guard.sh) before the type check and holds it until the last still is written.
# usage: ./stills.sh <name> <frame> [<frame> ...]   -> out/st/<name>_<frame>.png and out/st/<name>.jpg
#        NOBUNDLE=1 ./stills.sh ...                  reuse the bundle as it is (no source change since)
#        PROPS='{"maxSamples":8}' ./stills.sh ...    props for the Film composition
#        SCALE=0.5 ./stills.sh ...                   half size
set -e; cd "$(dirname "$0")"; n=$1; shift; mkdir -p out/st
GUARD_WHAT="stills $n $*" source ./guard.sh
P=${PROPS:-'{}'}
if [ -z "$NOBUNDLE" ]; then npx tsc --noEmit; npx remotion bundle src/index.ts --out-dir out/bundle --log=error >/dev/null; fi
for f in "$@"; do
  s0=$(date +%s)
  npx remotion still out/bundle Film out/st/${n}_$f.png --frame=$f --props="$P" --scale=${SCALE:-1} --log=error
  echo "frame $f: $(( $(date +%s) - s0 )) s"
done
"${FILM_PYTHON:-python3}" -I - "$n" "$@" <<'PY'
import sys
from PIL import Image, ImageDraw
n, fs = sys.argv[1], sys.argv[2:]
w, h = 360, 640; cols = min(len(fs), 6); rows = (len(fs) + cols - 1) // cols
S = Image.new('RGB', (w * cols, h * rows))
for i, f in enumerate(fs):
    m = Image.open(f'out/st/{n}_{f}.png').convert('RGB').resize((w, h)); d = ImageDraw.Draw(m); d.text((8, 8), f'f{f} {int(f)/30:.2f}s', fill=(255, 255, 0))
    S.paste(m, ((i % cols) * w, (i // cols) * h))
S.save(f'out/st/{n}.jpg', quality=88)
PY
