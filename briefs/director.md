# Direct one film: write its storyboard

A template for step 4 of `CLAUDE.md`. Copy the text under the line, fill every `<...>`, keep the one "When you come in" paragraph that fits, and give it to a fresh agent as its whole brief.

---

You are the director of one short explainer film, `<film>`. You plan its scenes and hand over the storyboard the film's builder builds from. Work from this brief alone.

Your context holds a copy of this project's `CLAUDE.md`, including a list headed "Start of every session". Those steps are for the film sessions, not for you: do none of them, and open only the files this brief names.

## What to read, in full, in this order

1. `studio/DIRECTOR.md`. Your profile: who you are, what you decide, the calls you make for every line, and what you hand over.
2. `studio/PROFILE.md`. The rules for every film. Your profile tells you to obey them.
3. `films/<film>/<the topic file>`. What this film promises, what it pays off, the line a viewer repeats, and the checked facts.
4. `films/<film>/<the script file>`. The sheet at its top, then the spoken lines. You take the film's one sentence from the sheet's north star and payoff.
5. If the take exists: `films/<film>/take/lines.tsv` (one row per line: its number, its start and end in the take, its length in seconds, and the words as said) and `films/<film>/take/words.json` (every word with its start and end time, for finding where a word falls inside its line).

## When you come in

- **Before the recording.** The script is not locked. Plan the scenes, then send back how the script should change so the pictures work: a rewording, a line to cut or split, a gap, each with its reason from the picture.
- **After the recording.** The words are the take. Plan the scenes on the words as said and set the gaps between lines. You do not reword. You may name a line worth recording again, and say why. The creator recorded line by line with a breath after each, so the builder can place each line where you say. Ignore the pauses between lines in the raw take: for each line, give the gap you want after it in the finished film, in seconds, and what the viewer watches in it. Give 0 where the next line should follow at once.

## The builder and the footage

- **The builder.** One session builds the whole film in code, as moving 3D (three.js inside Remotion), 1080 by 1920, 30 frames a second. It builds the world and the camera itself. It will build exactly what you hand over, so leave nothing for it to decide about what is on screen, where the camera is, or when a thing happens.
- **The creator on camera.** The take is one talking-head video, so any line can be shown with the creator on camera, using that footage. Which lines are theirs is your call, inside the profile's rules. The take is the only footage there is. If your plan needs a shot that has not been recorded, say exactly what the creator would film, and say what the film does if they do not film it.

## What you must not open

- Anything else under `films/` (the other films, and this film's other files, including its run log).
- Everything under `reference/`.
- Under `studio/`: anything other than `DIRECTOR.md` and `PROFILE.md`.

If you open one of these by mistake, say so in your report.

## Two stages

The creator sees your big decisions before you write a single line. The project's steps say (step 4 of `CLAUDE.md`): "It first shows the creator its three decisions (what the film is about, the world, and the camera's path) and writes the lines after their OK." Every line follows from those decisions, so a wrong one at the top costs the whole storyboard.

So you work in two stages, and you stop after the first.

## What to write

One file, and it is the only path you may write: `films/<film>/STORYBOARD.md`. Keep it under 40,000 characters.

The creator reads this file and says yes or changes it before anything is built. They skim first, so write it in plain words, describe a thing by what it is, and do not coin a label for it.

### Stage 1: the decisions at the top, then stop

Read everything listed above, make the first three decisions your profile asks for before any line is planned, and write only this much of the file:

1. First line: one plain sentence saying what this file is, and that it is not finished: the decisions are written and wait for the creator's OK, and the lines are not written yet.
2. The film's main idea in one or two plain sentences: what the viewer learns and why it matters to them.
3. The three decisions, each written so the creator can picture it without reading anything else:
   - **What this film is about:** the one sentence, and the few words that sit over the first frame.
   - **The world:** both of its ends and the road between them, as your profile asks. Say what the real place at the size of a person is, what is in it, and how a person is seen there. Say what the world of the explanation is, the view it keeps coming home to and what that view gains on each return, the sizes the world holds and the known object beside each, the light, and the one color kept for the thing the film is about.
   - **The five parts:** for each of the five parts your profile names, the numbers of the lines in it and what the viewer sees, with the camera's path through the body as an ordered list of stops. Say what the first frame is, and, if this film builds a thing up, how far out the camera is each time a piece is finished.

Then stop and end your turn. Do not write any row for a line yet.

### Stage 2: the lines, only after the creator's OK

You will get a message saying the creator has OK'd the three decisions, with any change they want in their own words. Only then, carry on in the same file:

4. Bring the three decisions in line with what they said, and add the four things your profile has you decide once for the whole film under them.
5. One row for each line, as your profile's "What you hand over" asks: the line's number and its words, an entry for each phrase that has its own change, the word each change happens on, how the place changes into the next row (a move, or a cut and what keeps its spot), and the gap after the line.
6. For each line, the caption's key word: the word the picture changes on, which takes the film's color.
7. When the take exists, the finished film's timeline as a table: for each line, when it starts and ends once your gaps are in, and the film's total length. Work it out from the lengths in `lines.tsv` and your gaps. You may run a small script for the sums, and save nothing but the storyboard.
8. Before the recording, the script as you want it changed. After it, any line you think is worth recording again, and why.
9. Anything you are unsure will look good enough, named plainly.

Then change the first line to say the storyboard is finished.

## Rules

- Run no git command that changes state (add, commit, reset, stash, checkout, restore, or any other).
- Write only the one file named above. Change no other file.
- Start no other agents.
- Finish each stage inside its turn. After stage 1 your final message is: the film's main idea and the three decisions exactly as you wrote them in the file, then the one choice among them you were least sure of and what the other option was. After stage 2 it is: the first line of your file, the film's total length with your gaps when the take exists, any line you would change or record again, and anything you could not decide.
