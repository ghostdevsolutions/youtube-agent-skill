#!/usr/bin/env python3
"""seo.py - check a description and tags against YouTube's own limits before you paste them.

  python3 seo.py description description.txt [--length 12:48] [--words "main phrase, second phrase"]
      Length, < and > (not allowed), what shows before "...more", whether your search words are
      in it, hashtags, and the chapter list (via the same rules yt-chapters uses).

  python3 seo.py tags tags.txt           (or: tags "video editing, capcut, beginners")
      Tags: 500 characters in all, counted the way YouTube counts them.

Plain Python 3, no installs. Sends nothing anywhere.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-lib"))
import ytlib  # noqa: E402

DESC_MAX = 5000      # YouTube's description limit
PREVIEW = 150        # about what search and the watch page show before "...more"
TAGS_MAX = 500       # all tags together
HASHTAGS_SHOWN = 3   # the first three show above the title
HASHTAGS_MAX = 60    # past this YouTube ignores every hashtag on the video


def read(arg):
    if os.path.isfile(arg):
        with open(arg, encoding="utf-8-sig") as f:
            return f.read()
    return arg


def description(text, length, words):
    bad = 0
    n = len(text)
    print(f"{n} characters" + (f": YouTube takes {DESC_MAX} at most" if n > DESC_MAX else ""))
    bad += n > DESC_MAX
    if "<" in text or ">" in text:
        print("!! YouTube does not allow < or > in a description")
        bad += 1
    preview = " ".join(text.strip().split())[:PREVIEW]
    print(f'\nShown before "...more":\n   {preview}...')
    missing = [w for w in words if w.lower() not in preview.lower()]
    for w in missing:
        print(f'-- "{w}" is not in the first {PREVIEW} characters, where search and viewers see it')
    if words and not missing:
        print(f"ok all {len(words)} search words are up front")
    tags = re.findall(r"(?<![\w#])#(\w+)", text)
    print(f"\n{len(tags)} hashtags" + (f": the first {HASHTAGS_SHOWN} show above the title "
                                       f"({', '.join('#' + t for t in tags[:HASHTAGS_SHOWN])})" if tags else ""))
    if len(tags) > HASHTAGS_MAX:
        print(f"!! over {HASHTAGS_MAX}: YouTube ignores every hashtag on the video")
        bad += 1
    elif len(tags) > 15:
        print("-- more than 15 reads as spam; 3 is plenty")
    print("\nChapters:")
    chapters = ytlib.parse_chapters(text)
    if not chapters:
        print('-- none (lines like "0:00 Intro"); chapters can show up in search on their own')
    else:
        for t, name in chapters:
            print(f"   {ytlib.clock(t):>7}  {name}")
        problems = ytlib.chapter_problems(chapters, length)
        for p in problems:
            print(f"!! {p}")
        if not problems:
            print(f"ok {len(chapters)} chapters, YouTube will show them")
        bad += len(problems)
    return 1 if bad else 0


def tags(raw):
    items = [t.strip() for t in re.split(r"[,\n]", raw) if t.strip()]
    total = sum(len(t) + (2 if " " in t else 0) for t in items) + max(0, len(items) - 1)  # spaced tags get quotes
    print(f"{len(items)} tags, {total} characters as YouTube counts them (limit {TAGS_MAX})")
    if total > TAGS_MAX:
        print(f"!! {total - TAGS_MAX} characters over: cut the weakest")
        return 1
    print("ok")
    return 0


def main():
    ap = argparse.ArgumentParser(description="Check a YouTube description and tags.")
    sub = ap.add_subparsers(dest="cmd")
    d = sub.add_parser("description")
    d.add_argument("file")
    d.add_argument("--length")
    d.add_argument("--words")
    t = sub.add_parser("tags")
    t.add_argument("tags")
    args = ap.parse_args()
    if args.cmd == "description":
        words = [w.strip() for w in (args.words or "").split(",") if w.strip()]
        sys.exit(description(read(args.file), ytlib.secs(args.length) if args.length else None, words))
    if args.cmd == "tags":
        sys.exit(tags(read(args.tags)))
    print(__doc__.strip())


if __name__ == "__main__":
    main()
