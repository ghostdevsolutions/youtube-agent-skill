#!/usr/bin/env python3
"""retention.py - find where viewers leave a video, what was being said right then, and keep notes.

  python3 retention.py read curve.txt [--transcript take.srt] [--length 12:48] [--top 3]
      The audience-retention graph, in either form:
        - points you read off the graph, one a line: "0:42 61%" or "42,61"
        - Studio's own export (Engagement, audience retention chart, download). When its position
          column is a share of the video rather than seconds, pass --length.
      Reports four things, because each has a different fix:
        HOOK    what the first 30 seconds lost
        DROPS   moments where the curve falls much faster than its own usual slide
        REWATCH spikes where people skipped back
        SLIDE   the steady loss across the middle

  python3 retention.py note "Video title" 0:42 "why they left" "the fix"
      Adds one finding to ~/.claude/youtube/retention-notes.md. yt-script reads it before writing.

Plain Python 3, no installs. Sends nothing anywhere.
"""
import argparse
import datetime
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-lib"))
import ytlib  # noqa: E402

NOTES = os.path.join(os.path.expanduser("~"), ".claude", "youtube", "retention-notes.md")
INTRO = 30  # seconds
NUMBER = re.compile(r"\d+:\d{2}(?::\d{2})?(?:\.\d+)?|\d+(?:\.\d+)?")


def read_curve(path, length):
    rows = []
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            found = NUMBER.findall(line)
            if len(found) >= 2:
                rows.append((found[0], float(found[1])))
    if len(rows) < 3:
        sys.exit("need at least three points on the curve")
    timed = any(":" in x for x, _ in rows)
    xs = [ytlib.secs(x) for x, _ in rows]
    ys = [y for _, y in rows]
    if max(ys) <= 2:  # retention written as a fraction (0.85) rather than a percent
        ys = [y * 100 for y in ys]
    if not timed and max(xs) <= 100.5 and path.lower().endswith(".csv"):
        # Studio's export gives position as a share of the video: 0-1 or 0-100.
        if not length:
            sys.exit("this export gives position as a share of the video: pass --length, e.g. --length 12:48")
        scale = 1.0 if max(xs) <= 1.0 else 100.0
        xs = [x / scale * length for x in xs]
    curve = {}
    for x, y in zip(xs, ys):
        curve.setdefault(round(x, 3), y)
    return sorted(curve.items())


def analyse(curve):
    steps = [{"a": t0, "b": t1, "from": p0, "to": p1, "rate": (p0 - p1) / max(t1 - t0, 0.001) * 10}
             for (t0, p0), (t1, p1) in zip(curve, curve[1:])]
    body = sorted(s["rate"] for s in steps if s["a"] >= INTRO and s["rate"] > 0) or [0.0]
    typical = body[len(body) // 2]  # this video's usual loss per 10 s
    steep = max(3 * typical, 1.5)
    drops, cur = [], None
    for i, s in enumerate(steps):
        if s["a"] >= INTRO and s["rate"] >= steep:
            if cur and abs(cur["b"] - s["a"]) < 1e-6:
                cur.update(b=s["b"], to=s["to"])
            else:
                cur = dict(s, rose=0.0)
                # falling back after a rewatch spike is not people leaving
                j = i - 1
                while j >= 0 and steps[j]["to"] > steps[j]["from"]:
                    cur["rose"] += steps[j]["to"] - steps[j]["from"]
                    j -= 1
                drops.append(cur)
        else:
            cur = None
    for d in drops:
        d["lost"] = d["from"] - d["to"] - d["rose"]
        d["rate"] = (d["from"] - d["to"]) / max(d["b"] - d["a"], 0.001) * 10
    drops = sorted((d for d in drops if d["lost"] >= 1.0), key=lambda d: d["lost"] * d["rate"], reverse=True)
    spikes, up = [], None
    for s in steps:
        if s["to"] > s["from"]:
            if up and abs(up["b"] - s["a"]) < 1e-6:
                up.update(b=s["b"], to=s["to"])
            else:
                up = dict(s)
                spikes.append(up)
        else:
            up = None
    spikes = sorted((s for s in spikes if s["to"] - s["from"] >= 1.0), key=lambda s: s["from"] - s["to"])
    hook = curve[0][1] - min(p for t, p in curve if t <= INTRO)
    return hook, drops, spikes, typical


def read(args):
    curve = read_curve(args.curve, ytlib.secs(args.length) if args.length else None)
    cues = ytlib.load_transcript(args.transcript) if args.transcript else []
    hook, drops, spikes, typical = analyse(curve)

    def said(a, b, prefix="\n   said: "):
        if not cues:
            return ""
        return f'{prefix}"{ytlib.said_between(cues, a, b) or "(nothing in the transcript here)"}"'

    end = curve[-1]
    print(f"{len(curve)} points, {ytlib.clock(curve[0][0])} to {ytlib.clock(end[0])}; "
          f"{end[1]:.0f}% still watching at the end")
    verdict = "healthy" if hook < 25 else "leaking" if hook < 40 else "severe"
    print(f"\nHOOK     {hook:.0f} points gone in the first {INTRO} s [{verdict}]. "
          f"Under 25 is healthy; if not, fix the opening before anything else.")
    print("\nDROPS    the moments people left" if drops else "\nDROPS    none: the loss is all slide, not moments")
    for i, d in enumerate(drops[:args.top], 1):
        sharp = d["rate"] / typical if typical > 0 else 0
        print(f"\n{i}. {ytlib.clock(d['a'])} to {ytlib.clock(d['b'])}: {d['from']:.0f}% to {d['to']:.0f}% "
              f"(-{d['lost']:.0f} points" + (f", {sharp:.1f}x the usual slide" if sharp >= 1.5 else "") + ")"
              + said(d["a"], d["b"]))
    if spikes:
        print("\nREWATCH  the line goes up: people skipped back to see this again")
        for s in spikes[:3]:
            print(f"   {ytlib.clock(s['a'])} to {ytlib.clock(s['b'])}: +{s['to'] - s['from']:.0f} points"
                  + said(s["a"], s["b"], prefix="  "))
    print(f"\nSLIDE    {typical * 6:.1f} points a minute across the middle. "
          f"A steep, even slide is pacing: cut the middle, don't rewrite it.")


def note(args):
    os.makedirs(os.path.dirname(NOTES), exist_ok=True)
    new = not os.path.exists(NOTES)
    with open(NOTES, "a", encoding="utf-8") as f:
        if new:
            f.write("# Retention notes\n\nWhere viewers left, why, and the fix. yt-script reads this before every script.\n")
        f.write(f"\n- **{datetime.date.today().isoformat()}, {args.title}, {args.at}:** "
                f"{args.why.rstrip('.')}. Fix: {args.fix.rstrip('.')}.\n")
    print(f"added to {NOTES}")


def main():
    ap = argparse.ArgumentParser(description="Find where viewers leave.")
    sub = ap.add_subparsers(dest="cmd")
    r = sub.add_parser("read")
    r.add_argument("curve")
    r.add_argument("--transcript", "--srt")
    r.add_argument("--length")
    r.add_argument("--top", type=int, default=3)
    n = sub.add_parser("note")
    for name in ("title", "at", "why", "fix"):
        n.add_argument(name)
    args = ap.parse_args()
    if args.cmd == "read":
        read(args)
    elif args.cmd == "note":
        note(args)
    else:
        print(__doc__.strip())


if __name__ == "__main__":
    main()
