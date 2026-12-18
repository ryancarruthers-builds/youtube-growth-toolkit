#!/usr/bin/env python3
"""Snap an OCR text box out to the edges of the UI element that contains it (chip, button, field).
From the text box, walk outwards along the centre row/column while pixels match the element's inside colour;
the first clear colour change is the element's border. Plain text with no container falls back to padding.
usage (library):  snap(video, t, (x, y, w, h) normalised)  ->  (x, y, w, h) normalised, + 'snapped' flag
CLI:   python3 snap.py <video> <t> <x> <y> <w> <h>"""
import subprocess, sys, json

_cache = {}

def frame(video, t):
    key = (video, t)
    if key not in _cache:
        probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                "stream=width,height", "-of", "json", video], capture_output=True, text=True)
        s = json.loads(probe.stdout)["streams"][0]
        W, H = s["width"], s["height"]
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", video, "-frames:v", "1",
                              "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        _cache[key] = (W, H, raw)
    return _cache[key]

def snap(video, t, box, grow=(0.6, 0.1), tol=6, pad=0.004):
    """Flood-fill the element's background colour from around the text, going round icons/cursors (islands);
    the filled region's bounds are the element. A side that runs into the search window is treated as
    unbounded (plain text on the page) and gets padding instead."""
    W, H, raw = frame(video, t)
    px = lambda x, y: raw[(y * W + x) * 3:(y * W + x) * 3 + 3]
    near = lambda a, b: max(abs(a[i] - b[i]) for i in range(3)) <= tol
    # Region growing on local smoothness: a pixel is passable when nothing in its 3x3 neighbourhood differs from
    # it by more than `tol` (so a border, even 1px anti-aliased, seals the region) and it stays within 45 of the
    # element's fill (gradients and inset shadows pass, a different surface doesn't).
    d3 = lambda a, b: max(abs(a[i] - b[i]) for i in range(3))
    def open_px(x, y):
        c = px(x, y)
        if d3(c, bg) > 45:
            return False
        return all(d3(px(min(W - 1, max(0, x + dx)), min(H - 1, max(0, y + dy))), c) <= tol for dx in (-1, 0, 1) for dy in (-1, 0, 1))
    x0, y0 = int(box[0] * W), int(box[1] * H)
    x1, y1 = int((box[0] + box[2]) * W), int((box[1] + box[3]) * H)
    wx0, wx1 = max(0, x0 - int(grow[0] * W)), min(W - 1, x1 + int(grow[0] * W))
    wy0, wy1 = max(0, y0 - int(grow[1] * H)), min(H - 1, y1 + int(grow[1] * H))
    # background = the most common colour INSIDE the text box (glyphs are thin, so the element's fill dominates)
    # OCR boxes can overhang the element, so only trust the middle band of the box
    my0, my1 = y0 + (y1 - y0) // 3, y1 - (y1 - y0) // 3
    mx0, mx1 = x0 + 4, x1 - 4
    inner = [px(x, y) for x in range(mx0, mx1, 2) for y in range(my0, my1 + 1)]
    counts = {}
    for c in inner:
        q = (c[0] // 6, c[1] // 6, c[2] // 6)
        counts[q] = counts.get(q, 0) + 1
    qbest = max(counts, key=counts.get)
    bg = next(c for c in inner if (c[0] // 6, c[1] // 6, c[2] // 6) == qbest)
    # seed from background pixels inside the text box, then flood outwards
    # one seed: the background pixel nearest the text's centre (OCR boxes can overhang the element's border,
    # so seeding the whole box could start the fill outside it)
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    cand = sorted(((x, y) for x in range(mx0, mx1) for y in range(my0, my1 + 1)), key=lambda p_: (p_[0] - cx) ** 2 + 4 * (p_[1] - cy) ** 2)
    seeds = [next((p_ for p_ in cand if open_px(*p_)), (cx, cy))]
    seen, stack = set(), list(seeds)
    bx0, by0, bx1, by1 = x0, y0, x1, y1
    while stack:
        x, y = stack.pop()
        if (x, y) in seen:
            continue
        seen.add((x, y))
        if x < bx0: bx0 = x
        if x > bx1: bx1 = x
        if y < by0: by0 = y
        if y > by1: by1 = y
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if wx0 <= nx <= wx1 and wy0 <= ny <= wy1 and (nx, ny) not in seen:
                if open_px(nx, ny):
                    stack.append((nx, ny))
    bx0, by0, bx1, by1 = bx0 - 1, by0 - 1, bx1 + 1, by1 + 1  # give back the sealed 1px margin
    p, P = int(pad * W), int(pad * 2.5 * W)
    ok = True
    if bx0 <= wx0: bx0, ok = x0 - P, False
    if bx1 >= wx1: bx1, ok = x1 + P, False
    if by0 <= wy0: by0, ok = y0 - P, False
    if by1 >= wy1: by1, ok = y1 + P, False
    bx0, by0, bx1, by1 = bx0 - p, by0 - p, bx1 + p, by1 + p
    return (bx0 / W, by0 / H, (bx1 - bx0) / W, (by1 - by0) / H), ok

if __name__ == "__main__":
    v, t, *b = sys.argv[1:]
    r, ok = snap(v, float(t), tuple(map(float, b)))
    print(" ".join(f"{x:.4f}" for x in r), "snapped" if ok else "padded")
