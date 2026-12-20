---
name: yt-hook
description: >-
  Writes and scores openings for the first fifteen seconds of a YouTube video,
  each with what's on screen in the first second, built to keep the promise of
  the title and thumbnail. Use for "write me an intro", "hook for my video",
  "how should I open this", or a pasted opening to judge.
---

# yt-hook

1. Get the title and thumbnail idea. The opening's first job is to confirm the click: within
   seconds the viewer should know this is the video the title promised.
2. Read `~/.claude/youtube/voice.md` and `~/.claude/youtube/retention-notes.md` if they exist. If past
   videos lost people in the first 30 seconds, say what these openings do differently.
3. Write five openings of about 40 spoken words, each from a different formula:

   ```bash
   python3 ../yt-script/hooks.py formulas
   ```

   Cover at least these angles: **result first** (show the end, then how), **problem first** (their
   problem in their words), **moment first** (start mid-action at the best moment).
4. Score them, one a line in a file:

   ```bash
   python3 ../yt-script/hooks.py score openings.txt
   ```

   Rewrite anything WEAK using the `fix` line, then rescore.
5. Hand back the top three, each with its score and **what's on screen in the first second** (a
   face, the result, a before-and-after) plus any on-screen text.

No "in today's video", no greeting, no "before we start". Say the thing.
End with: **use one, or another pass?**
