---
name: yt-thumb
description: >-
  Makes three test thumbnails from the creator's own video: picks the sharpest
  frames, adds up to four big words, saves each at 1280x720 under 2 MB, ready
  for YouTube Studio's Test & compare. Use for "make me thumbnails",
  "thumbnail ideas", "thumbnails to test".
---

# yt-thumb

Needs ffmpeg (`ffmpeg -version`). If missing, say how to install it (Mac: `brew install ffmpeg`,
Windows: `winget install ffmpeg`) and stop.

1. **Frames.** Ask for the video file, then:

   ```bash
   python3 thumbs.py frames video.mp4 --count 12 --out frames
   ```

   Look at the frames and pick three that show different things: a face with a clear feeling, the
   result, the moment just before something happens.
2. **Words.** For each, three words (four at most) that add to the title rather than repeat it.
   Three different ideas, so the test teaches you something. Check each pairing with
   `python3 ../yt-title/titles.py check "the title" --thumb "THE WORDS"`.
3. **Make them:**

   ```bash
   python3 thumbs.py make frames/frame-02m14s.jpg "IT WAS THE GRIND" -o thumb-a.jpg
   ```

   `--side right` moves the words, `--color "#FFFFFF"` changes their colour. Look at each result
   and redo any where the words cover the face.
4. **Check** and hand over:

   ```bash
   python3 thumbs.py check thumb-a.jpg thumb-b.jpg thumb-c.jpg
   ```

   Tell them: in Studio open the video, **Thumbnail**, **Test & compare**, add all three. YouTube
   shows each to part of the audience and keeps the one with the most watch time.

This skill uploads nothing. End with: **use these, or another pass?**
