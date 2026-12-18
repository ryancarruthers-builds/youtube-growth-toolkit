#!/usr/bin/env python3
"""YouTube captions for the final cut, from a Whisper word-timestamp transcript of the FINAL video's audio
(transcribe the export, not the raw take, so the timings match).

Captions are at most 2 lines x 42 characters and 6 seconds, and break at sentence ends and at pauses over 0.7 s.
Whisper misspells brand and product names; fix them with a replacements file, one per line:
    Acme docs => AcmeDocs
    chat GPT => ChatGPT
Matching is case-insensitive and works across word boundaries, and the word timings stay exact.

usage: make_srt.py final.json out.srt [replacements.txt]"""
import json, re, sys

src, out_path = sys.argv[1], sys.argv[2]
words = [[w["word"].strip(), w["start"], w["end"]] for s in json.load(open(src))["segments"]
         for w in s.get("words", []) if w["word"].strip()]

key = lambda t: re.sub(r"[^a-z0-9']", "", t.lower())
if len(sys.argv) > 3:
    for line in open(sys.argv[3]):
        if "=>" not in line:
            continue
        wrong, right = (x.strip() for x in line.split("=>", 1))
        pat = [key(x) for x in wrong.split()]
        k = 0
        while k < len(words):
            if [key(w[0]) for w in words[k:k + len(pat)]] == pat:
                tail = re.sub(r"^.*?([.,?!:;]*)$", r"\1", words[k + len(pat) - 1][0])
                words[k:k + len(pat)] = [[right + tail, words[k][1], words[k + len(pat) - 1][2]]]
            k += 1

merged = []  # "one -on -one" -> one-on-one
for w in words:
    if merged and w[0].startswith("-"):
        merged[-1][0] += w[0]; merged[-1][2] = w[2]
    else:
        merged.append(w)
words = merged


def wrap(s, n=42):
    if len(s) <= n:
        return s
    best = None
    for k, c in enumerate(s):
        if c == " " and len(s[:k]) <= n and len(s[k + 1:]) <= n:
            d = abs(k - (len(s) - k - 1))
            if best is None or d < best[0]:
                best = (d, s[:k] + "\n" + s[k + 1:])
    return best[1] if best else None


cues, cur = [], []
for t, a, b in words:
    if cur:
        text = " ".join(x[0] for x in cur) + " " + t
        if wrap(text) is None or (b - cur[0][1]) > 6.0 or a - cur[-1][2] > 0.7:
            cues.append(cur); cur = []
    cur.append([t, a, b])
    if re.search(r"[.?!]$", t) and len(" ".join(x[0] for x in cur)) >= 25:
        cues.append(cur); cur = []
if cur:
    cues.append(cur)

ts = lambda x: f"{int(x // 3600):02d}:{int(x % 3600 // 60):02d}:{int(x % 60):02d},{int(round((x % 1) * 1000)) % 1000:03d}"
blocks = []
for n, c in enumerate(cues):
    a, b = c[0][1], c[-1][2] + 0.15
    if n + 1 < len(cues):
        b = min(b, cues[n + 1][0][1] - 0.02)
    b = max(b, a + 0.8)
    text = " ".join(x[0] for x in c)
    blocks.append(f"{n + 1}\n{ts(a)} --> {ts(b)}\n{wrap(text) or text}\n")
open(out_path, "w").write("\n".join(blocks))
lines = [l for blk in blocks for l in blk.split("\n")[2:] if l]
print(len(cues), "captions; longest line", max(map(len, lines)), "chars ->", out_path)
