"""Transcript stats from a whisper-cli -ojf -ml 1 -sow words.json: text, WPM, sentence length, FK grade, you-share."""
import json, re, sys

def syllables(w):
    w = re.sub(r"[^a-z]", "", w.lower())
    if not w:
        return 0
    groups = re.findall(r"[aeiouy]+", w)
    n = len(groups)
    if w.endswith("e") and not w.endswith(("le", "ee")) and n > 1:
        n -= 1
    return max(n, 1)

def fk(words, sents):
    if not words or not sents:
        return float("nan")
    syl = sum(syllables(w) for w in words)
    return 0.39 * (len(words) / sents) + 11.8 * (syl / len(words)) - 15.59

def main(path, out_txt):
    data = json.load(open(path, encoding="utf-8"))
    segs = data["transcription"]
    words = []
    for s in segs:
        t = s["text"].strip()
        if not t or t.startswith("["):
            continue
        words.append((s["offsets"]["from"] / 1000.0, s["offsets"]["to"] / 1000.0, t))
    text = re.sub(r"\s+", " ", " ".join(w for _, _, w in words)).strip()
    open(out_txt, "w", encoding="utf-8").write(text + "\n")
    toks = [w for _, _, w in words]
    sent_count = max(1, len(re.findall(r"[.!?](\s|$)", text)))
    span = words[-1][1] - words[0][0]
    you = sum(1 for w in toks if re.sub(r"[^a-z']", "", w.lower()) in {"you", "your", "you're", "yours", "yourself"})
    print(f"words={len(toks)} span_s={span:.1f} wpm={len(toks) / span * 60:.0f} sentences={sent_count} "
          f"words_per_sentence={len(toks) / sent_count:.1f} fk_grade={fk(toks, sent_count):.1f} "
          f"you_share={you / len(toks):.3f} ({you})")
    # FK per 15 s window
    win = []
    t0 = words[0][0]
    while t0 < words[-1][1]:
        ws = [w for a, _, w in words if t0 <= a < t0 + 15]
        if ws:
            chunk = " ".join(ws)
            sc = max(1, len(re.findall(r"[.!?](\s|$)", chunk)))
            win.append(f"{int(t0)}s:{fk(ws, sc):.1f}")
        t0 += 15
    print("fk_by_15s " + " ".join(win))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
