#!/bin/bash
# Web copy for the share page: 720 wide, 2-pass H.264 sized to the clip's real duration so the file stays
# under the target (default 14.5 MB, below the 15 MB per-file publish limit). Usage: web_copy.sh in.mp4 out.mp4 [target_bytes]
set -euo pipefail
IN="$1"; OUT="$2"; TARGET="${3:-14500000}"
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
VK=$(python3 -c "import sys; d=float(sys.argv[1]); print(int($TARGET*8/d/1000*0.97) - 160)" "$DUR")
LOG=$(mktemp -d)/pass
echo "duration ${DUR}s -> video ${VK}k + audio 160k"
ffmpeg -v error -y -i "$IN" -vf scale=720:-2 -c:v libx264 -preset slow -b:v "${VK}k" -pass 1 -passlogfile "$LOG" -an -f mp4 /dev/null
ffmpeg -v error -y -i "$IN" -vf scale=720:-2 -c:v libx264 -preset slow -b:v "${VK}k" -pass 2 -passlogfile "$LOG" -c:a aac -b:a 160k -movflags +faststart "$OUT"
SIZE=$(stat -f '%z' "$OUT"); echo "out ${SIZE} bytes"
[ "$SIZE" -lt "$TARGET" ] || { echo "OVER TARGET"; exit 1; }
