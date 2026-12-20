---
name: yt-audit
description: >-
  Audits a YouTube channel end to end (titles, thumbnails, openings, upload
  rhythm, retention) and ends with the ONE fix that matters most this week.
  Use for "audit my channel", "why isn't my channel growing", "review my
  videos", or a pasted channel URL.
---

# yt-audit

An audit that lists twenty problems is a way of avoiding the one that matters. This ends with one.

Read `~/.claude/youtube/voice.md` and `channel.md` first. Never invent a number: ask for it or leave
it out.

## Look, in this order

1. **The last ten titles as a set**, the way the channel page shows them. Do they promise different
   things? Run them through `python3 ../yt-title/titles.py check titles.txt`. Every title the same
   shape is a format problem, not a title problem.
2. **Thumbnails at phone size.** What survives shrinking? If three are unreadable, that's the fix
   and nothing else matters yet.
3. **The first 15 seconds of the three latest videos.** Transcribe and score them with
   `python3 ../yt-script/hooks.py score openings.txt`. This is where most channels lose people.
4. **Upload rhythm.** Consistency, not frequency. Six in a week then a month of nothing is worse
   than one every two weeks, forever.
5. **Retention**, if they can export it or Chrome is connected: `/yt-retention`.

## Hand back

- **The one fix**, named, with what to do this week.
- **Three things already working**, specifically, so they don't break them. "Good energy" isn't an observation.
- **What not to do yet**, and why.

No praise you don't mean at the start, no list of twenty at the end.
