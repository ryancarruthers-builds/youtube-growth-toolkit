#!/usr/bin/env python3
"""Cut talking-head footage into one presenter track from a keep-list of transcript ranges.

The keep-list is written by hand (or by Claude) from the Whisper word timings: for every line to keep, the start of its
first word, the end of its last word and the start of the word after it. The script then does the fiddly parts:
  - pads each edge against the audio's RMS decay/onset instead of Whisper's word times (words ring 0.2-0.4 s past
    the timestamp, and Whisper's next-word time can be early)
  - shortens any pause inside a line longer than MAX_GAP to a short beat
  - caps the silence across every join (tail of A + head of B) at JOIN_SILENCE
  - inserts silent black GAP beats where the visuals need room (a fast-forward, an answer appearing)
  - adds 20 ms audio fades at every boundary so joins don't click

Config (JSON):
{
  "fps": 30, "gain_db": 3.0,
  "sources": {"front": {"video": "footage/take.mp4", "transcript": "_edit/transcripts/take.json"}},
  "keep": [
    {"start": 23.64, "end": 33.46, "next": 37.88, "what": "hook"},
    {"start": 340.60, "end": 341.62, "next": 344.26, "what": "second take", "source": "front", "mode": "hard"},
    {"gap": 3.0, "what": "silent beat: build fast-forwarded"}
  ]
}
mode: "hard"  = start exactly at `start` (no onset padding; use after a dropped false start)
      "whole" = don't split on Whisper word gaps (Whisper missed words inside); tighten by RMS only
      "whole+hard" = both
The transcript is Whisper JSON with word timestamps (mlx_whisper / openai-whisper --word-timestamps True).

usage: edl.py config.json                 dry run: prints the map, writes edl_map.json next to the config
       edl.py config.json out.mp4         also renders the cut"""
import array, json, math, os, subprocess, sys, tempfile, wave

MAX_GAP, KEEP_GAP = 0.30, 0.12      # pauses inside a line longer than MAX_GAP become KEEP_GAP
JOIN_SILENCE = 0.30                 # most silence allowed across any cut
SPEECH = -48                        # dB on the 10 ms envelope: words sit around -35..-20, room tone around -60
FADE = 0.02

cfg_path = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else None
cfg = json.load(open(cfg_path))
FPS, GAIN = cfg.get("fps", 30), cfg.get("gain_db", 0.0)
SOURCES = cfg["sources"]
SRC_INDEX = {k: i for i, k in enumerate(SOURCES)}
default_src = next(iter(SOURCES))


def probe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                        "-of", "json", video], capture_output=True, text=True, check=True)
    s = json.loads(r.stdout)["streams"][0]
    return s["width"], s["height"]


def envelope(video):
    """10 ms RMS envelope in dBFS of the source's audio (mono, 48 kHz)."""
    with tempfile.NamedTemporaryFile(suffix=".wav") as tmp:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "48000", "-c:a", "pcm_s16le",
                        tmp.name], check=True)
        w = wave.open(tmp.name)
        rate = w.getframerate()
        pcm = array.array("h", w.readframes(w.getnframes()))
    hop = rate // 100
    return [20 * math.log10(max(1, math.sqrt(sum(x * x for x in pcm[i:i + hop]) / hop)) / 32768)
            for i in range(0, len(pcm) - hop, hop)]


ENVS = {k: envelope(v["video"]) for k, v in SOURCES.items()}
WORDS = {k: [(w["start"], w["end"]) for sg in json.load(open(v["transcript"]))["segments"] for w in sg.get("words", [])]
         for k, v in SOURCES.items()}
WORD_ENDS = {k: sorted(e for _, e in v) for k, v in WORDS.items()}
env, floor, cur = None, None, None


def use(src):
    global env, floor, cur
    env, cur = ENVS[src], src
    # room tone = median of the non-speech frames (digital silence would drag a low percentile far too low)
    quiet = sorted(e for e in env if -70 < e < -45)
    floor = quiet[len(quiet) // 2] if quiet else -60


loud = lambda i: i < len(env) and env[i] > SPEECH


def pad_end(t, nxt):
    """Forward from the last word's end until the audio has decayed to room tone (capped)."""
    cap = min(t + 0.30, (t + nxt) / 2)
    i = int(t * 100)
    while i < int(cap * 100) and not all(e < floor + 6 for e in env[i:i + 8]):
        i += 1
    return min(cap, i / 100 + 0.05)


def pad_start(t):
    """Back to the onset, but never into the previous word (its Whisper end + 40 ms)."""
    prev = [e for e in WORD_ENDS[cur] if e <= t - 0.01]
    lo = (prev[-1] + 0.04) if prev else 0
    i = int(t * 100)
    while i > int((t - 0.3) * 100) and env[i - 1] > floor + 6:
        i -= 1
    return max(lo, i / 100 - 0.06)


def split_words(a, b, src):
    """Cut pauses between words (Whisper gaps > MAX_GAP) down to a short beat; edges follow the RMS."""
    ws = [w for w in WORDS[src] if w[0] >= a - 0.05 and w[1] <= b + 0.3]
    out, start = [], a
    for (s0, e0), (s1, _) in zip(ws, ws[1:]):
        if s1 - e0 > MAX_GAP and s0 >= a - 0.05:
            end = min(pad_end(e0, s1), e0 + 0.22)
            out.append((start, end))
            start = max(end + 0.02, s1 - 0.06)
    out.append((start, b))
    return out


def split_gaps(a, b):
    """Shorten silent runs > MAX_GAP inside [a, b] to KEEP_GAP, centred on the gap."""
    pieces, start, i, n = [], a, int(a * 100), int(b * 100)
    while i < n:
        if not loud(i):
            j = i
            while j < n and not loud(j):
                j += 1
            if (j - i) / 100 > MAX_GAP and i > int(a * 100) and j < n:
                pieces.append((start, i / 100 + KEEP_GAP / 2))
                start = j / 100 - KEEP_GAP / 2
            i = j
        else:
            i += 1
    pieces.append((start, b))
    return pieces


segs = []
for row in cfg["keep"]:
    if "gap" in row:
        segs.append((0, round(row["gap"] * FPS), row.get("what", ""), "gap"))
        continue
    a, b, n = row["start"], row["end"], row["next"]
    src, mode = row.get("source", default_src), row.get("mode", "")
    hard, whole = "hard" in mode, "whole" in mode
    use(src)
    a0 = a if hard else pad_start(a)
    ranges = [(a0, pad_end(b, n))] if whole else split_words(a0, pad_end(b, n), src)
    k = 0
    for wa, wb in ranges:
        for pa, pb in split_gaps(wa, wb):
            segs.append((round(pa * FPS), round(pb * FPS), row.get("what", "") if k == 0 else "  ↳ (pause tightened)", src))
            k += 1


def last_loud(src, a, b):
    use(src); i = int(b * 100)
    while i > int(a * 100) and not loud(i):
        i -= 1
    return i / 100


def first_loud(src, a, b):
    use(src); i = int(a * 100)
    while i < int(b * 100) and not loud(i):
        i += 1
    return i / 100


for i in range(len(segs) - 1):
    fa, fb, w, sa = segs[i]
    ga, gb, w2, sb = segs[i + 1]
    if "gap" in (sa, sb):
        continue
    tail_end = last_loud(sa, fa / FPS, fb / FPS) + 0.24     # keep the decay after the last loud frame
    head_start = first_loud(sb, ga / FPS, gb / FPS) - 0.12  # soft onsets ('w', 's') sit under the threshold
    tail, head = max(0, fb / FPS - tail_end), max(0, head_start - ga / FPS)
    excess = tail + head - JOIN_SILENCE
    if excess > 0:
        cut_tail = min(tail, excess * tail / (tail + head))
        cut_head = min(head, excess - cut_tail)
        segs[i] = (fa, fb - round(cut_tail * FPS), w, sa)
        segs[i + 1] = (ga + round(cut_head * FPS), gb, w2, sb)

W, H = probe(SOURCES[default_src]["video"])
parts, labels, rows, t = [], "", [], 0
for i, (fa, fb, what, src) in enumerate(segs):
    d = (fb - fa) / FPS
    if src == "gap":
        parts.append(f"color=c=black:s={W}x{H}:r={FPS}:d={d:.4f},format=yuv420p,setsar=1[v{i}]")
        parts.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{d:.4f}[a{i}]")
        rows.append(dict(source="gap", src=[0, d], out=[t, t + fb - fa], what=what))
        print(f"GAP {d:5.2f}s            -> out {t / FPS:7.2f}-{(t + fb - fa) / FPS:7.2f}s  {what}")
    else:
        k = SRC_INDEX[src]
        parts.append(f"[{k}:v]trim=start_frame={fa}:end_frame={fb},setpts=PTS-STARTPTS,scale={W}:{H},setsar=1[v{i}]")
        parts.append(f"[{k}:a]atrim=start={fa / FPS:.6f}:end={fb / FPS:.6f},asetpts=PTS-STARTPTS,aresample=48000,"
                     f"aformat=channel_layouts=stereo,afade=t=in:d={FADE},afade=t=out:st={d - FADE:.4f}:d={FADE}[a{i}]")
        rows.append(dict(source=src, src=[fa / FPS, fb / FPS], out=[t, t + fb - fa], what=what))
        print(f"{src} {fa / FPS:7.2f}-{fb / FPS:7.2f} -> out {t / FPS:7.2f}-{(t + fb - fa) / FPS:7.2f}s  {what}")
    labels += f"[v{i}][a{i}]"
    t += fb - fa

map_path = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), "edl_map.json")
json.dump(dict(fps=FPS, rows=rows), open(map_path, "w"), indent=1)
print(f"{len(segs)} pieces, {t} frames ({t / FPS:.2f}s); map -> {map_path}")

if OUT:
    parts.append(f"{labels}concat=n={len(segs)}:v=1:a=1[v][ac]")
    parts.append(f"[ac]volume={GAIN}dB,alimiter=limit=0.89[a]")
    inputs = [x for v in SOURCES.values() for x in ("-i", v["video"])]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *inputs, "-filter_complex", ";".join(parts),
                    "-map", "[v]", "-map", "[a]", "-r", str(FPS), "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT], check=True)
    print("wrote", OUT)
