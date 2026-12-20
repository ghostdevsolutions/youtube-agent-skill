---
name: yt-ideas
description: >-
  Finds video ideas from what's working in the creator's niche right now:
  videos that beat their own channel's usual views by a wide margin, the
  title shapes they share, and unanswered questions in their comments. Use for
  "video ideas", "what should I make next", "what's working in my niche",
  "why did this blow up", competitor research.
---

# yt-ideas

Raw views rank channel size, not ideas. A 400K video on a huge channel is a normal week. A 400K
video on a channel that usually gets 30K is worth studying.

1. **Channels.** Five to ten similar channels from `~/.claude/youtube/channel.md`, or ask.
2. **Collect** about fifteen recent videos per channel (at least four, or the median means nothing)
   into `videos.tsv` with the header `channel	views	title	url`. Fastest:
   `yt-dlp --flat-playlist -J <channel url>`. Or with Chrome connected, each channel's **Videos**
   tab at a person's pace. Public pages only: never a logged-in session for this.
3. **Rank:**

   ```bash
   python3 outliers.py videos.tsv --top 10 --min 2 --md ideas.md
   ```

   Each video gets its multiple over its own channel's median, plus the title formula it matches
   (from `/yt-title`). The formula describes the words; it doesn't explain why the video worked.
   Say that when you show it.
4. **Comments.** Open the top three and look for questions the video left unanswered.
5. **Ideas.** Ten for this channel, each with the outlier or question it came from, a working title,
   and the one structural thing it borrows. Borrow the shape, never someone's words or footage.
   Then the honest line: which of these they could make this week, with what they have.

End with: **make one of these, or another pass?**
