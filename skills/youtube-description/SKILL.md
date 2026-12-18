---
name: youtube-description
description: Write the upload copy for a YouTube video in one consistent format built for YouTube and Google search, AI-answer citation and one call to action. It produces five researched, scored title options, the long-form description (hook, quotable answer paragraph, CTA, chapters timed from the final cut's transcript, steps, the prompt or recipe shown on screen, live "go deeper" links, watch-next, three hashtags) and a caption for the Short. A script checks YouTube's rules before anything is pasted. Use when someone asks for a YouTube description, title ideas, chapters or timestamps, upload copy, a Shorts caption, or says a video is ready to upload. Not for writing the script itself, thumbnails, or social posts.
---

# YouTube titles, description and Short caption

Every video gets the same three deliverables, saved together to one file:

1. **Five title options**, researched and scored, with one recommended.
2. **The long-form description**, ready to paste.
3. **The Short caption** for the vertical cut.

The format stays the same on every video, so the channel reads as one library and search engines see the same signals each time. Channel-specific settings (CTA, link tracking, hashtags, file locations) live in `youtube-channel.md` in the project. If it doesn't exist, copy `references/channel-template.md` there and fill it in with the person first.

`references/example.md` is a worked example. Read it before the first draft in a session.

## Who the description is for

- **YouTube and Google search** rank on the first ~150 characters, the chapters (Google shows them as "key moments") and how closely the wording matches the query. So the first line states the search phrase in plain words, and the chapter titles say what happens.
- **AI assistants** (ChatGPT, Perplexity, Google AI Overviews) cite videos whose descriptions read like a direct answer: they name the tools and companies, say in a sentence or two what the video shows, and list the steps. Write so a model could lift a sentence and quote it.
- **The viewer** wants the prompt or recipe, the links, and a reason to act. The CTA is the same on every video.

## Inputs

- **Transcript of the final cut, with timestamps.** Chapters come from this, never from the script, because script timings never match the edit. Any Whisper output, an .srt or .vtt export from the editor, or YouTube's own captions after a private upload all work. If there's no edited cut yet, say so and offer placeholder timestamps clearly marked as such.
- **The script or outline**, for the steps and any prompt shown on screen.
- **Edit notes**, for what changed from the script, and for anything blurred or cut for privacy. Anything the video hides must not appear in the description either.

## Step 1: Titles

Do these first, because the recommended title's keyword is also what the description's first line leads with.

1. **Research search terms.** Pick 2–3 seeds: the job the video does ("ai demo agent") and each tool it's about. Use whatever keyword source is connected (VidIQ keyword research, TubeBuddy, Ahrefs or Google Keyword Planner volumes, or YouTube search autocomplete). Note monthly searches and competition.
2. **Choose by intent first.** Would someone typing this term be glad they found this video? A big term the video only touches for 20 seconds brings viewers who leave, and that hurts the video. Prefer terms the whole video answers, and low competition.
3. **Write 8–10 candidates.** Put a target keyword in the first ~40 characters where it reads naturally, stay under ~70 characters, and promise only what the video shows. If a title generator is connected, use its ideas, but drop any title that claims results the video doesn't show ("saves hours").
4. **Score them on one scale** if a scorer is connected (VidIQ title score, for example). Treat a 1–3 point gap as a tie and let keyword fit decide. No scorer: say so and rank by keyword fit.
5. **Pick five** with different angles: a search-led "how to", an outcome or curiosity hook that still names the keyword, one named for the tool. Recommend one, with one sentence on why.

## Step 2: Description

Use this structure, in this order. Keep the emoji headers exactly as shown, so every video matches.

```
[Hook: 1–2 sentences. Open with the search phrase, then the payoff: what the viewer has by the end.]

[Answer paragraph: 2–3 sentences saying plainly what the video shows and which tools it uses, written so an AI assistant could quote it.]

[CTA label] 👉 [CTA link with tracking]

⏱️ CHAPTERS
0:00 [what happens]
...

✅ WHAT YOU'LL LEARN
• [3–6 one-line steps or takeaways, in the order the video shows them]

🤖 THE PROMPT  (or 🧾 THE RECIPE, or leave the section out)
[What to set up first, then the exact prompt or settings from the screen, with [SQUARE BRACKET] placeholders for anything account-specific.]

📚 GO DEEPER
• [Reason to click]: [URL]

▶️ WATCH NEXT
[Title] 👉 https://youtu.be/[id]

[One subscribe line: what the channel publishes.]

#[Topic] #[Job] #[Always-hashtag]
```

Rules for each part:

- **Hook.** The search phrase and the payoff both land in the first ~150 characters. Never open with "In this video" or the channel name.
- **CTA.** Use the link from the channel settings, with the tracking parameters, right after the answer paragraph. Don't swap it per video. Topic pages go under GO DEEPER.
- **Chapters.** YouTube only makes chapters if the first is `0:00`, there are at least three, they go up, and each lasts at least 10 seconds. Build them from the transcript's segment starts, and merge beats less than 10 seconds apart. Each title says what happens ("Connect the API key"), with the topic's keywords where they fit.
- **The prompt or recipe.** Include it when the video shows one. It's the main reason viewers open the description, and AI search picks up exactly this kind of specific text. Use the version on screen, not the script's, if they differ. Strip anything private.
- **Go deeper.** Only real, live pages, found in the sitemaps and sources named in the channel settings. Each line says why to click. Two good links beat four loose ones. Links to your own site get the tracking parameters.
- **Watch next.** A related video that's already live on the channel. List recent uploads with `yt-dlp --flat-playlist --print "%(title)s https://youtu.be/%(id)s" https://www.youtube.com/@handle/videos`. No tracking parameters on YouTube links. If nothing related is live, leave the section out and say so in the notes.
- **Hashtags.** Exactly three, on the last line. YouTube shows the first three above the title and ignores all of them past 15.
- **No angle brackets** (`<` or `>`) anywhere. YouTube rejects descriptions that contain them. Use `[square brackets]` for placeholders.
- **Length.** The hard limit is 5,000 characters. Most land between 1,500 and 3,000. Don't pad.

## Step 3: Short caption

Links in Shorts descriptions aren't clickable, and most people read one line over the video:

```
[One line, under 100 characters, with the search phrase]
[One line on the payoff.] Full walkthrough on the channel.

#[Topic] #[Job] #Shorts
```

Remind the person to set the Short's **Related video** in YouTube Studio to the long-form upload. It's the only clickable path from a Short to the full video.

## Style

Plain and specific. Use real nouns (the call recording, the CRM, the Slack channel), not "streamline your workflow". Second person, present tense, short sentences. Only claim what the video shows: a number in the description must come from the video or a source you can link.

## Step 4: Check

```bash
python3 -I scripts/check_description.py youtube-description.md --duration [seconds of the final cut] \
  --domain example.com --tracking "utm_source=youtube&utm_medium=video"
```

It checks the 5,000-character limit, angle brackets, the chapter rules (including the last chapter against the video's length), the hashtag count, tracking on every link to your domain, and that every URL loads. Fix everything it flags and rerun until it passes.

## Output file

```markdown
# YouTube description: [video]

## Title options

| # | Title | Score | Target keyword (searches/mo, competition) | Chars |
|---|---|---|---|---|

**Recommended: #N.** [Why, in one sentence.]

[One line on keywords considered and rejected.]

## Description (copy from here)

[the description]

## Short caption (copy from here)

[the caption]

## Notes before you publish

- [Anything unverified, left as a placeholder, or left out for privacy, and why]
- Chapters match [file] ([duration]s). Checker passed on [date].
```

Reply with the file path, the recommended title, the description's first line, and anything in the notes that needs the person's attention.
