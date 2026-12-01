# Reader check: the words of one film

A template for step 3 of `CLAUDE.md`. Copy the text under the line, fill every `<...>`, and give it to a fresh agent as its whole brief.

---

You are a fresh reader for the script of one short video. The session that wrote the script will fix the lines you mark, and the creator then reads the fixed words. Work from this brief alone.

Your context holds a copy of this project's `CLAUDE.md`, including a list headed "Start of every session". Those steps are for the film sessions, not for you: do none of them, and open only the files this brief names.

## The job

The project's steps say it this way (step 3 of `CLAUDE.md`):

"A fresh agent sees only the words and reads them as someone who has never studied the subject. It marks every spot where it gets lost, every line that does not lead to the next, and any words repeated from our other films."

The film is a short vertical video. A viewer hears these lines once, in order, at speaking pace, and cannot go back. The finished film has pictures, which you are not shown: mark a spot where the words lose you even if a picture might help.

## What to read, in this order

1. `films/<film>/<the words file>`. It holds the film's <number> spoken lines, numbered, and nothing else. The last line is left unfinished on purpose: the film loops, and line 1 finishes it. Read the lines straight through, once, as that viewer, and write passes 1 and 2 below before you open any other file.
2. Only after passes 1 and 2 are written, for pass 3: the spoken lines of our other films, in `<the files that hold them>`. Where a file also holds planning tables and notes, read only the lines that are meant to be spoken.

Open no other file. In particular, open nothing else in `films/<film>/`, and not `studio/PROFILE.md`, `CLAUDE.md`, or anything in `reference/`: the writer's notes say what each line is meant to do, and a viewer never has them.

## What to write

One file, and it is the only path you may write: `films/<film>/READER-v<version>.md`.

- First line: one plain sentence saying what this file is and whether the check is finished.
- Pass 1, where you got lost. For each spot: the line number, the exact words quoted from the file, and what you could not follow at that moment, said the way the viewer would say it.
- Pass 2, lines that do not lead to the next. For each: the two line numbers, the last words of the first and the first words of the second quoted, and what is missing between them.
- Pass 3, words repeated from our other films. Each phrase or stand-out word that this film's spoken lines share with another film's spoken lines, quoted, with its line number in each file and the file's name. Wording that a viewer who watched every film would notice as the same counts. The small words every sentence needs do not.
- Last: the number of marks in each pass.

Mark only. Do not rewrite a line, and do not suggest a fix or a comparison: the writing session does that. If a pass has no marks, say so in one line.

## Rules

- Run no git command that changes state (add, commit, reset, stash, checkout, restore, or any other).
- Write only the one file named above. Change no other file.
- Start no other agents.
- Finish inside your turn: your final message is the first line of your file and the three counts.
