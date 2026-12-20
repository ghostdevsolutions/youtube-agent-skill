---
name: yt-script
description: >-
  Turns a video idea into a full YouTube script in the creator's own voice:
  scored openings, the promise, timed sections with what's on screen, the
  payoff and one ask. Reads past retention notes first so it never repeats a
  spot where viewers left. Use for "write my next video", "script for a video
  about...", "turn this idea into a video", or when someone is about to record
  without a plan.
---

# yt-script

A script someone finishes watching. Tools in this folder run with plain Python 3; run them from here.

## 1. Setup (first time only)

- `~/.claude/youtube/voice.md`: if missing, ask for two or three of the creator's own scripts or
  transcripts, fill in `voice-template.md` from them, show it, save it.
- `~/.claude/youtube/channel.md`: if missing, fill in `channel-template.md` with them and save it.

A script in the wrong voice is worse than none: they have to say it out loud.

## 2. Read the retention notes

`~/.claude/youtube/retention-notes.md` (written by `/yt-retention`) lists every place viewers left
before, and why. Don't repeat any of them. Say which ones this script avoids.

## 3. Openings

The first 15 seconds is most of the job. An opening confirms the click the title promised, opens a
question the viewer can't close yet, and shows the payoff is real.

Write five openings, each from a different formula (`python3 hooks.py formulas`), save them one a
line, and score them:

```bash
python3 hooks.py score openings.txt
```

Show the top two with their scores and let them pick. Never hand over just one. The score is a
heuristic: low means look again, high is not a promise. For openings alone, `/yt-hook` does this step.

## 4. The script

1. **Opening** (0:00-0:15): the one they picked.
2. **The turn** (0:15-0:45): what this video will do, in one sentence, then start doing it. No
   channel intro, no "before we start", no subscribe pitch. Those cause the 0:30 drop.
3. **Body**: one idea per section, each with a timestamp estimate (150 spoken words a minute) and
   `[ON SCREEN: ...]` for what the viewer sees. A talking head with nothing to look at is a podcast.
4. **Payoff**: deliver what the opening promised, and say that you're delivering it.
5. **Close**: one ask. Not three.

Never invent a number, a result or a story. Leave `[your number]` where they need to fill it in.

## 5. Finish

Run the script through `/yt-human`, save it as `script.md`, and give the runtime estimate. Offer
`/yt-title`, `/yt-thumb` and `/yt-seo` for the same video. End with: **use it, or another pass?**
