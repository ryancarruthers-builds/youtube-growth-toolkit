# YouTube Growth Toolkit

Claude Code skills for three YouTube jobs: learning how a creator writes, learning which Shorts actually work, and writing upload copy that gets a good video found.

| Skill | What it does | What it replaces |
|---|---|---|
| [channel-analyzer](skills/channel-analyzer) | Pulls a creator's top videos by views, reads every transcript, and writes a reusable writing skill in their voice: hook structure, beat structure, sentence rhythm, how they use evidence, how they close, phrases they never use, title patterns and a quality checklist. Three top transcripts are embedded verbatim as benchmarks. | "Write it in the style of @creator" with nothing to go on |
| [shorts-performance](skills/shorts-performance) | Pulls a channel's recent Shorts with views, likes, length, dates and transcripts. Ranks them by views per day so old and new Shorts compare fairly, compares the top 20% with the bottom 20%, then reads the hooks, topics and structure of both groups. It writes what to do more of, what to stop, and the next five Shorts to make. | "Post consistently and hook them in the first 3 seconds" |
| [youtube-description](skills/youtube-description) | Five researched title options with one recommended, then a description in a fixed format: a hook that leads with the search phrase, an answer paragraph AI assistants can quote, one CTA, chapters timed from the final cut's transcript, steps, the on-screen prompt or recipe, live "go deeper" links, watch-next and three hashtags. Also writes the Short caption, and a script checks YouTube's rules before you paste. | Writing the description at upload time, from memory |

They work as a loop. shorts-performance shows **what** works on a channel. channel-analyzer shows **how** it's written. youtube-description gets the finished video found.

## channel-analyzer

Say "Analyze @handle and build a writing skill from it". The skill fetches the top 20 videos by views (`--top 40` for more), reads the transcripts and writes `~/output/<handle>-writer/SKILL.md`. Copy that folder into `~/.claude/skills/` to use it.

Limits: it reads transcripts only, so delivery, B-roll and edit pacing aren't captured. It needs about 10 usable transcripts, and below that the output overfits. It's tuned for English.

Use the output to learn structure and rhythm. Don't publish scripts that pass off another creator's voice or lines as your own.

## shorts-performance

Raw view counts rank last year's Shorts above last week's just because they've been up longer. The stats script ranks by **views per day, with age capped at 90 days**, leaves out anything under a week old, and reports how concentrated the views are. When the top 20% earn most of the views, the channel runs on breakouts, and the report focuses on what the breakouts share.

The script only counts: length, words spoken, like rate and title patterns. Why a hook works is a reading job, so the skill has the model read every top and bottom transcript and only call something a pattern if it's common in the top group **and** rare in the bottom. Views also depend on things a transcript can't show (the first frame, music, posting time), and the report says so.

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
- youtube-description works best with a keyword and title-scoring source connected (VidIQ, TubeBuddy or similar), but runs without one.

MIT licensed. Built by Ryan Carruthers ([LinkedIn](https://www.linkedin.com/in/ryancarruthers7/)).
