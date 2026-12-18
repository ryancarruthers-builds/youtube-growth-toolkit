# YouTube Growth Toolkit

Claude Code skills for four YouTube jobs: learning how a creator writes, learning which Shorts actually work, editing a software tutorial from raw footage, and writing upload copy that gets a good video found.

| Skill | What it does | What it replaces |
|---|---|---|
| [channel-analyzer](skills/channel-analyzer) | Pulls a creator's top videos by views, reads every transcript, and writes a reusable writing skill in their voice: hook structure, beat structure, sentence rhythm, how they use evidence, how they close, phrases they never use, title patterns and a quality checklist. Three top transcripts are embedded verbatim as benchmarks. | "Write it in the style of @creator" with nothing to go on |
| [shorts-performance](skills/shorts-performance) | Pulls a channel's recent Shorts with views, likes, length, dates and transcripts. Ranks them by views per day so old and new Shorts compare fairly, compares the top 20% with the bottom 20%, then reads the hooks, topics and structure of both groups. It writes what to do more of, what to stop, and the next five Shorts to make. | "Post consistently and hook them in the first 3 seconds" |
| [tutorial-video-edit](skills/tutorial-video-edit) | Edits a software tutorial from a talking-head take and screen recordings into a Loom-style video, with the product full-frame and the presenter in a bubble. Cuts takes from a transcript-based keep-list whose edges follow the audio instead of Whisper's timestamps, re-transcribes every join to catch clipped words, crops the presenter from face data, places spotlights and arrows from OCR, fails the build if anything private reaches the screen, and writes captions. | Scrubbing a timeline by hand, and finding the clipped word or the leaked email after publishing |
| [youtube-description](skills/youtube-description) | Five researched title options with one recommended, then a description in a fixed format: a hook that leads with the search phrase, an answer paragraph AI assistants can quote, one CTA, chapters timed from the final cut's transcript, steps, the on-screen prompt or recipe, live "go deeper" links, watch-next and three hashtags. Also writes the Short caption, and a script checks YouTube's rules before you paste. | Writing the description at upload time, from memory |

They work as a loop. shorts-performance shows **what** works on a channel. channel-analyzer shows **how** it's written. tutorial-video-edit cuts it. youtube-description gets the finished video found.

## channel-analyzer

Say "Analyze @handle and build a writing skill from it". The skill fetches the top 20 videos by views (`--top 40` for more), reads the transcripts and writes `~/output/<handle>-writer/SKILL.md`. Copy that folder into `~/.claude/skills/` to use it.

Limits: it reads transcripts only, so delivery, B-roll and edit pacing aren't captured. It needs about 10 usable transcripts, and below that the output overfits. It's tuned for English.

Use the output to learn structure and rhythm. Don't publish scripts that pass off another creator's voice or lines as your own.

## shorts-performance

Raw view counts rank last year's Shorts above last week's just because they've been up longer. The stats script ranks by **views per day, with age capped at 90 days**, leaves out anything under a week old, and reports how concentrated the views are. When the top 20% earn most of the views, the channel runs on breakouts, and the report focuses on what the breakouts share.

The script only counts: length, words spoken, like rate and title patterns. Why a hook works is a reading job, so the skill has the model read every top and bottom transcript and only call something a pattern if it's common in the top group **and** rare in the bottom. Views also depend on things a transcript can't show (the first frame, music, posting time), and the report says so.

## tutorial-video-edit

Most of an edit's quality is in details no one names. Did a word get clipped? Is there dead air at a join? Is the chin cut off by the crop, or the arrow pointing a few pixels off? Is an email address on screen for half a second? The skill gives each of these a script that checks it:

- `edl.py` turns a keep-list of transcript ranges into the cut. It pads every edge against the audio's decay (words ring 0.2–0.4 s past Whisper's timestamp), shortens pauses, and caps the silence across each join at 0.3 s.
- `check_joins.py` re-transcribes the cut and prints the words on both sides of every join, so a clipped "langu-" shows up before anyone watches a render.
- `framing.py` reads face landmarks (Apple Vision, no API key) and picks a crop for each shot so the chin and head stay in frame through the push-in.
- `snap.py` grows an OCR text box out to the edges of the button or field around it, so spotlights and arrows land exactly.
- `privacy_check.py` fails if the edit uses any part of a recording marked private.

[`references/rules.md`](skills/tutorial-video-edit/references/rules.md) is the format, worked out over a dozen real tutorials: script shape, recording checklist, what may appear over a screen recording, and the cut and sound rules. Compositing is left to your renderer (Remotion, ffmpeg or an NLE). The face and OCR tools need macOS.

## youtube-description

A YouTube description now has three readers:

- **YouTube and Google search** weigh the first ~150 characters and the chapters, which Google shows as "key moments". So the first line is the search phrase, and chapter titles say what happens instead of being clever.
- **AI assistants** cite videos whose descriptions read like an answer: named tools, a plain sentence on what the video shows, the steps, and the exact prompt. Assistants quote this text when they cite the video.
- **The viewer** wants the prompt, the links and one clear next step. Using the same CTA on every video teaches viewers one habit.

YouTube's own rules are easy to break by accident: chapters need `0:00`, at least three, and 10 seconds each. Any `<` or `>` gets the whole description rejected. More than 15 hashtags means none of them count. [`check_description.py`](skills/youtube-description/scripts/check_description.py) catches all of these, plus dead links and missing link tracking. Channel settings (CTA, tracking, hashtags) live in one file per channel, from [a template](skills/youtube-description/references/channel-template.md).

[`references/example.md`](skills/youtube-description/references/example.md) is a real one: the full output for a video on how SaaS companies are growing without SEO.

## Try it

```
/plugin marketplace add ryancarruthers-builds/youtube-growth-toolkit
/plugin install youtube-growth-toolkit@youtube-growth-toolkit
```

Or copy the `skills/` folders into `~/.claude/skills/`.

- channel-analyzer and shorts-performance need Python 3 and `pip install yt-dlp youtube-transcript-api`.
- tutorial-video-edit needs ffmpeg, Whisper with word timestamps (`pip install mlx-whisper` on Apple silicon) and, for face and OCR, macOS with Xcode command line tools.
- youtube-description works best with a keyword and title-scoring source connected (VidIQ, TubeBuddy or similar), but runs without one.

MIT licensed. Built by Ryan Carruthers ([LinkedIn](https://www.linkedin.com/in/ryancarruthers7/)).
