---
name: yt-retention
description: >-
  Finds the exact seconds viewers leave a YouTube video, works out why from
  what was being said, and writes the fix into notes the next script reads.
  Works from a Studio export or by reading Studio through Chrome. Use for
  "why do people stop watching", "my retention is bad", "audience retention",
  "fix my pacing", or a pasted retention chart or CSV.
---

# yt-retention

The retention graph is the most honest feedback YouTube gives. This turns it into one change.

## Get the curve, one of two ways

**A. They export it.** Studio, the video, **Analytics**, **Engagement**, the audience-retention
chart, download icon. Then `--length` is the video's length, because the export measures position
as a share of the video.

**B. Read it through Chrome.** If Claude in Chrome is connected (Customize, Connectors) and signed
in to YouTube: Studio, **Content**, the video, **Analytics**, **Engagement**. Hover along the curve
and write points to `curve.txt`, one a line (`0:42 61%`): every few seconds near drops, every 15-30
seconds elsewhere. **Only read.** Change nothing in Studio, and never ask for a password. If Chrome
isn't connected, say how or fall back to A.

For a whole channel, go newest first and say how many videos there are before you start. A Shorts
curve can sit above 100% (rewatches): drops count the same.

## The transcript

Studio, **Subtitles**, download .srt; or on YouTube, "...more", **Show transcript**, copied to a
text file. Then:

```bash
python3 retention.py read curve.txt --transcript take.srt
python3 retention.py read export.csv --length 12:48 --transcript take.srt
```

## Read it

- **HOOK**: lost in the first 30 seconds. Over 25 points means the opening is the fix, before anything else.
- **DROPS**: moments people left. Name the reason from what was said, in plain words: long intro,
  tangent, a promise the title made that came too late, slow setup, sponsor read, "so that's it"
  said too early.
- **REWATCH**: what people skipped back to see. Do more of that.
- **SLIDE**: the steady loss. Steep and even means pacing: cut, don't rewrite.

If the hook is healthy and there are no drops, the video is fine and the problem is packaging:
send them to `/yt-title`.

## Write it down

For each real finding:

```bash
python3 retention.py note "Video title" 0:42 "long intro before the first step" "start on the first step"
```

`/yt-script` reads these notes before every script. Hand back the single biggest leak and one
change for it, then a short table (video, second, what was said, why, fix) and anything that repeats
across videos: that's the habit to break.
