#!/usr/bin/env python3
"""cuts.py - turn a recording's transcript into a cut list (an edit decision list).

  python3 cuts.py take.srt                srt, vtt, whisper json or a pasted YouTube transcript
  python3 cuts.py take.srt --gap 0.35     count pauses over 0.35 s as dead air (default 0.45)
  python3 cuts.py take.srt --json

Three kinds of cut, in timeline order:
  PAUSE    silence between lines longer than --gap, trimmed from the middle so both sides keep a breath
  FILLER   a line that is nothing but "um", "so yeah", "basically"
  RETAKE   a sentence started twice: the first attempt goes

It only prints the list. Nothing touches your media: apply the cuts in your editor.
Plain Python 3, no installs. Sends nothing anywhere.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "yt-lib"))
import ytlib  # noqa: E402

FILLER = re.compile(r"^[\s,.!?-]*((um+|uh+|er+|ah+|hmm+|so|okay|ok|right|yeah|like|anyway|basically|"
                    r"actually|you know|i mean|let me see|hold on|where was i)[\s,.!?-]*)+$", re.I)


def opening(text, n=5):
    return re.sub(r"[^a-z ]", "", text.lower()).split()[:n]


def find_cuts(cues, gap):
    cuts, last_speech = [], None
    for i, (start, end, text) in enumerate(cues):
        filler = bool(FILLER.match(text))
        if filler:
            cuts.append({"kind": "FILLER", "start": start, "end": end, "why": text.strip()[:48]})
        if i:
            pause = start - cues[i - 1][1]
            if pause > gap:
                cuts.append({"kind": "PAUSE", "start": round(cues[i - 1][1] + gap / 2, 3),
                             "end": round(start - gap / 2, 3), "why": f"{pause:.2f}s of silence"})
        if not filler:
            # Compare with the last line that was real speech: most retakes have an "um" between the two tries.
            if last_speech:
                a, b = opening(last_speech[2]), opening(text)
                if len(a) >= 3 and a == b:
                    cuts.append({"kind": "RETAKE", "start": last_speech[0], "end": last_speech[1],
                                 "why": f'restarted "{" ".join(a)}"'})
            last_speech = (start, end, text)
    return sorted((c for c in cuts if c["end"] > c["start"]), key=lambda c: c["start"])


def removed(cuts):
    """Seconds removed, counting overlapping cuts once."""
    total, reach = 0.0, float("-inf")
    for c in cuts:
        if c["end"] > reach:
            total += c["end"] - max(c["start"], reach)
            reach = c["end"]
    return total


def main():
    ap = argparse.ArgumentParser(description="A cut list from a transcript.")
    ap.add_argument("transcript")
    ap.add_argument("--gap", type=float, default=0.45)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    cues = ytlib.load_transcript(args.transcript)
    if not cues:
        sys.exit("no lines found: is this an srt, vtt, whisper json or a YouTube transcript?")
    cuts = find_cuts(cues, args.gap)
    length, gone = cues[-1][1], removed(cuts)
    if args.json:
        print(json.dumps({"source": args.transcript, "length": length, "cuts": cuts,
                          "removed": round(gone, 3), "result": round(length - gone, 3)}, indent=1))
        return
    print(f"\n  {args.transcript}: {ytlib.clock(length)}, {len(cues)} lines, pauses over {args.gap}s\n")
    for c in cuts:
        print(f"    {c['kind']:<7} {ytlib.clock(c['start'], True)} -> {ytlib.clock(c['end'], True)}"
              f"   {c['end'] - c['start']:5.2f}s   {c['why']}")
    print(f"\n  {len(cuts)} cuts, {gone:.1f}s out, lands at {ytlib.clock(length - gone)} "
          f"({gone / length * 100:.1f}% shorter). Speech only: check against the footage.\n")


if __name__ == "__main__":
    main()
