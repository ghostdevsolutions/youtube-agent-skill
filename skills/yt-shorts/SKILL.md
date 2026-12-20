---
name: yt-shorts
description: >-
  Turns one long YouTube video into Shorts: finds the moments that stand on
  their own in the transcript, writes a new first line for each, then cuts
  them vertical (1080x1920) with captions burned in. Use for "make Shorts
  from this video", "clip my video", "repurpose this", "what should I clip".
---

# yt-shorts

A Short from a long video isn't just the best moment. It's a moment that **works without the video
around it**, which is a much smaller set.

Cutting needs ffmpeg (`ffmpeg -version`; Mac: `brew install ffmpeg`, Windows: `winget install ffmpeg`).
Picking and writing work without it.

1. **Get the transcript** (srt, vtt, or YouTube's "Show transcript" pasted into a text file) and,
   for cutting, the video file.

   ```bash
   python3 shorts.py lines take.srt
   ```

2. **Pick five**, 20 to 60 seconds each, where all three hold:
   - it opens on a complete thought (not "so", "and", or anything that needs the minute before);
   - something turns inside it: a claim, then the proof or the twist;
   - it ends on a line, not a trail-off.

   Show the five with times, first line and a one-line reason. Let them swap any out.
3. **Write for each:** a new first line if the original leans on context (score it with
   `python3 ../yt-script/hooks.py score --hook "..."`), on-screen text for the first two seconds in
   different words, and a title (`/yt-title`).
4. **Cut:**

   ```bash
   python3 shorts.py cut long.mp4 --start 4:12 --end 4:58 -o short-1.mp4 --srt take.srt
   ```

   If the speaker isn't centred, set `--x` (0 = left edge, 1 = right). Look at a frame of each and
   fix the crop.
5. **Check** all of them: `python3 shorts.py check short-*.mp4`

They upload. End with: **use these, or another pass?**
