---
name: yt-stats
description: >-
  A weekly channel report read from YouTube Studio through Chrome: views,
  watch time, click-through rate, subscribers, best and worst video, and one
  thing to repeat and one to stop. Use for "how is my channel doing", "weekly
  YouTube report", "my stats".
---

# yt-stats

Needs Claude in Chrome connected (Customize, Connectors) and signed in to YouTube. If it isn't, say
how, or ask them to paste the numbers. **Only read.** Never ask for a password.

1. **studio.youtube.com**, **Analytics**, last 7 days: views, watch time (hours), subscribers, and
   on the **Content** tab impressions click-through rate and average view duration. Same for the 7
   days before.
2. Per video posted in the last four weeks: views, average percentage viewed, click-through rate.
3. Write `~/.claude/youtube/stats/<date>.md`:
   - the five numbers and how each moved from last week;
   - best and worst video, and the one clear difference between them (topic, title, thumbnail,
     length, opening);
   - **repeat:** one thing. **stop:** one thing;
   - any video that lost people early: suggest `/yt-retention` on it.

Only report numbers read from Studio. If one isn't there, say so.
