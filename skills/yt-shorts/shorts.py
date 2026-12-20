#!/usr/bin/env python3
"""shorts.py - cut Shorts out of a long video: vertical 1080x1920 with captions burned in.

  python3 shorts.py lines take.srt
      The transcript with times, one line each, for picking moments.

  python3 shorts.py cut long.mp4 --start 4:12 --end 4:58 -o short-1.mp4 [--srt take.srt] [--x 0.5]
      Cuts 4:12 to 4:58, crops to 9:16 (--x 0 = left edge of the frame, 1 = right, 0.5 = middle),
      scales to 1080x1920 and burns in the captions for those seconds. Also writes short-1.srt next
      to it, shifted to start at 0:00, in case you'd rather upload captions than burn them.

  python3 shorts.py check short-1.mp4 [short-2.mp4 ...]
      Checks shape, length and sound.

Times can be 75, 1:15 or 00:01:15.5. Transcripts can be srt, vtt, whisper json or a pasted YouTube
transcript. Needs ffmpeg and ffprobe. Captions are drawn by a headless Chrome, Edge or Chromium on a
blank profile, or by ffmpeg's subtitles filter if there is no browser. Sends nothing anywhere.
"""
import argparse
import html
import json
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-lib"))
import ytlib  # noqa: E402
from ytlib import need, run, has_filter, secs, clock  # noqa: E402

W, H = 1080, 1920
SLOT = 240        # height of one caption strip
CAP_Y = 1300      # caption position: clear of the Shorts buttons and title at the bottom
SHORT_MIN, SHORT_MAX = 15, 60


def clip_cues(cues, start, end):
    return [(max(a, start) - start, min(b, end) - start, w) for a, b, w in cues if b > start and a < end]


def write_srt(cues, path):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, w) in enumerate(cues, 1):
            f.write(f"{i}\n{clock(a, True)} --> {clock(b, True)}\n{w}\n\n")


def caption_sheet(cues, tmp):
    """Every caption on one transparent image, one SLOT-high strip each."""
    rows = "".join(f'<div class="r"><span>{html.escape(w)}</span></div>' for _, _, w in cues)
    page = os.path.join(tmp, "captions.html")
    with open(page, "w", encoding="utf-8") as f:
        f.write(f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;background:transparent;width:{W}px}}
.r{{height:{SLOT}px;display:flex;align-items:center;justify-content:center;padding:0 70px;box-sizing:border-box}}
span{{font-family:"Arial Black","Helvetica Neue",Arial,sans-serif;font-weight:900;font-size:62px;line-height:1.12;
color:#fff;text-align:center;-webkit-text-stroke:10px #000;paint-order:stroke fill;
display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}
</style></head><body>{rows}</body></html>""")
    png = os.path.join(tmp, "captions.png")
    return png if ytlib.screenshot(page, png, W, SLOT * len(cues), transparent=True) else None


def cut(video, start, end, out, srt, x):
    need("ffmpeg"); need("ffprobe")
    if not os.path.isfile(video):
        sys.exit(f"no such video: {video}")
    a, b = secs(start), secs(end)
    if b <= a:
        sys.exit("--end has to come after --start")
    length = b - a
    if not SHORT_MIN <= length <= SHORT_MAX:
        print(f"note: {length:.0f} s long; aim for {SHORT_MIN} to {SHORT_MAX} s (YouTube takes Shorts up to 3 minutes)")
    x = min(1.0, max(0.0, x))
    frame = (f"crop=w=min(iw\\,ih*9/16):h=min(ih\\,iw*16/9):x=(iw-min(iw\\,ih*9/16))*{x:.3f}:y=(ih-min(ih\\,iw*16/9))/2,"
             f"scale={W}:{H},setsar=1")
    cues = clip_cues(ytlib.load_transcript(srt), a, b) if srt else []
    base = os.path.splitext(out)[0]
    if srt:
        write_srt(cues, base + ".srt")
    tmp = tempfile.mkdtemp(prefix="short-")
    try:
        inputs = ["-ss", f"{a:.3f}", "-t", f"{length:.3f}", "-i", video]
        graph, how = f"[0:v]{frame}[v]", "no captions"
        if cues:
            sheet = caption_sheet(cues, tmp)
            if sheet:
                inputs += ["-loop", "1", "-t", f"{length:.3f}", "-i", sheet]
                n = len(cues)
                parts = [f"[0:v]{frame}[v0]", f"[1:v]format=rgba,split={n}" + "".join(f"[s{i}]" for i in range(n))]
                for i, (ca, cb, _) in enumerate(cues):
                    parts.append(f"[s{i}]crop={W}:{SLOT}:0:{i * SLOT}[c{i}]")
                    parts.append(f"[v{i}][c{i}]overlay=0:{CAP_Y}:enable='between(t,{ca:.3f},{cb:.3f})'"
                                 + (f"[v{i + 1}]" if i < n - 1 else "[v]"))
                graph, how = ";".join(parts), f"{n} captions burned in"
            elif has_filter("subtitles"):
                clip = os.path.join(tmp, "clip.srt")
                write_srt(cues, clip)
                esc = clip.replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
                graph = (f"[0:v]{frame},subtitles='{esc}':force_style='Fontname=Arial Black,Fontsize=16,Outline=3,"
                         f"MarginV=110,Alignment=2'[v]")
                how = f"{len(cues)} captions burned in by ffmpeg"
            else:
                how = f"captions NOT burned in (no browser and no ffmpeg subtitles filter): upload {base}.srt in Studio"
        r = run(["ffmpeg", "-v", "error", *inputs, "-filter_complex", graph, "-map", "[v]", "-map", "0:a?",
                 "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30",
                 "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", "-shortest", "-y", out])
        if r.returncode:
            sys.exit(f"ffmpeg failed: {r.stderr.strip()[-400:]}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"{out}  {clock(a)} to {clock(b)}, {length:.0f} s, {W}x{H}, {how}")


def check(paths):
    need("ffprobe")
    bad = 0
    for p in paths:
        r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                 "-of", "json", p])
        if r.returncode:
            print(f"!! {p}: cannot read")
            bad += 1
            continue
        info = json.loads(r.stdout)
        streams = info.get("streams", [])
        v = next((s for s in streams if s.get("codec_type") == "video"), None)
        length = float(info.get("format", {}).get("duration", 0))
        fatal, notes = [], []
        if not v:
            fatal.append("no video stream")
        elif v["width"] >= v["height"]:
            fatal.append(f"{v['width']}x{v['height']} is not vertical")
        elif abs(v["width"] / v["height"] - 9 / 16) > 0.02:
            fatal.append(f"{v['width']}x{v['height']} is not 9:16")
        if length > 180:
            fatal.append(f"{length:.0f} s: over 3 minutes is not a Short")
        elif not SHORT_MIN <= length <= SHORT_MAX:
            notes.append(f"{length:.0f} s: outside {SHORT_MIN} to {SHORT_MAX} s")
        if not any(s.get("codec_type") == "audio" for s in streams):
            notes.append("no sound")
        bad += bool(fatal)
        dims = f"{v['width']}x{v['height']}" if v else "?"
        print(("!! " if fatal else "-- " if notes else "ok ") + f"{p}  {dims}, {length:.1f} s")
        for n in fatal + notes:
            print(f"     {n}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description="Cut Shorts out of a long video.")
    sub = ap.add_subparsers(dest="cmd")
    l = sub.add_parser("lines")
    l.add_argument("transcript")
    c = sub.add_parser("cut")
    c.add_argument("video")
    c.add_argument("--start", required=True)
    c.add_argument("--end", required=True)
    c.add_argument("-o", "--out", required=True)
    c.add_argument("--srt")
    c.add_argument("--x", type=float, default=0.5)
    k = sub.add_parser("check")
    k.add_argument("videos", nargs="+")
    args = ap.parse_args()
    if args.cmd == "lines":
        for a, _, w in ytlib.load_transcript(args.transcript):
            print(f"{clock(a):>7}  {w}")
    elif args.cmd == "cut":
        cut(args.video, args.start, args.end, args.out, args.srt, args.x)
    elif args.cmd == "check":
        sys.exit(check(args.videos))
    else:
        print(__doc__.strip())


if __name__ == "__main__":
    main()
