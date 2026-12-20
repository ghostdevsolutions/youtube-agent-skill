#!/usr/bin/env python3
"""outliers.py - which videos in your niche beat their OWN channel's usual numbers, and what title shape they used.

  python3 outliers.py videos.tsv [--top 10] [--min 2.0] [--md ideas.md]

Input, one video a line, as a TSV or CSV with a header:
    channel   views   title   url
or a JSON list: [{"channel": "...", "views": 412000, "title": "...", "url": "..."}]
(`yt-dlp --flat-playlist -J <channel url>` gets you most of the way there.)
Views can be 12,400 or 12.4K or 1.2M.

Raw views rank channel size, not ideas. So every video is scored as a multiple of its own channel's
median. That needs at least four videos per channel; thinner channels are listed and left out.
The formula column matches the title against yt-title's formulas: it describes the words, not why
the video worked.
Plain Python 3, no installs. Sends nothing anywhere.
"""
import argparse
import csv
import json
import os
import re
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_VIDEOS = 4


def title_formulas():
    path = os.path.join(HERE, "..", "yt-title", "titles.json")
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        return json.load(f)["formulas"]


def formula_of(title, fs):
    for f in fs:
        if any(re.search(p, title, re.I) for p in f["match"]):
            return f["name"]
    return ""


def views(s):
    if isinstance(s, (int, float)):
        return int(s)
    s = str(s).strip().upper().replace(",", "").replace(" ", "").replace("VIEWS", "")
    mult = {"K": 1_000, "M": 1_000_000, "B": 1_000_000_000}.get(s[-1:], 1)
    try:
        return int(float(s[:-1] if mult > 1 else s) * mult)
    except ValueError:
        return None


def short(n):
    for unit, size in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if n >= size:
            return f"{n / size:.1f}".rstrip("0").rstrip(".") + unit
    return str(int(n))


def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        if path.lower().endswith(".json"):
            data = json.load(f)
            rows = data.get("videos", []) if isinstance(data, dict) else data
        else:
            sample = f.read(2048)
            f.seek(0)
            rows = list(csv.DictReader(f, delimiter="\t" if "\t" in sample else ","))
    out, skipped = [], 0
    for r in rows:
        r = {str(k or "").strip().lower(): (v.strip() if isinstance(v, str) else v) for k, v in r.items()}
        v = views(r.get("views", ""))
        if not r.get("channel") or v is None:
            skipped += 1
            continue
        out.append({"channel": r["channel"], "views": v, "title": r.get("title") or "", "url": r.get("url") or ""})
    return out, skipped


def main():
    ap = argparse.ArgumentParser(description="Rank videos against their own channel.")
    ap.add_argument("file")
    ap.add_argument("--top", type=int, default=10)
    ap.add_argument("--min", type=float, default=1.5, help="only show videos at this multiple or higher")
    ap.add_argument("--md", help="also save the table as markdown")
    args = ap.parse_args()
    vids, skipped = load(args.file)
    by = {}
    for v in vids:
        by.setdefault(v["channel"], []).append(v)
    fs = title_formulas()
    ranked, thin = [], []
    for ch, vs in by.items():
        if len(vs) < MIN_VIDEOS:
            thin.append(f"{ch} ({len(vs)})")
            continue
        med = statistics.median(v["views"] for v in vs) or 1
        ranked += [{**v, "median": med, "x": v["views"] / med, "formula": formula_of(v["title"], fs)} for v in vs]
    if not ranked:
        sys.exit(f"no channel has {MIN_VIDEOS} or more videos in the file")
    top = sorted((v for v in ranked if v["x"] >= args.min), key=lambda v: -v["x"])[:args.top]
    print(f"{'x':>6}  {'views':>7}  {'usual':>7}  channel / title")
    for v in top:
        print(f"{v['x']:>5.1f}x  {short(v['views']):>7}  {short(v['median']):>7}  {v['channel']} / {v['title']}"
              + (f"\n{'':>26}formula: {v['formula']}" if v["formula"] else ""))
    if not top:
        print(f"   nothing at {args.min}x or better: collect more videos per channel or lower --min")
    counts = {}
    for v in top:
        if v["formula"]:
            counts[v["formula"]] = counts.get(v["formula"], 0) + 1
    if counts:
        print("\nTitle shapes among the outliers: "
              + ", ".join(f"{f} ({n})" for f, n in sorted(counts.items(), key=lambda x: -x[1])))
    print(f"\n{len(ranked)} videos from {len(by) - len(thin)} channels"
          + (f"; left out, under {MIN_VIDEOS} videos: {', '.join(thin)}" if thin else "")
          + (f"; {skipped} rows without channel or views" if skipped else ""))
    if args.md:
        with open(args.md, "w", encoding="utf-8") as f:
            f.write("# Outliers in your niche\n\n| times usual | views | channel | title | formula |\n|---|---|---|---|---|\n")
            for v in top:
                t = f"[{v['title']}]({v['url']})" if v["url"] else v["title"]
                f.write(f"| {v['x']:.1f}x | {short(v['views'])} | {v['channel']} | {t} | {v['formula']} |\n")
        print(f"saved {args.md}")


if __name__ == "__main__":
    main()
