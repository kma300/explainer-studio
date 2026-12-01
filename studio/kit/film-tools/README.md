# Film tools: the starter for a film's Remotion project

The tools a new film's project copies to time the film to the creator's take, take turns for stills and renders, render, build the sound effects, and measure. A film's numbers and paths live only in its `film.json`.

Commands run in the film's project folder unless they say "from the repository's root". The scripts are written for macOS.

## Files

- `film.example.json`: the settings file, with example values. Copy it to `film.json` and fill it in.
- `tools/film.py`: reads `film.json` for every tool (`python3 -I tools/film.py log` prints one field).
- `tools/timeline.py`: the film's time from the take and the gaps; writes `src/words.json`, `src/lines.json`, `public/vo.wav`.
- `tools/edges.py`: the take's level round each line's start and end, and its first 60 ms.
- `tools/presenter_frames.py`: the creator's on-camera frames, `public/presenter/<film frame>.jpg`, from `src/presenter.json`.
- `tools/measure.py`: sound numbers for any delivered piece, from its first frame.
- `tools/clipwords.py`: a piece's words timed from its start, for the tools in the repository's `tools/`.
- `tools/badframes.py` and `tools/stillcheck.py`: broken frames (see "Broken frames").
- `tools/patch.py`: replaces exact text, failing loudly if it is not there.
- `tools/dump-sound.mts`: `src/sound.ts`'s `EVENTS` as JSON for `audio/sfx.py`.
- `guard.sh`: the one turn for heavy work on this Mac (see "The turn"), sourced by the next two.
- `stills.sh`: stills.
- `render.sh`: `bundle`; `chunk`, a muted render of a frame range; `join`, the chunks with the sound from the piece's first frame, set to -14 LUFS.
- `audio/sfx.py`: the effects stem `public/sfx.wav`, levels from `film.json`.
- `src/timeline.ts`: the film's length (`TOTAL`), each line's times (`line`), and a word's time inside a line (`at`, `atF`).
- `src/index.ts`: registers `src/Root.tsx`.
- `props/clean.json`: a chunk's props (`maxSamples` 32).
- `package.json`, `package-lock.json`: Remotion 4.0.535, three 0.186.1, React 19, TypeScript 7.0.2. The name is `rename-me`: set your film's in both files.
- `remotion.config.ts`, `tsconfig.json`, `.gitignore`.

## What comes from the animated-video skill

The kit builds on files from the animated-video skill's templates, which are not in this repository. After copying the kit into your project, copy these from `.claude/skills/animated-video/templates/`:

- `remotion-film/src/lib.ts` to `src/lib.ts` (`cue`, `chunk`, `prog`, `pop`, `clamp`, and the frame rate),
- `remotion-film/src/kit/` to `src/kit/`,
- `remotion-film/audio/dsp.py` and `parts/audio/designed.py` to `audio/` (`audio/sfx.py` imports both),
- any part of `parts/src/kit/` your film uses, to `src/kit/`.

Then change three things in `src/lib.ts`, because this kit times the film with `tools/timeline.py` and not with the skill's `align.py`:

- It imports `./vo_env.json`, which `align.py` writes and this kit does not. Remove that import, the `ENV` line that reads it, and `voLevel`.
- Its `TOTAL` is the last word plus 1.2 s. Remove it, and take `TOTAL` from `src/timeline.ts`, which is the film's real length with its gaps.
- Its `ACTS` holds placeholder phrases that `cue` cannot find in your words, so the file throws when it loads. Replace them with your film's, or remove `ACTS`.

## film.json, field by field

Paths may be absolute or relative to the project folder.

- `take`: the take's folder. It holds `take.mp4`; `words.json`, the take's words as `[{w, s, e}]` in the take's time; and `lines.tsv`, a header row and then one tab-separated row per line: the line's number, its start and its end in the take in seconds, a fourth column the tool does not read, and its text.
- `log`: the film's build log; the guard puts the machine's readings on its top before every turn.
- `gaps`: the gap after each line in seconds, one per line of the take, from the storyboard.
- `unbroken`: pairs of lines the creator's on-camera footage runs across; the take's own pause is used instead of the gap, so picture and voice run on. `[]` for none.
- `lead1`: line 1's start in the film, seconds: the bit of the take before whisper's first word time that the first word's sound needs (read it off `tools/edges.py`). Every line is this much later than the storyboard's table.
- `min_lead`, `min_tail`: the least kept before and after a line at a cut. Whisper's times sit inside the sound (in one film the voice rose 10 to 40 ms before a line's start and fell 40 to 60 ms after its end); measure yours with `tools/edges.py`.
- `sound_levels`: dB under the voice's median inside words for each effect level `src/sound.ts` uses.

## How the timing tool joins lines

For each join it compares the gap with the take's own pause there. Equal (0 and 0 included, and every unbroken pair): the take runs on untouched, sample for sample. Otherwise it cuts, with a 15 ms fade each side: where the pause is at least `min_lead + min_tail` it keeps half the pause each side (at most 0.25 s), or half the gap but at least the floors where the gap is shorter; where the pause is shorter, it cuts both sides at the quietest 10 ms within 0.12 s of the join, so no sound is heard twice. Where the gap is longer than the pause, room sound fills it: every stretch of the take of 80 ms or more within 4 dB of its quietest twentieth, anywhere in the take, joined with 10 ms crossfades and looped with a 10 ms crossfade at each repeat. Each word goes to the line its middle is in, and the tool stops if any line's words are not that line's text.

## A new film's builder, in order

1. From the repository's root: `mkdir -p studio/films/<film>/project && rsync -a studio/kit/film-tools/ studio/films/<film>/project/`
2. Copy the skill's files and change `src/lib.ts` ("What comes from the animated-video skill").
3. Set the package name in `package.json` and at the top of `package-lock.json` (two places), then `npm install`.
4. Put the caption font (TikTok Sans) in `public/fonts/`.
5. `cp film.example.json film.json`; set `take`, `log`, `gaps`, `unbroken`.
6. `python3 -I tools/edges.py`; set `lead1`, `min_lead`, `min_tail` from it.
7. `python3 -I tools/timeline.py`. It prints, per join, `runs on` or where it cuts.
8. Write your own `src/Root.tsx` (one composition, id `Film`, `durationInFrames={TOTAL}`, 30 fps, 1080 by 1920: the scripts render `Film`), `src/look.ts`, `src/Film.tsx`, `src/sound.ts` (export `EVENTS`, rows `{id, fr, make, args, level}`), `src/presenter.json`, and your world. Captions follow `studio/PROFILE.md`, "Captions". Your film's new sounds go in `audio/own.py` as `NEW = {"name": function}`.
9. The on-camera frames, then stills, then renders.

`src/presenter.json` lists the stretches where the creator is on screen, each from one word to another: `{"blocks": [{"from": {"line": 2, "word": "your"}, "to": {"line": 3, "word": "now"}}]}`. A block starts on the frame its first word starts in and ends before its closing word.

## Commands, written out whole

Never type the render command's two words together in a shell command of your own: the guard searches every command line on this Mac for them. Run the scripts.

Run the Python tools with a `python3` that has numpy, scipy, and Pillow. `stills.sh` builds its contact sheet with `python3`, or with the one `FILM_PYTHON` names.

- Type check: `npx tsc --noEmit`
- The film's time: `python3 -I tools/timeline.py`
- The take's edges: `python3 -I tools/edges.py` (or `... tools/edges.py 3 5` for lines 3 to 5)
- The on-camera frames: `python3 -I tools/presenter_frames.py 300` (300: the last film frame written; none for all). It warns if a block crosses a cut.
- A still, half size, quick: `SCALE=0.5 PROPS='{"maxSamples":8,"captions":false,"words":false}' ./stills.sh name 0 46 128` writes `out/st/name_<frame>.png` and `out/st/name.jpg`. `NOBUNDLE=1` in front reuses the bundle when no source changed.
- First 10 s: `./render.sh bundle && ./render.sh chunk first 0 299 && ./render.sh join first 0` writes `out/first.mp4`.
- A piece from frame 300: `./render.sh chunk mid 300 599 && ./render.sh join mid 300`; two chunks: `./render.sh join mid 300 600`. The first number after the name is the piece's first frame, and the sound starts there.
- Voice alone: `cp out/mid_300.mp4 out/midvo_300.mp4 && VOICE_ONLY=1 ./render.sh join midvo 300`
- The sound build: `npx esbuild tools/dump-sound.mts --bundle --platform=node --format=esm --loader:.json=json | node --input-type=module > out/events.json && python3 -I audio/sfx.py`
- Sound numbers: `python3 -I tools/measure.py out/mid.mp4 out/midvo.mp4 300` (it names the lines the piece cuts through).
- A piece's words: `python3 -I tools/clipwords.py 300 599 out/words-300.tsv`
- From the repository's root, with PROJ the project folder: frame sheet `python3 -I tools/make_event_sheet.py PROJ/out/mid.mp4 0 10 6 PROJ/out/words-300.tsv OUT.jpg`; bed and hits `python3 -I tools/sound.py PROJ/out/mid.mp4 PROJ/out/words-300.tsv --hits`; dead stops and hard cuts `python3 -I tools/flow.py PROJ/out/mid.mp4 0.66 0.74 --events` (the two numbers are your caption band); key-word strip `python3 -I tools/key_strip.py PROJ/out/mid.mp4 4.53 OUT.png --mask 0.66,0.74` (seconds from the piece's start).
- Broken frames: `python3 -I tools/badframes.py out/mid.mp4`, then `PROPS="$(cat props/clean.json)" ./stills.sh chk 300 330 360 390 420 450 480 510 540 570 && python3 -I tools/stillcheck.py out/mid_300.mp4 300 out/st/chk_*.png`
- Loudness: `ffmpeg -hide_banner -nostats -i out/mid.mp4 -af ebur128=peak=true -f null -`
- A text replace: `python3 -I tools/patch.py src/Film.tsx <<< '[["old text", "new text"]]'`

## The turn

`stills.sh` and every `render.sh` step source `guard.sh` first, before the type check and the bundle. It takes the one turn for the whole Mac by making the directory `~/.film-tools.turn.lock` (the same path for every project; `FILM_TURN` names another), which either happens or does not, and holds it until the script ends for any reason. The holder writes its process id and start time inside; a waiter that finds it gone clears the turn.

A script that cannot get the turn prints who holds it and waits. Holding the turn, it also waits while a render or still that did not take it is running. After 8 minutes in all it gives up: exit 5 if the turn is still held, exit 3 if the other render is still running. Look at what runs first; never write a wait loop of your own. Exit 4: under 8 GiB free on the data volume; stop and report (deleting files needs the creator's yes). Exit 2: `film.json` missing or wrong.

## Broken frames

`tools/badframes.py` flags a frame whose mean brightness jumps more than 12 away from both neighbors and back: one broken frame, or every other frame. It does not flag a run of broken frames (the run's two ends look like two planned cuts), nor planned cuts. `tools/stillcheck.py` covers runs: render stills on their own at frames spread through a piece, with the chunk's props and scale, and compare each with the same frame of the video; a run longer than their spacing holds one. It flags a mean gray difference over 8 (of 255). In one film, good stills differed from the video by 0.4 to 1.1, and stills inside a planted run of broken frames by 53 to 63; the limit has not yet met a real broken render.

## What was checked in this copy

This copy was made from a working private kit, with names and personal paths taken out and the skill's own files left for you to copy in. Its Python and shell files parse, and `src/timeline.ts` type-checks and runs beside the skill's `lib.ts` once the three changes above are made. No still and no render has been run from this copy.
