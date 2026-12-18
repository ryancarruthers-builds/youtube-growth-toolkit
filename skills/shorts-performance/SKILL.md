---
name: shorts-performance
description: Work out what separates a channel's best-performing YouTube Shorts from its worst, and turn it into rules for the next Shorts. A script pulls every recent Short with views, likes, length, upload date and transcript, ranks them by views per day so new and old Shorts compare fairly, and compares the top 20% with the bottom 20% on length, words spoken, title patterns and like rate. The model then reads the hooks, topics and structure of both groups and writes a report with what to do more of, what to stop, and the next 5 Shorts to make. Works on your own channel or a competitor's. Use when someone says "analyze this channel's Shorts", "why did this Short blow up", "what makes their Shorts work", "audit my Shorts", "which of my Shorts should I double down on", or "what Shorts should I make next". Not for copying a creator's writing voice (use channel-analyzer) or for long-form videos.
---

# Shorts performance

Most Shorts advice is a list of tips. This skill reads one channel's actual results. The question is always the same: what do this channel's breakout Shorts have in common that its flops don't?

**Input:** a channel (`@handle` or URL), and whether it's the person's own channel or one they're studying.
**Scripts:** `scripts/fetch_shorts.py` (needs `pip install yt-dlp youtube-transcript-api`) and `scripts/shorts_stats.py` (standard library).
**Output:** `shorts/<handle>/` with `shorts.jsonl`, `STATS.md`, `stats.json` and `REPORT.md`.

## Step 1: Fetch

```bash
python3 scripts/fetch_shorts.py @handle --out shorts/@handle/ --limit 100
```

The 100 most recent is enough. Older Shorts were made under a different algorithm and often a different format. Use `--limit 50` for a quick read. A channel with fewer than about 15 Shorts doesn't have enough to compare. Say so, and offer the channel-analyzer voice study instead.

## Step 2: Count

```bash
python3 -I scripts/shorts_stats.py shorts/@handle/shorts.jsonl
```

Read `STATS.md`. It ranks every Short by **views per day**, with age capped at 90 days, and leaves out Shorts under a week old. Raw views would rank last year's Shorts above last week's just because they've had longer.

Check the **concentration line** first. If the top 20% earn 70% or more of the views, the channel runs on breakouts, and the report should be about what makes a breakout. If views are spread evenly, the report should be about raising the floor.

## Step 3: Read (this is the judgement step)

The script counts. It can't tell why a hook works. Read the transcripts in `shorts.jsonl` for every top-20% Short and every bottom-20% Short, and compare the two groups on:

1. **Hook (first 3 seconds, about the first sentence).** What kind of opening is it: a number, a claim that sounds wrong, a named person or thing, a question, a "you" statement, or a scene? How many words until the viewer knows what the Short is about?
2. **Topic.** Group the Shorts into 3–6 topic clusters, and check which clusters sit in the top 20% and which in the bottom.
3. **Structure.** The order of the beats (setup, twist, evidence, payoff), and where the turn lands.
4. **Ending.** Loop back to the start, an open question, a call to action, or a hard stop?
5. **Title.** Use the STATS title table, plus anything it can't measure, such as a curiosity gap or a named stake.
6. **Packaging that repeats.** The same series name, the same recurring character, the same on-screen text pattern.

Only call it a pattern if it shows up in most of the top group **and** is mostly missing from the bottom group. Something that's true of every Short on the channel doesn't explain anything.

## Step 4: Write `REPORT.md`

```markdown
# Shorts performance: @handle ([N] Shorts, [date range])

## The short version
[3 sentences: what the breakouts have in common, what the flops have in common, and the one change most likely to help.]

## What the top 20% do
- **[Pattern]**: [evidence: which Shorts, and the numbers from STATS.md]

## What the bottom 20% do
- **[Pattern]**: [evidence]

## Length and pacing
[Length bucket table read in one or two sentences.]

## Hooks that worked
[3–5 verbatim first lines from the top group, each with one line on why it works.]

## Do more / stop doing
| Do more | Stop doing |
|---|---|

## Next 5 Shorts
| # | Working title | Hook (first line) | Why it should work (pattern it uses) |
|---|---|---|---|
```

For **someone else's channel**, the "Next 5 Shorts" are for the person's own channel: carry over the pattern, not the topic, and never the creator's words.

For **the person's own channel**, add a section on which existing Shorts to turn into long-form videos (topics where the Short broke out), and which topics to drop.

## Honesty rules

- Every claim cites Shorts and numbers from `STATS.md`. If a pattern rests on two or three Shorts, say "early signal" rather than "rule".
- Views reflect things the transcript can't see: thumbnails and frames, music, posting time, the algorithm testing a Short on a new audience. Say so once, near the top of the report.
- Shorts without a transcript are judged on title only. Say how many there were.
- Correlation isn't cause. The report says "the top Shorts tend to…", not "doing X gets more views".
