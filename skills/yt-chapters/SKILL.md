---
name: yt-chapters
description: >-
  Writes YouTube chapters from a transcript and checks any chapter list
  against YouTube's rules so they actually show. Use for "add chapters",
  "timestamps", "break this video into sections", or chapters that aren't
  appearing.
---

# yt-chapters

```bash
python3 chapters.py draft take.srt --count 8
python3 chapters.py check description.txt --length 12:48
```

## The rules

Break any one and YouTube shows no chapters at all, silently:

- the first is **0:00**;
- there are **at least three**;
- each is **at least 10 seconds**, in order, none after the end.

Both commands check all of them.

## Rename every chapter

`draft` finds the breaks well: the pauses you took, weighted by how much the topic shifts across
them. Its names are just topic words. Rewrite each as what that section gives the viewer, three to
five words, in the creator's voice, using the words someone would search.

Chapters double as a pacing check: a section you can't name in five words is two sections, or filler.

Run `check` on the final list, then hand it over ready to paste. End with: **use it, or another pass?**
