---
name: yt-seo
description: >-
  Writes a YouTube description, tags and hashtags aimed at what a real person
  types into search, then checks them against YouTube's limits. Use for
  "write my description", "tags", "YouTube SEO", "help this get found",
  "nobody finds this video".
---

# yt-seo

Search matters most for evergreen how-to videos. For a video aimed at subscribers' home feeds, say
so and put the effort into `/yt-title` instead.

1. **Search words.** Work out what someone would type to find this: one main phrase, two or three
   others. If Chrome is connected, check them in YouTube's search suggestions.
2. **The query test.** Write the three searches this video should win. If the title doesn't contain
   their words, the problem is the title, not the description: say so.
3. **Description.** The first two lines show before "...more" and in search: say what the video
   gives them, using the main phrase, in a sentence a person would say. Then the link or resource
   if there is one. Then chapters (`/yt-chapters`). Then what it covers and who it's for. Then
   three hashtags.
4. **Tags.** They're a weak signal, and YouTube says so. Use them for spellings, misspellings, tool
   names and abbreviations people type. Fifteen at most. Never unrelated tags: that breaks the rules.
5. **Check:**

   ```bash
   python3 seo.py description description.txt --length 12:48 --words "main phrase, second phrase"
   python3 seo.py tags tags.txt
   ```

Fix what it flags, run the description through `/yt-human`, and hand over both blocks ready to
paste. End with: **use it, or another pass?**
