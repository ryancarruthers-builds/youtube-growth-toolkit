# Tutorial format rules

These rules came out of five feedback rounds on one tutorial and were then applied to a dozen more. Each one exists because breaking it looked worse on screen or lost viewers. Every reason is written next to its rule, so you can tell when a rule doesn't apply.

## 1. Script (before recording)

1. **Fit the hook to the video.** There's no fixed formula. Options: open on the payoff working with no talking, open on the presenter to camera, or mix the two. If the payoff opens the video, tell one continuous story (question → answer → demo) rather than stringing unrelated cuts together.
2. **Say what it is early.** Say what they're looking at, what they'll get and what it's built with. Put the search keyword in the first sentence, because it doubles as the description's opening.
3. **Promise something in the hook,** plus one reason to stay to the end (a result, a number, a template, a reveal). Pay it off near the end.
4. **"First…" from zero.** Start inside the product from a blank state and skip no steps.
5. **Signpost the steps:** "Step one…", "Pro tip…", "Here's why…". Put a tip every 1–2 minutes.
6. **No staged mistakes.** If a real error happens and teaches something, it may stay, but it's never part of the formula.
7. **Show the result working,** then the call to action.
8. **Only make claims you can back.** A number or "it improved X" said on camera needs a source. If it can't be backed, cut it in the edit.

## 2. Recording (the presenter)

- **Frame wide:** head and shoulders, with room above and below. A 4K frame then gives three crops plus the bubble. A take where the chin sits at 93% of the raw frame can't be cropped cleanly.
- **Side-angle pickups:** after the main take, move a phone to about 45°, frame tight, and re-record 2–3 key lines (hook, promise, one tip) as complete sentences. Use them sparingly, at most 3 per video.
- Lock exposure and white balance. Face the window or close it off.
- Use signposts instead of opening sentences with "So…". One early tutorial opened 33% of its sentences with it.
- **Record screen and camera in the same pass,** with the mic on in the screen recorder too, so the two files can be synced by audio. A clap or click on camera near the start is the fallback.
- **Screen recordings:** start from a blank state and keep personal info off screen. Pause on each finished state for a beat before clicking on, so the edit has clean freeze frames.

## 3. What goes on screen

**Loom style: the product full-frame, the presenter in a corner bubble.**
- **No cards.** Never shrink the screen recording into a window next to the presenter: nothing in it is readable, and it looks cheap. Whenever the product is on screen, it fills the frame.
- **Every screen shot has the presenter's head in the bottom-right bubble,** framed from face data with the head centred in the circle. The exception is a silent gap beat with no presenter picture.
- **The payoff interaction plays full-screen with no zooms,** so the whole exchange can be read.
- Keep arrows and spotlights out of the bubble's corner (roughly the last 10% across and 33% up).
- Cut to the presenter full-frame for the hook, the why, the tips and the close. Cut for meaning, not on a timer.
- Change framing at sentence starts (wide / centre / tight crops of the 4K take), with a slow push-in across each shot. Camera cuts land on the audio joins, never a word later.
- Hold the payoff long enough to read. The product working is what people came for.

**Screen recordings speak for themselves, so keep the corners empty.**
- No headings, URLs, "fast-forward 4×" badges, clocks or step trackers over a screen recording.
- Allowed: a **spotlight** (freeze the frame and dim everything else) for the element that matters, and a clean **arrow** for "click here". No caption text on either.
- Text belongs only on full-screen graphics and a pro-tip badge. Graphics use type, real labels and real numbers only, and never a drawn object.

**Presenter framing**
- Never use fixed crop presets as they are, because the presenter sits somewhere different every shoot. Run the framing audit: the chin stays ≤ 90% down the frame through the whole push-in, the head stays in frame, and the face is centred when the presenter is alone on screen. For a take shot very close, allow up to 95%.
- Hide splices under full-screen product shots so no jump cut lands on visible presenter footage. Never let a layout change coincide with a jump cut.
- Keep the presenter hidden wherever they look away or reach for the keyboard.

**Spotlights and arrows**
- Element bounds always come from OCR plus `snap.py` at the **exact freeze time**, never by eye. Narrow merged OCR lines to the label first.
- Freeze on a frame **without the click ring** around the cursor, at least 0.5 s after the click.
- Arrows come in from the side with empty space: from above for a top row with chips below it, from below otherwise. Never cross a neighbouring element. Each arrow stays until the next one has landed.
- Fast-forward boring waits (loading, building) silently. Run scene detection over the sped-up range and jump over any flashes and glitches.

## 4. Cuts and sound

- **Pauses:** any gap over 0.3 s inside a line becomes a short beat, and any cut has at most 0.3 s of silence across it. But **never clip a word's decay.** Words ring 0.2–0.4 s past Whisper's end time, and Whisper's next-word time can be early, so measure the audio (`edl.py` does).
- Plosives ("wee-k") have a silent closure before the release, so a short dip isn't a word boundary.
- Take room tone as the median of the non-speech frames, not a low percentile. Digital silence drags a percentile far too low.
- Drop repeats and false starts. Use the final clean take, and confirm it by transcribing it on its own.
- Leave deliberate breathing room (~0.5 s) after the payoff and after each tip. Dense isn't the same as engaging.
- Camera mics run quiet (around -30 dB mean). Level the voice and match any spliced product audio to it.
- **Music:** use a bed longer than the video, because looping restarts the volume curve. Play it louder under a cold open and duck it under the voice.
- **SFX:** a whoosh on moving transitions, with its loudest point on the cut. A soft click when an arrow lands. Nothing on spotlights.
- **Verify after every render:** re-transcribe the output and read the text around every join, list the pauses, and take stills at every spotlight and arrow.
