#!/usr/bin/env python3
"""thumbs.py - thumbnails from your own footage: pick the best frames, add a few big words, check the file.

  python3 thumbs.py frames video.mp4 [--count 12] [--out frames]
      Samples frames across the video at 1280x720, drops dark, washed-out and blurry ones, keeps the
      best --count and names each by its time (frame-02m14s.jpg).

  python3 thumbs.py make frame.jpg "THREE BIG WORDS" -o thumb-a.jpg [--color "#FFD60A"] [--side left|right]
      Puts up to four words on the frame in heavy outlined type and saves a 1280x720 JPEG under 2 MB.

  python3 thumbs.py check thumb-a.jpg [thumb-b.jpg ...]
      Checks each file against YouTube's rules: 16:9, at least 640 wide, under 2 MB, a format it takes.

Needs ffmpeg and ffprobe. Text is drawn by Chrome, Edge or Chromium running headless on a blank
profile (nothing of yours is opened), or by ffmpeg's drawtext if there is no browser.
Plain Python 3 otherwise. Sends nothing anywhere.
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-lib"))
import ytlib  # noqa: E402
from ytlib import need, run, has_filter  # noqa: E402

W, H = 1280, 720
MAX_BYTES = 2 * 1024 * 1024
MAX_WORDS = 4
FIT = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}"


def probe(path):
    r = run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,codec_type",
             "-of", "json", path])
    if r.returncode:
        sys.exit(f"cannot read {path}: {r.stderr.strip()[:200]}")
    return json.loads(r.stdout)


def stamp(t):
    t = int(round(t))
    return f"{t // 60:02d}m{t % 60:02d}s"


def frames(video, count, out):
    need("ffmpeg"); need("ffprobe")
    length = float(probe(video).get("format", {}).get("duration") or 0)
    if length <= 0:
        sys.exit("could not read the video length")
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="thumbs-")
    n = max(count * 3, 12)
    lo, hi = length * 0.03, length * 0.97
    measure = has_filter("blurdetect") and has_filter("signalstats")
    found = []
    for i in range(n):
        t = lo + (hi - lo) / n * (i + 0.5)
        dst = os.path.join(tmp, f"c{i:03d}.jpg")
        vf = FIT + (",blurdetect,signalstats,metadata=print:file=-" if measure else "")
        r = run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", video, "-frames:v", "1", "-vf", vf,
                 "-q:v", "2", "-y", dst])
        if r.returncode or not os.path.exists(dst):
            continue
        blur = re.search(r"lavfi\.blur=([\d.]+)", r.stdout)
        luma = re.search(r"lavfi\.signalstats\.YAVG=([\d.]+)", r.stdout)
        found.append({"t": t, "path": dst, "blur": float(blur.group(1)) if blur else 0.0,
                      "luma": float(luma.group(1)) if luma else 128.0})
    if not found:
        sys.exit("no frames could be read from the video")

    def quality(c):  # sharp, neither too dark nor washed out
        return -c["blur"] - 4 * max(0.0, 60 - c["luma"]) / 60 - 2 * max(0.0, c["luma"] - 215) / 40

    keep = sorted(sorted(found, key=quality, reverse=True)[:count], key=lambda c: c["t"])
    for c in keep:
        dst = os.path.join(out, f"frame-{stamp(c['t'])}.jpg")
        shutil.move(c["path"], dst)
        print(f"{dst}   at {stamp(c['t'])}"
              + (f"   sharpness {max(0, 10 - c['blur']):.1f}  brightness {c['luma']:.0f}" if measure else ""))
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"\n{len(keep)} frames in {out}/ from {len(found)} looked at. Pick a clear face, a result, or the moment before.")


def page(frame_path, text, color, side):
    with open(frame_path, "rb") as f:
        data = base64.b64encode(f.read()).decode()
    mime = "image/png" if frame_path.lower().endswith(".png") else "image/jpeg"
    ws = text.upper().split()
    lines = ws
    if len(ws) > 2:  # two lines, split where they come out closest in length
        cut = min(range(1, len(ws)), key=lambda k: max(len(" ".join(ws[:k])), len(" ".join(ws[k:]))))
        lines = [" ".join(ws[:cut]), " ".join(ws[cut:])]
    size = max(90, min(190, int(1150 / max(max(len(l) for l in lines), 1) * 1.55)))
    rows = "".join(f"<div>{l.replace('&', '&amp;').replace('<', '&lt;')}</div>" for l in lines)
    align = "flex-start" if side == "left" else "flex-end"
    shade = "to right" if side == "left" else "to left"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden;background:#000}}
.f{{position:absolute;inset:0;background:url(data:{mime};base64,{data}) center/cover}}
.s{{position:absolute;inset:0;background:linear-gradient({shade},rgba(0,0,0,.55),rgba(0,0,0,0) 60%)}}
.t{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;align-items:{align};
padding:0 64px;font-family:Impact,"Arial Black","Anton","Helvetica Neue",Arial,sans-serif;font-weight:900;
font-size:{size}px;line-height:.98;color:{color};text-align:{side};letter-spacing:1px;
-webkit-text-stroke:{max(6, size // 16)}px #000;paint-order:stroke fill;text-shadow:0 8px 24px rgba(0,0,0,.6)}}
</style></head><body><div class="f"></div><div class="s"></div><div class="t">{rows}</div></body></html>"""


def to_jpeg(src, dst):
    for q in (2, 4, 6, 9, 12):
        r = run(["ffmpeg", "-v", "error", "-i", src, "-vf", FIT, "-q:v", str(q), "-y", dst])
        if r.returncode:
            sys.exit(f"ffmpeg could not write {dst}: {r.stderr.strip()[:200]}")
        if os.path.getsize(dst) < MAX_BYTES:
            return
    sys.exit(f"{dst} is still over 2 MB")


def make(frame_path, text, out, color, side):
    need("ffmpeg"); need("ffprobe")
    if not os.path.isfile(frame_path):
        sys.exit(f"no such frame: {frame_path}")
    n = len(text.split())
    if n == 0:
        sys.exit("give the words to put on it")
    if n > MAX_WORDS:
        sys.exit(f"{n} words: a thumbnail gets read in a second on a phone. {MAX_WORDS} at most, three is better")
    tmp = tempfile.mkdtemp(prefix="thumb-")
    try:
        html_path, png = os.path.join(tmp, "thumb.html"), os.path.join(tmp, "thumb.png")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(page(frame_path, text, color, side))
        if ytlib.screenshot(html_path, png, W, H):
            to_jpeg(png, out)
            print(f"{out}  ({os.path.getsize(out) // 1024} KB, {W}x{H})")
            return
        if has_filter("drawtext"):
            safe = text.upper().replace("\\", "\\\\").replace(":", "\\:").replace("'", "’")
            x = "64" if side == "left" else "w-tw-64"
            vf = f"{FIT},drawtext=text='{safe}':fontsize=150:fontcolor={color}:borderw=10:bordercolor=black:x={x}:y=(h-th)/2"
            r = run(["ffmpeg", "-v", "error", "-i", frame_path, "-vf", vf, "-q:v", "2", "-y", out])
            if r.returncode == 0:
                print(f"{out}  ({os.path.getsize(out) // 1024} KB, {W}x{H}, drawn by ffmpeg)")
                return
        sys.exit("could not draw the words: install Google Chrome (or set CHROME to its path), "
                 "or use an ffmpeg built with drawtext")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def check(paths):
    need("ffprobe")
    bad = 0
    for p in paths:
        if not os.path.isfile(p):
            print(f"!! {p}: not found")
            bad += 1
            continue
        notes = []
        if os.path.splitext(p)[1].lower() not in (".jpg", ".jpeg", ".png", ".gif", ".bmp"):
            notes.append("YouTube takes JPG, PNG, GIF or BMP")
        size = os.path.getsize(p)
        if size >= MAX_BYTES:
            notes.append(f"{size / 1048576:.1f} MB: YouTube takes under 2 MB")
        streams = [x for x in probe(p).get("streams", []) if x.get("width")]
        dims = "?"
        if streams:
            w, h = streams[0]["width"], streams[0]["height"]
            dims = f"{w}x{h}"
            if w < 640:
                notes.append(f"{w} wide: YouTube wants at least 640")
            if abs(w / h - 16 / 9) > 0.02:
                notes.append(f"{dims} is not 16:9: it gets black bars")
        else:
            notes.append("not an image ffprobe can read")
        bad += bool(notes)
        print(("ok " if not notes else "!! ") + f"{p}  {dims}, {size // 1024} KB")
        for n in notes:
            print(f"     {n}")
    return 1 if bad else 0


def main():
    ap = argparse.ArgumentParser(description="Thumbnails from your own video.")
    sub = ap.add_subparsers(dest="cmd")
    a = sub.add_parser("frames")
    a.add_argument("video")
    a.add_argument("--count", type=int, default=12)
    a.add_argument("--out", default="frames")
    b = sub.add_parser("make")
    b.add_argument("frame")
    b.add_argument("words")
    b.add_argument("-o", "--out", required=True)
    b.add_argument("--color", default="#FFD60A")
    b.add_argument("--side", choices=["left", "right"], default="left")
    c = sub.add_parser("check")
    c.add_argument("images", nargs="+")
    args = ap.parse_args()
    if args.cmd == "frames":
        frames(args.video, args.count, args.out)
    elif args.cmd == "make":
        make(args.frame, args.words, args.out, args.color, args.side)
    elif args.cmd == "check":
        sys.exit(check([p for g in args.images for p in (glob.glob(g) or [g])]))
    else:
        print(__doc__.strip())


if __name__ == "__main__":
    main()
