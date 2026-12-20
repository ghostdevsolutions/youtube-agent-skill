#!/usr/bin/env python3
"""chapters.py - draft YouTube chapters from a transcript, and check any chapter list against YouTube's rules.

  python3 chapters.py draft take.srt [--count 8]
      Finds the section breaks (the pauses you took, weighted by how much the vocabulary changes
      across them) and prints a chapter block. The names are topic words: rewrite every one.

  python3 chapters.py check description.txt [--length 12:48]
      Checks the chapter lines in a description: first at 0:00, at least three, each 10 s or longer,
      in order, none past the end. A list that breaks any rule silently shows no chapters at all.

Plain Python 3, no installs. Sends nothing anywhere.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-lib"))
import ytlib  # noqa: E402

STOP = set("the a an of for to in on and or is are was were be been with this that it as at by from "
           "you your i my we our they them he she but so if then than there here what which who how "
           "when where why not no yes do does did just really very like about into over out up down "
           "can could will would should have has had get got make made go going went one two "
           "gonna want thing things okay yeah right".split())


def keywords(text):
    return {w for w in re.findall(r"[a-z']{4,}", text.lower()) if w not in STOP and "'" not in w}


def draft(cues, count):
    length = cues[-1][1]
    candidates = []
    for i in range(1, len(cues)):
        pause = cues[i][0] - cues[i - 1][1]
        before = keywords(" ".join(c[2] for c in cues[max(0, i - 12):i]))
        after = keywords(" ".join(c[2] for c in cues[i:i + 12]))
        shift = 1 - len(before & after) / len(before | after) if (before | after) else 0
        candidates.append((pause * 1.6 + shift * 3.2, cues[i][0]))
    picked = [0.0]
    for _, t in sorted(candidates, reverse=True):
        if len(picked) >= count:
            break
        if all(abs(t - p) >= ytlib.CHAPTER_MIN for p in picked) and length - t >= ytlib.CHAPTER_MIN:
            picked.append(t)
    picked.sort()
    out = []
    for n, t in enumerate(picked):
        end = picked[n + 1] if n + 1 < len(picked) else length
        text = " ".join(c[2] for c in cues if t <= c[0] < end).lower()
        words = sorted(keywords(text), key=lambda w: -text.count(w))
        out.append((int(t), " ".join(w.capitalize() for w in words[:3]) or "Section"))
    return out, length


def report(chapters, length):
    for t, name in chapters:
        print(f"  {ytlib.clock(t)} {name}")
    problems = ytlib.chapter_problems(chapters, length)
    for p in problems:
        print(f"!! {p}")
    if not problems:
        print(f"\nok {len(chapters)} chapters, YouTube will show them")
    return 1 if problems else 0


def main():
    ap = argparse.ArgumentParser(description="Draft or check YouTube chapters.")
    sub = ap.add_subparsers(dest="cmd")
    d = sub.add_parser("draft")
    d.add_argument("transcript")
    d.add_argument("--count", type=int, default=7)
    c = sub.add_parser("check")
    c.add_argument("file")
    c.add_argument("--length")
    args = ap.parse_args()
    if args.cmd == "draft":
        cues = ytlib.load_transcript(args.transcript)
        if len(cues) < 6:
            sys.exit("too few lines in the transcript to find chapters")
        chapters, length = draft(cues, args.count)
        code = report(chapters, length)
        print("Draft names are topic words, not your words: rewrite each as the promise of that section.")
        sys.exit(code)
    if args.cmd == "check":
        text = open(args.file, encoding="utf-8-sig").read() if os.path.isfile(args.file) else args.file
        sys.exit(report(ytlib.parse_chapters(text), ytlib.secs(args.length) if args.length else None))
    print(__doc__.strip())


if __name__ == "__main__":
    main()
