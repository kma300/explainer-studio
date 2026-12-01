#!/bin/bash
# Final render in chunks (each call stays under 10 minutes), then one join: concat the muted chunks, mix the voice
# and the effects stem from the piece's first frame on (both at volume 1), two-pass loudness normalize to -14 LUFS
# with one linear gain and an oversampled limiter at -2.5 dB (Instagram), mux. Every step takes the Mac's one turn
# first (guard.sh). SCALE=0.5 renders half size (the animatic).
# usage: ./render.sh bundle                          -> out/bundle, the one bundle folder every still and render uses
#        ./render.sh chunk <name> <from> <to>        -> out/<name>_<from>.mp4 (muted, frames from..to)
#        ./render.sh join <name> <from> [<from> ...] -> out/<name>.mp4: the chunks in the order given; the first
#                                                       <from> is the piece's first frame, and the sound under it
#                                                       starts at that frame's time (VOICE_ONLY=1: the voice alone)
set -e; cd "$(dirname "$0")"; cmd=$1; shift
FPS=30
SR=48000
if [ "$cmd" = bundle ]; then
  GUARD_WHAT="bundle" source ./guard.sh
  npx tsc --noEmit; npx remotion bundle src/index.ts --out-dir out/bundle --log=error >/dev/null; echo out/bundle; exit 0
fi
n=$1; shift
if [ "$cmd" = chunk ]; then
  GUARD_WHAT="render $n $1-$2" source ./guard.sh
  s0=$(date +%s)
  npx remotion render out/bundle Film out/${n}_$1.mp4 --frames=$1-$2 --props=props/clean.json --scale=${SCALE:-1} --codec h264 --crf 18 --concurrency=${CONCURRENCY:-1} --muted --log=error
  echo "chunk $1-$2: $(( $(date +%s) - s0 )) s"; exit 0
fi
if [ "$cmd" != join ] || [ $# -lt 1 ]; then sed -n '6,10p' "$0" >&2; exit 2; fi
GUARD_WHAT="join $n $*" source ./guard.sh
: > out/${n}_list.txt; for f in "$@"; do echo "file '${n}_$f.mp4'" >> out/${n}_list.txt; done
ffmpeg -y -v error -f concat -safe 0 -i out/${n}_list.txt -c copy out/${n}.video.mp4
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 out/${n}.video.mp4)
s0=$(( $1 * SR / FPS ))  # the piece's first frame, as a sample of the film's sound (exact: 1600 samples a frame)
a="aresample=$SR,atrim=start_sample=$s0,asetpts=PTS-STARTPTS,aformat=channel_layouts=stereo"
# VOICE_ONLY=1 leaves the effects out (the voice alone), with the same loudness step
if [ -n "$VOICE_ONLY" ]; then
  ffmpeg -y -v error -i public/vo.wav -af "$a" -t $d -c:a pcm_s16le out/${n}.mix.wav
else
  ffmpeg -y -v error -i public/vo.wav -i public/sfx.wav -filter_complex "[0:a]$a[a];[1:a]$a[b];[a][b]amix=inputs=2:normalize=0:duration=longest[m]" -map "[m]" -t $d -c:a pcm_s16le out/${n}.mix.wav
fi
m=$(ffmpeg -hide_banner -nostats -i out/${n}.mix.wav -af loudnorm=I=-14:TP=-2:LRA=11:print_format=json -f null - 2>&1 | sed -n '/^{/,/^}/p')
v() { printf '%s' "$m" | python3 -c "import json,sys; print(json.load(sys.stdin)['$1'])"; }
ffmpeg -y -v error -i out/${n}.video.mp4 -i out/${n}.mix.wav -map 0:v -map 1:a -c:v copy -af "loudnorm=I=-14:TP=-2:LRA=11:measured_I=$(v input_i):measured_TP=$(v input_tp):measured_LRA=$(v input_lra):measured_thresh=$(v input_thresh):offset=$(v target_offset):linear=true,aresample=192000,alimiter=limit=0.75:attack=1:release=50:level=false,aresample=48000" -ar 48000 -c:a aac -b:a 192k out/${n}.mp4
echo out/${n}.mp4
