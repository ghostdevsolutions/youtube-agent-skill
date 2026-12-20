---
name: yt-title
description: >-
  Writes YouTube titles from thirty proven formulas and the thumbnail text
  that goes with them, checked as one pair for truncation, echo, shouting and
  hype words, ranked, with the top three marked for Test & compare. Use for
  "title ideas", "what should I call this", "thumbnail text", "my CTR is low",
  or repackaging an old video.
---

# yt-title

The title and the thumbnail are one unit. When the thumbnail repeats the title, half of what people
see before they click says the same thing twice.

1. Read `~/.claude/youtube/channel.md` and `voice.md` if they exist. Ask what the video is about if
   that isn't clear.
2. Look at the formulas: `python3 titles.py formulas`
3. Write **ten** titles, each from a different formula that fits. Every title must be true to what
   the video shows. No promise it doesn't keep.
4. Write the thumbnail words for your favourite: three words, four at most, that add to the title
   instead of echoing it.
5. Check:

   ```bash
   python3 titles.py check titles.txt --thumb "THE THUMBNAIL WORDS"
   ```

   Rewrite anything it flags until the top ones come back clean. A number, a name or a date beats
   any adjective.
6. Hand back the ten ranked, best first, with a line on why for the top three, and the thumbnail
   brief for the winner: expression, framing, the words, and what the background does to keep
   contrast at phone size. Mark the top three for YouTube Studio's **Test & compare** (thumbnails on
   every channel; titles where Studio offers it).

The formulas live in `titles.json`. Add your own with the same fields.
End with: **use it, or another pass?**
