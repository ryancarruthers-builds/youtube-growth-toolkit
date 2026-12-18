#!/usr/bin/env python3
"""Find when text is on screen in a screen recording (OCR every `step` seconds between a and b).
Use it to locate a UI state to cut to, the exact freeze time for a spotlight, or anything private that must not show
(an email address, another customer's name, an inbox).

usage: find_text.py <video> <a> <b> <step> "text" ["text2" ...]
Prints, per sampled time, which texts were found and the OCR line + box (x y w h, 0-1, origin top-left).
Needs the compiled ocrall tool next to this script (see SKILL.md)."""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

OCR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ocrall")
video, (a, b, step), texts = sys.argv[1], map(float, sys.argv[2:5]), sys.argv[5:]
tmp = tempfile.mkdtemp(prefix="find-text-")


def one(t):
    png = os.path.join(tmp, f"f{int(round(t * 100))}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", png], check=True)
    rows = [l.split("\t") for l in subprocess.run([OCR, png], capture_output=True, text=True).stdout.splitlines()]
    return t, [(x, r) for x in texts for r in rows if len(r) > 5 and x.lower() in r[5].lower()]


ts, t = [], a
while t <= b + 1e-6:
    ts.append(round(t, 2)); t += step
with ThreadPoolExecutor(8) as ex:
    for t, hits in ex.map(one, ts):
        print(f"{t:8.2f}  " + " | ".join(f"{x}: {r[5][:60]} @ {' '.join(r[1:5])}" for x, r in hits))
