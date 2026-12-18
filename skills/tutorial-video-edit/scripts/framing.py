#!/usr/bin/env python3
"""Face-aware framing for presenter shots cropped from a wide (e.g. 4K) take.

Where the presenter sits changes every shoot, so fixed crop presets cut chins off or leave the face off-centre.
This samples face data and picks a crop per shot so that, through the whole shot including a slow push-in:
chin <= 90% down the frame, top of the head inside the frame, eyes near 40% down, face centred.

1. Sample the presenter track and run facefind on the frames:
     mkdir -p qc/face && ffmpeg -i cut.mp4 -vf fps=4 qc/face/f%05d.png
     ./facefind qc/face/*.png > qc/face.tsv
2. Write shots.json: [{"t": 0.0, "end": 6.2, "kind": "wide"}, {"t": 6.2, "end": 11.0, "kind": "tight"}, ...]
   (cut times on the presenter track, in seconds; change framing at sentence starts)
3. framing.py qc/face.tsv shots.json            -> audit of each shot with its current s/x/y (or the preset)
   framing.py qc/face.tsv shots.json --fix      -> writes the best s/x/y into shots.json, then audits

A crop is s (zoom, 1 = full frame), x, y (crop centre, 0-1 of the source frame). Push-in: the crop ends at
s * PUSH_S and y - PUSH_Y; set both to 1 / 0 if your edit doesn't push in."""
import json, statistics, sys

FPS_S = 4.0                     # facefind sample rate
PUSH_S, PUSH_Y = 1.055, 0.01
CHIN_MAX, HEAD_MIN, EYE_AT, CENTRE_X = 0.90, 0.0, 0.40, 0.50
PRESETS = {"wide": dict(s=1.333, x=0.5, y=0.375), "center": dict(s=1.5, x=0.5, y=0.333),
           "tight": dict(s=2.0, x=0.5, y=0.28), "full": dict(s=1.0, x=0.5, y=0.5)}
BASE_S = {"wide": 1.15, "center": 1.3, "tight": 1.5, "full": 1.0}


def load_faces(path):
    out = {}
    for line in open(path):
        p = line.rstrip("\n").split("\t")
        if len(p) < 8:
            continue
        n = int("".join(c for c in p[0] if c.isdigit()))
        x, y, w, h, chin, eye, cx = map(float, p[1:8])
        out[(n - 1) / FPS_S] = dict(top=y - 0.30 * h, chin=chin, eye=eye, cx=cx)  # hair ~30% of the face box above it
    return out


def stats(faces, a, b):
    fs = [f for t, f in faces.items() if a <= t < b]
    if not fs:
        return None
    q = lambda k, p: sorted(f[k] for f in fs)[min(len(fs) - 1, int(p * len(fs)))]
    return dict(chin=q("chin", 0.95), top=q("top", 0.05), eye=statistics.median(f["eye"] for f in fs),
                cx=statistics.median(f["cx"] for f in fs))


def place(f, s, x, y):
    """Where the face lands on screen at the start and at the end of the push-in."""
    res = []
    for ss, yy in ((s, y), (s * PUSH_S, y - PUSH_Y)):
        w = 1 / ss
        left, top = min(max(x - w / 2, 0), 1 - w), min(max(yy - w / 2, 0), 1 - w)
        res.append(dict(chin=(f["chin"] - top) / w, head=(f["top"] - top) / w, eye=(f["eye"] - top) / w,
                        cx=(f["cx"] - left) / w))
    return res


def best_frame(f, kind):
    s0, best, s = BASE_S.get(kind, 1.3), None, BASE_S.get(kind, 1.3)
    while s >= 1.0 - 1e-9:
        w = 1 / s
        x = min(max(f["cx"], w / 2), 1 - w / 2)
        for k in range(201):
            y = w / 2 + (1 - w) * k / 200
            p0, p1 = place(f, s, x, y)
            chin, head = max(p0["chin"], p1["chin"]), min(p0["head"], p1["head"])
            pen = max(0, chin - CHIN_MAX) * 50 + max(0, HEAD_MIN - head) * 20
            score = pen + abs((p0["eye"] + p1["eye"]) / 2 - EYE_AT) + abs(p0["cx"] - CENTRE_X) + (s0 - s) * 0.5
            if best is None or score < best[0]:
                best = (score, round(s, 3), round(x, 4), round(y, 4), pen)
        if best[4] == 0 and best[1] == round(s, 3):
            break
        s -= 0.05
    return dict(s=best[1], x=best[2], y=best[3])


def main():
    faces, shots_path = load_faces(sys.argv[1]), sys.argv[2]
    shots = json.load(open(shots_path))
    if "--fix" in sys.argv:
        for sh in shots:
            f = stats(faces, sh["t"], sh["end"])
            if f:
                sh.update(best_frame(f, sh.get("kind", "center")))
        json.dump(shots, open(shots_path, "w"), indent=1)
    bad = 0
    print(f"{'from':>7s} {'to':>7s} {'kind':7s} {'s':>5s} {'x':>6s} {'y':>6s} {'chin':>5s} {'head':>5s} {'face x':>6s}  issues")
    for sh in shots:
        f = stats(faces, sh["t"], sh["end"])
        if not f:
            print(f"{sh['t']:7.2f} {sh['end']:7.2f} {sh.get('kind', ''):7s}  no face found")
            continue
        fr = dict(PRESETS.get(sh.get("kind"), PRESETS["center"]), **{k: sh[k] for k in ("s", "x", "y") if k in sh})
        p0, p1 = place(f, fr["s"], fr["x"], fr["y"])
        chin, head = max(p0["chin"], p1["chin"]), min(p0["head"], p1["head"])
        off = max(abs(p0["cx"] - CENTRE_X), abs(p1["cx"] - CENTRE_X))
        issues = ([f"chin {chin:.0%}"] if chin > CHIN_MAX + 0.02 else []) + \
                 ([f"head cut {head:+.0%}"] if head < HEAD_MIN - 0.02 else []) + ([f"off-centre {off:.0%}"] if off > 0.05 else [])
        bad += bool(issues)
        print(f"{sh['t']:7.2f} {sh['end']:7.2f} {sh.get('kind', ''):7s} {fr['s']:5.2f} {fr['x']:6.3f} {fr['y']:6.3f} "
              f"{chin:5.0%} {head:+5.0%} {p0['cx']:6.0%}  {', '.join(issues)}")
    print(f"{bad} of {len(shots)} shots have a framing problem")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
