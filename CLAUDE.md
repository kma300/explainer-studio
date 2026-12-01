# 3D explainer videos

Short vertical explainer videos: moving 3D built in code (three.js inside Remotion, through the animated-video skill), voiced by the creator, with short cuts to the creator on camera. The creator starts a session by naming an idea. This file and the files it points to are enough to start; do not re-research what is written here.

The goal: make these videos on any theme, broken down so each one can be prepared cheaply and then built by agents, with every film building on what the last one taught.

## Start of every session (before your first reply)

1. Read `studio/PROFILE.md`. It holds the locked rules (hook, journey, story spine, captions, presenter shots, loop, human parts, sources) and is the single source for them.
2. Read the newest entries at the end of `errors-and-patterns.md` (the mistakes log).
3. Run `git log --oneline -10`, and read "RESUME HERE" at the top of `RUN-STATE.md` in case work is in flight.
4. Before writing any words: read the reference transcripts and the last script the creator recorded (paths under "Where things live").

If this chat was started outside this folder, this file did not auto-load: do steps 1 to 4 by hand before the first reply.

## When the creator brings an idea (one OK from the creator per step)

Built in one session per film, in three.js inside Remotion. One builder owns the film's world and its camera; a helper agent makes only a separate part (a 3D model, the sound) and hands it over, and no agent builds a shot. Every script gets two checks before the creator records, each by a fresh agent on the strongest model you have, at its highest effort: the reader and the director. When the creator asks for a review agent, it runs the same way.

1. **Topic test.** Answer the three questions in PROFILE.md ("Before writing anything: test the topic") and show the creator. They OK the topic and the promise.
2. **Sheet and words.** Read PROFILE.md and the reference pages (`reference/<id>/NOTES.md`). Fill the sheet, including what is on screen for every line, then write the words. Show the creator the main idea first, then the sheet and the words together as text. A line with nothing to show is rewritten or cut. The creator OKs them.
3. **Reader check.** A fresh agent sees only the words and reads them as someone who has never studied the subject. It marks every spot where it gets lost, every line that does not lead to the next, and any words repeated from our other films. The film's session fixes those lines, with a comparison where one is needed. The creator OKs the words. The brief to copy is `briefs/reader.md`.
4. **Director.** A fresh agent reads `studio/DIRECTOR.md` (the director's profile, built from the study of the reference videos), `studio/PROFILE.md`, and the film's sheet, then plans the film as one world with one camera path and writes the storyboard line by line: what is on screen for each phrase, how the camera gets there, what changes on which word, and the gap after each line. It first shows the creator its three decisions (what the film is about, the world, and the camera's path) and writes the lines after their OK. Before the creator records, it also sends back how the script should change (the wording, and where a gap goes and why); the film's session makes the new script and the creator OKs it. Once a take exists, it works on the words as the creator said them, sets the gaps, and may name a line worth recording again, but does not reword. The creator OKs the storyboard. The brief to copy is `briefs/director.md`.
5. **The creator records**, line by line. Before the take, the film's session gives them the words as a plain text file, `films/<film>/take/script-v<N>.txt`: the numbered lines only, one to a paragraph with a blank line between, and nothing else, so they can paste it into a teleprompter. Word timings come from the take. Before giving them the file, run `python3 -I tools/check_banned.py films/<film>/take/script-v<N>.txt`, and after the take, run it on the film's `src/words.json`. Any FAIL goes to the creator with a rewrite.
6. **First 10 s**, at the final look, with the creator's voice and captions. The creator watches it. Nothing bigger is built before their OK.
7. **The whole film**, rough and half size, then final at 1080x1920 30 fps. The creator watches the rough one first. Anything you can see is under the bar goes to them named as under the bar, never as finished.
8. **Check and deliver.** Watch the final with the sound off: no jump that is not a planned cut, and no stretch where nothing changes, and the picture alone shows what each line says. Web copy (`tools/web_copy.sh`), commit by path, tag `<film>-vN`.

### The sheet

The film, one line each:

- Topic.
- The promise: what the hook says the viewer will get.
- The payoff: the true result at the end, and the one thing it says that the promise could not: the bigger idea, which speaks to the viewer's self-actualization (higher meaning, inner potential, morality, creativity).
- The north star, for this film: the simple thing, the great thing it is built into, and what the viewer is part of.
- The line a viewer repeats to a friend.
- The hook's thing: what anyone can picture at once, and what it clashes with.
- The measure: the number or scale the hook sets (how fast, how exact, how many). A step that changes it says where it now stands on that scale and why that is still not enough, until the payoff, which is read in it.
- The pinned title: five words or fewer.
- The tie to you (line 2), and the viewer's moment it names: what they are doing or holding right now that the promise is about. The home setting shows it.
- The world: the one place the whole film happens in, and the view the camera keeps coming back to.
- The simple thing the explaining starts from.

The steps, one row each, as many as the story needs (PROFILE.md, "One step at a time, from the simplest thing"):

| #   | Step: what is added, or where we go | Why: the problem it fixes, if there is one | Win: a name, a number or an everyday comparison | On screen | The word it lands on | Camera |
| --- | ----------------------------------- | ------------------------------------------ | ----------------------------------------------- | --------- | -------------------- | ------ |

One step is the big "But wait" question in the middle, and its answer finishes the story. The last row is the closing line that pays the first line back and runs into the first frame.

## How the work is split across sessions

- One job per session. State lives in files (`RUN-STATE.md` and each film's folder), so any session can be cleared and picked up again.
- A topics session only picks topics. It ends by writing one topic file per chosen film in `films/<film>/`: the promise, the payoff, the line a viewer repeats, and the checked facts.
- Each film then gets its own session, from the script to delivery, started from its topic file.
- Scripts can run side by side. Builds run one at a time. Until one film has been built this way, one film builds first and the others build after the creator has OK'd its first 10 s.
- Subagents are for short side jobs that report back, such as a fact check or a director review. Anything that needs the creator's OK along the way is a session. No subagents inside subagents.

## Where things live

| What                                                                        | Path                                                                                                                                                                                                                                                        |
| --------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| The rules for every film                                                    | `studio/PROFILE.md`                                                                                                                                                                                                                                         |
| The director's profile                                                      | `studio/DIRECTOR.md`                                                                                                                                                                                                                                        |
| Live run log, "RESUME HERE" on top                                          | `RUN-STATE.md`                                                                                                                                                                                                                                              |
| Videos you study: the file, its words, frames and a page on how it is built | `reference/<id>/` (you add these; see `reference/README.md`)                                                                                                                                                                                                |
| Words to read before writing                                                | `reference/<id>/<id>.transcript.txt`, and the last script the creator recorded, `films/<film>/take/words.json`                                                                                                                                              |
| Each film's working folder                                                  | `films/<film>/`                                                                                                                                                                                                                                             |
| Each film's code and renders                                                | `studio/films/<film>/`                                                                                                                                                                                                                                      |
| The starter for a film's project                                            | `studio/kit/film-tools/` (its `README.md` has the commands)                                                                                                                                                                                                 |
| Shared scripts                                                              | `tools/`: `check_banned.py` (banned words), `script_stats.py` (a take's pace and sentence length), `flow.py` (jumps and freezes), `sound.py` (music bed and hits), `make_event_sheet.py` and `key_strip.py` (frame sheets), `mute_sheets.py`, `web_copy.sh` |
| Briefs for the fresh agents                                                 | `briefs/`: `reader.md` (step 3), `director.md` (step 4), `study-reference.md` (the page on a reference video)                                                                                                                                               |
| Animated-video skill                                                        | `.claude/skills/animated-video/SKILL.md` (you install it; see `README.md`)                                                                                                                                                                                  |
| Mistakes log                                                                | `errors-and-patterns.md`                                                                                                                                                                                                                                    |

## Working with the creator

- Before writing anything into the system (the mistakes log, `studio/PROFILE.md`, this file, skills, standing briefs), tell the creator what you understood from what they said, the exact text and where it goes, and how it stops the same mistake coming back; write only after their yes. This covers the mistakes log too: show the entry, write it after their yes, same session. A film's working files (its run log, its script) are not the system and keep saving as you go.
- The rules are the current files, read as written. Never read an older version of a rule file or old messages to work out what a rule is.
- Save as you go. Each direction the creator gives, in their words, plus every decision, checked fact and the current map and words, goes into `RUN-STATE.md` in the same turn. A rule for every future film goes into PROFILE.md or this file once the creator says yes. Before a pass ends, ask "what would a fresh session not know?" and save it.
- Keep saving, but do not narrate the saving in replies unless a write needs the creator's yes.
- Show a rough storyboard before any build: pictures get a faster reaction than text. Show things small and early.
- Run independent work in parallel.
- Words point at what the creator was just looking at: "storyboard", "show me" or "like before" in the middle of a map discussion means that map and its words as text, not a new image. State the reading in one line before any multi-step build.
- When the creator says "like the reference", "POV" or "interactive", look at the reference video's frames first, then state your reading in one line, then ask.
- Every option is restated in plain words: what the creator does, what they get, the cost. No labels you coined.
- When a new ask displaces a planned item, name what the viewer loses in the same reply.
- One brief file per agent job, pasted verbatim. Times come from `date`.
- Never commit footage, a voice recording, or any render that holds them. Deleting anything needs the creator's yes.

## Setup facts

- Remotion must use the installed Chrome; the kit's `remotion.config.ts` already does.
- Word timings: whisper-cli with a `ggml-large-v3-turbo.bin` model, converted to `src/words.json`.
- If your ffmpeg build has no `drawtext` filter, label frames with Python.
- The tools that read or draw pictures need Pillow: run them with a `python3` that has it.
- Films are built in three.js inside Remotion only.
