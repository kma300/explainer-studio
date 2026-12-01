# Study: how one reference video is made

A template for writing a reference video's `NOTES.md`. Copy the text under the line, fill every `<...>`, and give it to a fresh agent as its whole brief.

---

You are studying one short explainer video so that the films here can be directed the way it is made. Work from this brief alone.

Your context holds a copy of this project's `CLAUDE.md`, including a list headed "Start of every session". Those steps are for the film sessions, not for you: do none of them, and open only the files this brief names.

Run every command from the repository's root.

## The lens

Read `studio/DIRECTOR.md` first, in full. It names what a director decides before planning a frame and the calls a director makes for every line. Your study answers one question from the pictures and the words: how does this video make each of those decisions and each of those calls?

Treat every statement in that profile as a claim to check against the frames, not as a finding.

## What you study

One folder, `reference/<id>/`. In it you may open only these files:

- `<id>.transcript.txt`: the words.
- `<id>.words.tsv`: one row per word with its start and end time in seconds (i, word, start, end).
- `<id>.mp4`: the video, only through the frame tools below.

To see the video, pull frames:

- A stretch of the video at any frame rate, each frame labeled with its time and the word being said: `python3 -I tools/make_event_sheet.py VIDEO START END FPS WORDS.tsv OUT.jpg [COLS]`. Its frames are small.
- Five frames around one moment: `python3 -I tools/key_strip.py VIDEO T OUT.png [--span 0.4] [--n 5]`.
- One frame at a larger size: `ffmpeg -v error -y -ss T -i VIDEO -frames:v 1 -vf scale=540:960 OUT.png`.

Run the two tools with a `python3` that has Pillow. Save every image you make under `reference/<id>/frames/`.

About the word times: when a video has captions burned into the picture, the times in the words file can run a few tenths of a second off the word appearing in the caption. Use the file's times to find a place, and when the exact word matters, read it off the caption in the frame.

## What you must not open

- Every other folder under `reference/`.
- Everything under `films/`, and `RUN-STATE.md`.

The reason: the study has to come from the pictures and the words alone. If you open one of these by mistake, say so in your report.

## What to write

Two paths, and they are the only ones you may write: the file `reference/<id>/NOTES.md`, and images under `reference/<id>/frames/`.

Save the file as you go, part by part. If your context is ever compacted, reread your own file before going on.

Write what you learned as decisions and their reasons, not counts. Two rules for using reference videos apply to everything you write (`studio/PROFILE.md`, "How to use these rules"): "Take the principle from a reference video, never its exact counts, pacing, wording or look." and "A number is a rough eyeball. Never shape a script or a shot to hit a number."

Every claim about the video names the time and the words said. A claim you could not see in a frame is marked as a guess. Use plain words: describe a thing by what it is, and do not coin a label for it.

The file, in this order:

1. First line: one plain sentence saying what this file is and whether the study is finished.
2. What the video is about, in one sentence (the feeling the viewer leaves with), and what on screen tells you so.
3. The world: the place or places it happens in, the scale, the light, and any view the camera comes back to. If the video leaves its world, say on which words and what the viewer sees during the change.
4. The journey: the path the camera takes from the first frame to the last, as an ordered list of stops with the time and the words said at each, and why you think it goes in that order. Say how the last frame relates to the first.
5. Line by line, as a table: the words (one row per sentence, or per run of sentences when the picture stays on one thing), the time, what is on screen, how the camera got there from the row before, what changes and on which word, what it sets up for later or pays off from earlier, and where the eye is at the end of the row.
6. How this video makes each of the profile's decisions and each of its calls: the decision, the reason it works here, and the moments it rests on. Say where the video breaks its own habit and what that costs or buys it.
7. The profile against this video: every statement the profile makes about how a film like this is made, with your verdict (this video does it, does it partly, or does not) and the moments that show it.
8. What the profile has no call for: anything this video shows a director deciding that the profile does not name.
9. What you could not tell from the frames.

## Rules

- Run no git command that changes state (add, commit, reset, stash, checkout, restore, or any other).
- Write only the paths named above. Change no other file.
- Start no other agents.
- Run every command as a foreground call and wait for it. No background jobs.
- Finish inside your turn. Your final message is the first line of your file and anything you could not finish.
