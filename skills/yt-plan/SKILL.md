---
name: yt-plan
description: >-
  Plans a week of YouTube uploads that fits the hours the creator really has:
  one main video, one cheap one, Shorts cut from the main one, each timed to
  when their viewers are on. Use for "plan my week", "content calendar",
  "upload schedule", "when should I post", "I don't know what to make next".
---

# yt-plan

A plan that doesn't fit the week is a list of regrets. Ask two things first: **how many hours do you
really have this week**, and **what's already half-made**.

1. **When viewers are on.** With Chrome connected: Studio, **Analytics**, **Audience**, the card
   **When your viewers are on YouTube**. Note the busiest hours per day. Too new for the card? Use
   the upload days in `~/.claude/youtube/channel.md`. Don't assume Tuesday.
2. **What.** Read `channel.md`, `retention-notes.md` and any `/yt-ideas` output. The usual shape:
   - **one main video**, the one the week is for, posted at the best slot;
   - **one cheap one** built from something that exists: a follow-up to last week's most-replied
     comment, a reaction, a clip;
   - **Shorts cut from the main video** on other days (`/yt-shorts`), not written separately.

   Three or four uploads in seven days, not seven. Empty days are what let a bad week survive.
3. **The plan** in `~/.claude/youtube/plan.md`: day, time (an hour or two before the peak, so it has
   time to get picked up), format, working title, the one sentence it promises, what already exists.
   Then the honest line: how many hours this costs, and what to drop first if the week goes wrong.

Offer to start the main video with `/yt-script`.
