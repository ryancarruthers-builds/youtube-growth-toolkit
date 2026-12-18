#!/usr/bin/env python3
"""Audio-only check of an EDL, without rendering video: rebuild the voice from edl_map.json, transcribe it, and print
the words around every join with a ‖ at the cut. Read every line: a clipped word, a doubled word or a dangling
"so" shows up here long before you'd spot it in a render.

usage: check_joins.py config.json            (run edl.py config.json first, so edl_map.json is current)
Needs mlx_whisper (Apple silicon) or `whisper` on PATH."""
import json, os, shutil, subprocess, sys, tempfile

cfg_path = sys.argv[1]
cfg = json.load(open(cfg_path))
here = os.path.dirname(os.path.abspath(cfg_path))
m = json.load(open(os.path.join(here, "edl_map.json")))
FPS, rows = m["fps"], m["rows"]
SRC = list(cfg["sources"])
out_dir = tempfile.mkdtemp(prefix="joins-")
wav = os.path.join(out_dir, "edl_audio.wav")

inputs = [x for v in cfg["sources"].values() for x in ("-i", v["video"])]
f, lab = [], ""
for i, r in enumerate(rows):
    d = (r["out"][1] - r["out"][0]) / FPS
    if r["source"] == "gap":
        f.append(f"anullsrc=r=48000:cl=mono,atrim=0:{d:.4f}[a{i}]")
    else:
        a = r["src"][0]
        f.append(f"[{SRC.index(r['source'])}:a]atrim={a:.4f}:{a + d:.4f},asetpts=PTS-STARTPTS,aresample=48000,"
                 f"aformat=channel_layouts=mono,afade=t=in:d=0.02,afade=t=out:st={d - 0.02:.4f}:d=0.02[a{i}]")
    lab += f"[a{i}]"
f.append(f"{lab}concat=n={len(rows)}:v=0:a=1[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(f), "-map", "[o]",
                "-ar", "16000", "-ac", "1", wav], check=True)

if shutil.which("mlx_whisper"):
    cmd = ["mlx_whisper", wav, "--model", "mlx-community/whisper-large-v3-turbo"]
else:
    cmd = ["whisper", wav, "--model", "large-v3-turbo"]
subprocess.run(cmd + ["--language", "en", "--word-timestamps", "True", "--condition-on-previous-text", "False",
                      "--output-format", "json", "--output-dir", out_dir], capture_output=True, check=True)
words = [w for s in json.load(open(os.path.join(out_dir, "edl_audio.json")))["segments"] for w in s.get("words", [])]

for r in rows[1:]:
    t = r["out"][0] / FPS
    near = [w for w in words if t - 2.0 <= w["start"] <= t + 2.0]
    txt = " ".join((("‖ " if w["start"] >= t and (j == 0 or near[j - 1]["start"] < t) else "") + w["word"].strip())
                   for j, w in enumerate(near))
    print(f"{t:7.2f}  {txt}")
