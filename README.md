# Explainer studio

A method and a set of checks for making short vertical 3D explainer videos with Claude Code: moving 3D built in code (three.js inside Remotion), narrated by you, with short cuts to you on camera.

This repository holds the rules, the planning sheet, the director's page, and the tools. It holds no videos, no music, and no voice: you add your own.

## What is here

- `CLAUDE.md`: the steps from an idea to a delivered film, and the sheet every film is planned on. Claude Code loads it when a session starts in this folder.
- `studio/PROFILE.md`: the rules every film follows (hook, story, words, picture, captions, sound).
- `studio/DIRECTOR.md`: the page a fresh agent reads to turn a script into a storyboard.
- `studio/kit/film-tools/`: the starter for a film's Remotion project: timing to your take, stills, renders, sound effects, and measurements. Its `README.md` has the commands.
- `tools/`: checks on a script and on a rendered film.
- `briefs/`: the briefs a fresh agent gets for the reader check, the director's storyboard, and the study of a reference video.
- `errors-and-patterns.md`: the mistakes log, started with the lessons these rules were learned from.
- `reference/`: where your own reference videos go.
- `RUN-STATE.md`: the run log, empty to start.

## What you add

1. **The animated-video skill.** The films are built through it, and it is not part of this repository. It is in the MIT-licensed skill pack at <https://github.com/goodnight000/cstack>: copy that repository's `skills/animated-video` folder to `.claude/skills/animated-video` here. These files were written against its commit `72c4a9be18c1a7d455ecc3f5a4d4547725970a10`.
2. **Reference videos** you want to learn from, under `reference/` (see `reference/README.md`).
3. **Your take** for each film (you reading the script on camera), and any music.
4. **The caption font**, TikTok Sans, in each film's project (`public/fonts/`).

## What you need

- Claude Code.
- macOS: the render guard reads the Mac's disk, swap, and memory.
- Node.js and Google Chrome (Remotion renders through the installed Chrome).
- ffmpeg and ffprobe.
- whisper-cli with the `ggml-large-v3-turbo.bin` model, for word timings.
- Python 3 with numpy, scipy, and Pillow.

## Start

Open Claude Code in this folder and name an idea. `CLAUDE.md` takes it from there, one step and one OK from you at a time: the topic test, the sheet and the words, a reader check, the director's storyboard, your recording, the first 10 seconds, the whole film, and the last check.

## Make it yours

`studio/PROFILE.md` was written for everyday-science films. "Channel and format" is where you name your own channel and topics. The story, picture, and caption rules are meant to hold for any subject; the banned words and the "Why" lines come from films these rules were learned on.

## Checks

```sh
python3 -I tools/test_check_banned.py
python3 -I tools/test_mute_sheets.py
```

The second needs ffmpeg and Pillow.

## License

MIT. See `LICENSE`.
