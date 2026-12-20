---
name: yt-human
description: >-
  Strips the tells that make text read as machine-written from a YouTube
  script, description, title or reply: em dashes, stock AI words, filler
  openers and hidden characters, then scores how human it reads. Use for
  "humanize this", "this sounds like AI", "make it sound like me", and as the
  last pass on anything another yt- skill writes.
---

# yt-human

```bash
python3 humanizer.py clean draft.txt -o final.txt
python3 humanizer.py score draft.txt final.txt
```

Read every swap and cut in its sentence: the tool matches words, it doesn't understand meaning.
Then read the result once more as the creator would say it out loud, against
`~/.claude/youtube/voice.md`, and fix what still sounds written rather than spoken.

The word lists are in `words.json` (`swap`, `cut`, `watch`). If a word on them is genuinely the
creator's, take it off the list.
