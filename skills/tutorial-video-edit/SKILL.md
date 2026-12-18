---
name: tutorial-video-edit
description: Edit a YouTube software tutorial from raw footage in a Loom-style format, with the product full-frame and the presenter in a corner bubble. Starts from a talking-head take, screen recordings and a script. Transcribes locally, cuts the takes with a transcript-based EDL whose edges follow the audio, checks every join by ear (re-transcription), frames the presenter from face data, places spotlights and arrows from OCR, checks nothing private reaches the screen, and writes YouTube captions. Use when someone says "edit my tutorial", "cut this footage", "make the video in <folder>", "turn this recording into a YouTube tutorial", or gives feedback on a review render. Works with any renderer (Remotion, ffmpeg, Descript, Premiere) for the final composite. Not for scriptwriting, thumbnails or upload copy (use youtube-description).
---

# Tutorial video edit

A workflow for editing a product tutorial, built over a dozen real tutorials. It turns raw footage into a review render and then a final cut. Most of the effort goes into things viewers notice without being able to name them: clipped word endings, dead air at joins, a chin cut off by the crop, an arrow pointing a few pixels off, or an email address left on screen for half a second.

Read [references/rules.md](references/rules.md) before the first edit. It holds the format rules: script shape, recording checklist, what goes on screen, and the cut and sound rules. This file covers the process.

## Folder layout (one video per folder)

```
<video>/
├── footage/   presenter take(s) + side-angle pickups      (from the creator)
├── screens/   screen recordings + screenshots             (from the creator)
├── review/    v1.mp4, v2.mp4 ...  never overwrite one      (Claude)
├── final/     approved export + captions, only after "approved"  (Claude)
└── _edit/     script.md, NOTES.md, edl.json, shots.json, private.json, transcripts/, qc/   (Claude)
```

`_edit/NOTES.md` is the memory for that video. It holds the sources, offsets, private ranges, the scene map, traps found, and every feedback round. Read it first when you pick a video back up.

## Setup (once)

- `ffmpeg`/`ffprobe`, Python 3.
- Whisper with word timestamps: `pip install mlx-whisper` on Apple silicon (model `mlx-community/whisper-large-v3-turbo`), otherwise `openai-whisper`.
- macOS Vision tools (face + OCR, no API key): `cd scripts && swiftc -O facefind.swift -o facefind && swiftc -O ocrall.swift -o ocrall`.

## Steps

1. **Script.** Save the script as `_edit/script.md`. The script is the intent. The transcript is the truth, so cut to what was actually said.
2. **Probe and look.** Run `ffprobe` on everything, then actually look at frames (`scripts/contact_sheet.sh` for long recordings). The long clip of the presenter talking to camera is the presenter track. Note any export that already contains jump cuts (some recording apps cut silences automatically).
3. **Private ranges.** Scan the screen recordings for emails, inboxes, sign-in forms, other customers' names, signed URLs and browser history. `scripts/find_text.py <rec> a b step "@" "inbox"` finds text on screen. Write each range to `_edit/private.json` and NOTES.md.
4. **Transcribe** each source:
   `mlx_whisper <file> --model mlx-community/whisper-large-v3-turbo --language en --word-timestamps True --output-format all --output-dir _edit/transcripts`.
   Ignore what Whisper invents over silence ("Bye.", "Okay.", a repeated last line).
5. **Sync screen to camera.** When screen and camera were recorded together, find the constant offset by matching audio, or a click or clap near the start. Write `screen_t = face_t + offset` in NOTES.md.
6. **EDL.** Write `_edit/edl.json`, the keep-list, and run `scripts/edl.py _edit/edl.json` (dry run prints the map). Keep the final clean take of every repeated line and drop false starts. Use `"mode": "hard"` right after a dropped false start, and `{"gap": s}` rows for silent beats where the visuals need room. Then render the presenter track: `scripts/edl.py _edit/edl.json _edit/cut.mp4`.
7. **Check every join by ear.** `scripts/check_joins.py _edit/edl.json` re-transcribes the cut audio and prints the words around each `‖`. Fix anything clipped ("langu-"), doubled, or a dangling "so", then rerun until every line reads cleanly. When a cut is in doubt, transcribe a window that ends exactly on it: a 10 ms dip in the audio isn't always a word boundary.
8. **Frame the presenter.** Sample the cut at 4 fps and run `facefind` into `_edit/qc/face.tsv` (commands in `scripts/framing.py`). List the shots in `_edit/shots.json`, changing framing at sentence starts, then run `scripts/framing.py _edit/qc/face.tsv _edit/shots.json --fix`. Don't show a render while the audit still flags a shot.
9. **Scene plan.** Anchor every scene to a spoken phrase from the cut's transcript, not to a hand-typed time. Per rules.md, the product is full-frame with the presenter bubble, and graphics are type only. For each spotlight or arrow, find the freeze time (≥ 0.5 s after the click, no click ring), OCR that exact frame, and run `scripts/snap.py <rec> <t> x y w h` to grow the text box out to the button or field edge. Never place one by eye.
10. **Privacy check.** List every recording range the plan uses in `_edit/used.json` (source times) and run `scripts/privacy_check.py _edit/private.json _edit/used.json`. It must say CLEAN.
11. **Render a preview** in whatever composites the scenes (Remotion, ffmpeg, an NLE). Move it to `review/vN.mp4` and give the path.
12. **Verify before showing it.** Re-transcribe the render and read the text around every join. List the pauses over 0.3 s. Take stills at every spotlight, arrow and framing change, and look at them.
13. **Feedback rounds.** Apply the notes and render `v(N+1)`. Log the round in NOTES.md: what was asked, what changed, and any new trap.
14. **Approved.** Render the final at full resolution into `final/`. Transcribe the final's audio and run `scripts/make_srt.py final.json final/<slug>.en.srt replacements.txt`, with brand and product spellings in the replacements file. Don't publish anything.

**A Short** follows the same steps with its own keep-list and a 9:16 plan. A 9:16 crop is only about 32% of a 16:9 frame's width, so measure where the face sits (step 8). Centring at 50% usually leaves the presenter off-centre.

## Scripts

| Script | What it does |
|---|---|
| `edl.py` | Keep-list → presenter cut. Edges follow the audio's decay and onset, pauses inside a line are tightened, silence across a join is capped at 0.3 s, and every boundary gets a 20 ms fade. Writes `edl_map.json`. |
| `check_joins.py` | Rebuilds the cut's audio only (no video render), transcribes it, and prints the words around every join. |
| `framing.py` | Audits each presenter shot's crop against face data (chin, head, centring through the push-in) and writes the best crop with `--fix`. |
| `facefind.swift` | Apple Vision: face box, chin, eye line and centre for each frame. |
| `ocrall.swift` | Apple Vision: every text line on a frame, with its box. |
| `snap.py` | Grows an OCR text box out to the edges of the UI element around it, for spotlight and arrow targets. |
| `find_text.py` | Finds when given text is on screen in a recording. |
| `privacy_check.py` | Fails if the edit uses any recording range marked private. |
| `contact_sheet.sh` | A grid of frames from a recording, for looking through it quickly. |
| `make_srt.py` | YouTube captions from the final's transcript (2 × 42 characters, ≤ 6 s per caption), with spelling fixes that keep the timings. |

## Limits

- `facefind`/`ocrall` need macOS. On other systems, swap in any face-landmark or OCR tool that writes the same TSV columns.
- The scripts do the timing, framing and checking. Compositing (bubble, spotlights, arrows, graphics, music) is left to your renderer, so the format rules in rules.md say what to build and the scripts give you the numbers.
- English is assumed for Whisper and the caption rules.
