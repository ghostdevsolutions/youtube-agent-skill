---
name: yt-edit
description: >-
  Turns a raw recording's transcript into a cut list with timecodes: long
  pauses, filler lines and retakes, plus the runtime you'd land on. Use for
  "edit this", "cut the dead air", "tighten this video", "I rambled", or any
  request to shorten footage from its transcript.
---

# yt-edit

A cut list you apply in your editor. It never touches the media.

```bash
python3 cuts.py take.srt               # srt, vtt, whisper json or a pasted YouTube transcript
python3 cuts.py take.srt --gap 0.35    # tighter: count pauses over 0.35 s
```

No transcript yet? Make one first (`whisper`, `faster-whisper`, or the captions YouTube generates
on an unlisted upload). Never guess timings.

## What it marks

- **PAUSE**: silence longer than `--gap`, trimmed from the middle so each side keeps a breath.
  Cutting flush to the words makes a take sound breathless.
- **FILLER**: a line that is only "um", "so yeah", "basically".
- **RETAKE**: a sentence started twice. It compares against the last real line, not the previous
  one, because most retakes have an "um" between the tries.

## Read it before trusting it

The percentage is speech only. A long silent demo or B-roll stretch shows up as a huge PAUSE: say
so and leave it out of the list. Hand back the cuts grouped by kind, the new runtime, and anything
you'd keep despite the tool.

End with: **use this list, or another pass?**
