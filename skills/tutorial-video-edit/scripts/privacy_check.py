#!/usr/bin/env python3
"""Check that no frame of the edit shows a part of a recording that must never be on screen.

While reviewing the raw recordings, note every range that shows something private: an email address, an inbox,
another customer's name, a signed URL, a password field. Put them in private.json:
  {"screen.mp4": {"sign-in form with email": [1061.6, 1072.0], "other customers' list": [461.0, 495.0]}}

Then list every piece of a recording the edit uses, in used.json (source times; a fast-forward is one range):
  [{"name": "step 1", "source": "screen.mp4", "src": [280.0, 292.5]}, ...]

usage: privacy_check.py private.json used.json        exits 1 and lists each overlap if anything private is used.
Blurring or cropping a range makes it safe: then take it out of private.json and note the fix next to the blur."""
import json, sys

private, used = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
hits = 0
for u in used:
    a, b = u["src"]
    for label, (x, y) in private.get(u["source"], {}).items():
        if a < y and b > x:
            hits += 1
            print(f"{u['name']:24s} uses {u['source']} {max(a, x):.2f}-{min(b, y):.2f}s: {label}")
print("privacy check:", "CLEAN" if not hits else f"{hits} problems")
sys.exit(1 if hits else 0)
