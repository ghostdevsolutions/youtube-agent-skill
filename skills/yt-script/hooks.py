#!/usr/bin/env python3
"""hooks.py - score a video's opening line before you record it.

  python3 hooks.py score hooks.txt            one opening a line, ranked best first
  python3 hooks.py score --hook "one line"    a single opening
  python3 hooks.py formulas                   the hook formulas, with an example each

Five checks, 0-100 each: SPECIFIC (numbers, names, dates), YOU (talks to the viewer), STAKES (what
it costs them), GAP (a question left open) and LENGTH (9-24 words, about ten seconds spoken). The
total is 60% the average and 40% the weakest check, because an opening leaks at its weakest point
and an average hides that.

What it can tell you: a flat, generic opening from a sharp one. What it can't: which of two good
openings will win. A low score means look again. A high score is not a promise.
Plain Python 3, no installs. Sends nothing anywhere.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "hooks.json"), encoding="utf-8") as _f:
    FORMULAS = json.load(_f)["hooks"]

FILLER = {"basically", "actually", "literally", "just", "really", "very", "so", "kind", "sort", "like",
          "guys", "hey", "welcome", "today", "video", "subscribe", "channel"}
VAGUE = {"amazing", "incredible", "insane", "crazy", "huge", "massive", "game", "changer", "secret",
         "powerful", "ultimate", "best", "revolutionary", "mind", "blowing", "unbelievable"}
CONCRETE = re.compile(r"\b(\d[\d,.]*\s?(%|k|m|x|s|h)?|\$\d|\d+\s?(second|minute|hour|day|week|month|year)s?)\b", re.I)
YOU = re.compile(r"\b(you|your|you're|youre|yourself)\b", re.I)
STAKE = re.compile(r"\b(lose|lost|wasting|waste|quit|fail|broke|cost|risk|before|stop|never|die|dying|dead)\b", re.I)
GAP = re.compile(r"\b(why|how|what|which|until|before|but|nobody|almost|except|reason|actually)\b", re.I)

FIX = {
    "SPECIFIC": "trade one adjective for a number, a name or a date",
    "YOU": "say 'you' in the first six words",
    "STAKES": "say what it costs them to keep doing it the old way",
    "GAP": "cut the half of the sentence that answers its own question",
    "LENGTH": "9 to 24 words: read it aloud and stop where your breath runs out",
}


def words(t):
    return re.findall(r"[a-z0-9'%$.]+", t.lower())


def specific(t):
    w = words(t)
    if not w:
        return 0
    s = 34 + 22 * len(CONCRETE.findall(t)) - 16 * sum(x in VAGUE for x in w) - 5 * sum(x in FILLER for x in w)
    s += min(18, 6 * sum(1 for x in t.split()[1:] if x[:1].isupper()))  # named things mid-sentence
    return max(0, min(100, s))


def you(t):
    first = 30 if YOU.search(" ".join(t.split()[:6])) else 0
    return max(0, min(100, 26 + 20 * len(YOU.findall(t)) + first))


def stakes(t):
    return max(0, min(100, 22 + 26 * len(STAKE.findall(t)) + (14 if CONCRETE.search(t) else 0)))


def gap(t):
    q = 18 if t.strip().endswith("?") else 0
    closed = -18 if re.search(r"\b(because|so that|which means)\b", t, re.I) else 0
    return max(0, min(100, 24 + 17 * len(GAP.findall(t)) + q + closed))


def length(t):
    n = len(words(t))
    if n == 0:
        return 0
    if 9 <= n <= 24:
        return 100
    return max(30, 100 - (9 - n) * 11) if n < 9 else max(10, 100 - (n - 24) * 7)


CHECKS = [("SPECIFIC", specific), ("YOU", you), ("STAKES", stakes), ("GAP", gap), ("LENGTH", length)]


def classify(text, formulas=None):
    """The formula whose patterns match the text most. Shared with yt-ideas for titles."""
    best, hits = None, 0
    for f in formulas or FORMULAS:
        n = sum(1 for p in f.get("match", []) if re.search(p, text, re.I))
        if n > hits:
            best, hits = f, n
    return (best["name"] if best else None), hits


def score(t):
    parts = {name: fn(t) for name, fn in CHECKS}
    vals = list(parts.values())
    total = round(0.6 * sum(vals) / len(vals) + 0.4 * min(vals))
    formula, _ = classify(t)
    return {"hook": t.strip(), "checks": parts, "score": total,
            "band": "STRONG" if total >= 55 else "OK" if total >= 38 else "WEAK", "formula": formula}


def show(r):
    print(f"\n  {r['hook']}")
    for k, v in r["checks"].items():
        print(f"    {k:<9} {v:3d}  {'#' * (v // 5)}")
    print(f"    {'SCORE':<9} {r['score']:3d}  {r['band']}")
    print(f"    formula   {r['formula'] or 'none matched: that usually means a summary, not a hook'}")
    low = min(r["checks"], key=r["checks"].get)
    print(f"    fix       {low}: {FIX[low]}")


def main():
    ap = argparse.ArgumentParser(description="Score video openings.")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("score")
    s.add_argument("file", nargs="?")
    s.add_argument("--hook")
    s.add_argument("--json", action="store_true")
    sub.add_parser("formulas")
    args = ap.parse_args()
    if args.cmd == "formulas":
        for f in FORMULAS:
            print(f"  {f['name']:<24} e.g. {f['example']}")
        return
    if args.cmd != "score" or not (args.hook or args.file):
        print(__doc__.strip())
        return
    if args.hook:
        lines = [args.hook]
    else:
        with open(args.file, encoding="utf-8") as f:
            lines = [l for l in f.read().splitlines() if l.strip()]
    rows = sorted((score(l) for l in lines), key=lambda r: -r["score"])
    if args.json:
        print(json.dumps(rows, indent=1))
        return
    for r in rows:
        show(r)
    if len(rows) > 1:
        print(f"\n  best: {rows[0]['hook']}  ({rows[0]['score']}, {rows[0]['band']})\n")


if __name__ == "__main__":
    main()
