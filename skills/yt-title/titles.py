#!/usr/bin/env python3
"""titles.py - the title formulas, and a check of each title (with its thumbnail text) before you publish.

  python3 titles.py formulas                         the thirty formulas, with an example each
  python3 titles.py check titles.txt                 one title a line, ranked best first
  python3 titles.py check "My Title" --thumb "IT WORKED"
  python3 titles.py check titles.txt --thumb "IT WORKED" --json

The title and the thumbnail text are one unit: when they say the same words, half the space people
look at before they click is wasted. --thumb checks that.

What it checks: YouTube refuses titles over 100 characters and the characters < and >. Search on a
desktop and most phones cut near 60, and a phone's home feed shows about 40, so the subject has to be
up front. More than two words in capitals reads as shouting. Hype words lose to a number, a name or
a date. The same title twice is flagged.
Plain Python 3, no installs. Sends nothing anywhere.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIMIT, CUT, FEED = 100, 60, 40
HYPE = {"amazing", "incredible", "insane", "crazy", "huge", "massive", "ultimate", "best", "powerful",
        "secret", "revolutionary", "mindblowing", "epic", "perfect", "complete", "everything", "unbelievable"}
STOP = {"the", "a", "an", "of", "for", "to", "in", "on", "and", "or", "is", "are", "with", "your", "you",
        "my", "i", "this", "that", "it", "how", "what", "why"}


def formulas():
    with open(os.path.join(HERE, "titles.json"), encoding="utf-8") as f:
        return json.load(f)["formulas"]


def words(t):
    return re.findall(r"[a-z0-9']+", t.lower())


def formula_of(title, fs):
    for f in fs:
        if any(re.search(p, title, re.I) for p in f["match"]):
            return f["name"]
    return None


def check(title, thumb, fs):
    t, issues, good, refused = title.strip(), [], [], False
    n = len(t)
    if n > LIMIT:
        refused = True
        issues.append(f"{n} characters: YouTube takes {LIMIT} at most")
    elif n > CUT:
        issues.append(f'{n} characters: search cuts it near {CUT} ("{t[:CUT - 3].rstrip()}...")')
    else:
        good.append(f"{n} characters, fits before the cut")
    if FEED < n <= LIMIT:
        head = t[:FEED].rsplit(" ", 1)[0]
        issues.append(f'a phone feed may show only "{head}...": is the subject in there?')
    if "<" in t or ">" in t:
        refused = True
        issues.append("YouTube does not allow < or > in a title")
    caps = [w for w in re.findall(r"[A-Za-z']+", t) if len(w) > 2 and w.isupper()]
    if len(caps) > 2:
        issues.append(f"{len(caps)} words in capitals reads as shouting: {' '.join(caps)}")
    hype = sorted({w for w in words(t) if w in HYPE})
    if hype:
        issues.append(f"{', '.join(hype)}: swap for a number, a name or a date")
    if re.search(r"\d", t):
        good.append("has a number")
    if re.search(r"[!?]{2,}", t):
        issues.append("repeated ! or ?")
    if t and not [w for w in words(t)[:3] if w not in STOP]:
        issues.append("the first three words are all filler: move the subject forward")
    if thumb:
        shared = (set(words(t)) - STOP) & (set(words(thumb)) - STOP)
        if shared:
            issues.append(f"thumbnail repeats the title ({', '.join(sorted(shared))}): it should add, not echo")
        else:
            good.append("thumbnail adds words the title doesn't have")
        if len(thumb.split()) > 3:
            issues.append(f"{len(thumb.split())} words on the thumbnail: three reads at feed size, four is the limit")
    formula = formula_of(t, fs)
    if formula:
        good.append(f"formula: {formula}")
    score = max(0, min(100, 80 - 15 * len(issues) + 4 * len(good)))
    return {"title": t, "chars": n, "score": 0 if refused else score, "refused": refused,
            "issues": issues, "good": good}


def read_titles(arg):
    if arg == "-":
        return [l.rstrip("\n") for l in sys.stdin if l.strip()]
    if os.path.isfile(arg):
        with open(arg, encoding="utf-8") as f:
            return [l.rstrip("\n") for l in f if l.strip()]
    return [arg]


def main():
    ap = argparse.ArgumentParser(description="Title formulas and checks.")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("formulas")
    c = sub.add_parser("check")
    c.add_argument("titles", help="a file, one title a line; a single title in quotes; or - for stdin")
    c.add_argument("--thumb", help="the words on the thumbnail")
    c.add_argument("--json", action="store_true")
    args = ap.parse_args()
    fs = formulas()
    if args.cmd == "formulas":
        for i, f in enumerate(fs, 1):
            print(f"{i:>2}  {f['name']:<34} e.g. {f['example']}")
        return 0
    if args.cmd != "check":
        print(__doc__.strip())
        return 0
    titles = read_titles(args.titles)
    rows, seen = [], {}
    for i, t in enumerate(titles, 1):
        r = check(t, args.thumb, fs)
        key = t.strip().lower()
        if key in seen:
            r["issues"].append(f"same as title {seen[key]}")
        seen.setdefault(key, i)
        rows.append(r)
    rows.sort(key=lambda r: -r["score"])
    if args.json:
        print(json.dumps(rows, indent=1))
    else:
        for r in rows:
            mark = "!!" if r["refused"] else "ok" if not r["issues"] else "--"
            print(f'\n{mark} {r["score"]:>3}  {r["title"]}')
            for m in r["issues"]:
                print(f"         x  {m}")
            for m in r["good"]:
                print(f"         +  {m}")
        refused = sum(r["refused"] for r in rows)
        print(f"\n{len(rows)} titles, {refused} YouTube would refuse, {sum(1 for r in rows if r['chars'] > CUT)} cut in search")
    return 1 if any(r["refused"] for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
