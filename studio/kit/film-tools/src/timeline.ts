// The film's own timeline, written by tools/timeline.py: each line's start and end in the take and in
// the film, and each word's time with the script line it belongs to. Sits beside the animated-video
// skill's src/lib.ts, which holds the frame rate.
import { FPS } from "./lib";
import words from "./words.json";
import lines from "./lines.json";

export type LineWord = { w: string; s: number; e: number; line: number };
const LINE_WORDS = words as LineWord[];

export type Line = {
  line: number;
  ts: number;
  te: number;
  fs: number;
  fe: number;
  shift: number;
  gap: number;
  text: string;
};
export const LINES = (lines as { end: number; lines: Line[] }).lines;
// The film's length in frames.
export const TOTAL = Math.round((lines as { end: number }).end * FPS);
export const line = (n: number) => LINES[n - 1];

const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9']/g, "");
// Start (film seconds) of the k-th time `word` is said inside script line `ln`.
export const at = (ln: number, word: string, k = 0): number => {
  const hits = LINE_WORDS.filter((x) => x.line === ln && norm(x.w) === norm(word));
  if (!hits[k]) throw new Error(`"${word}" not said ${k + 1} times in line ${ln}`);
  return hits[k].s;
};
// The same, as a film frame.
export const atF = (ln: number, word: string, k = 0) => at(ln, word, k) * FPS;
