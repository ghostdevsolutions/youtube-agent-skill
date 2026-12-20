#!/usr/bin/env python3
"""Runs every tool that needs no ffmpeg on the files in examples/ and checks the output.

    python3 tests/smoke.py
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S, E = os.path.join(ROOT, "skills"), os.path.join(ROOT, "examples")


def run(tool, *args, code=0, expect=()):
    r = subprocess.run([sys.executable, os.path.join(S, tool), *args], capture_output=True, text=True)
    assert r.returncode == code, f"{tool} {args}: exit {r.returncode}\n{r.stdout}\n{r.stderr}"
    for e in expect:
        assert e in r.stdout, f"{tool} {args}: missing {e!r}\n{r.stdout}"
    print(f"ok  {tool} {' '.join(os.path.basename(a) for a in args)}")


take, raw = os.path.join(E, "take.srt"), os.path.join(E, "raw-take.srt")
run("yt-edit/cuts.py", raw, expect=["RETAKE", "FILLER", "PAUSE", "7 cuts"])
run("yt-chapters/chapters.py", "draft", take, expect=["0:00", "YouTube will show them"])
run("yt-chapters/chapters.py", "check", os.path.join(E, "description.txt"), "--length", "10:12", expect=["6 chapters"])
run("yt-chapters/chapters.py", "check", "0:00 Intro\n0:05 Too short", code=1, expect=["at least 3", "10 s or more"])
run("yt-retention/retention.py", "read", os.path.join(E, "curve.txt"), "--transcript", take,
    expect=["HOOK", "0:38 to 0:50", "quick story", "sponsor", "REWATCH"])
run("yt-retention/retention.py", "read", os.path.join(E, "retention.csv"), "--length", "10:12", expect=["0:42 to 0:48"])
run("yt-retention/retention.py", "read", os.path.join(E, "retention.csv"), code=1)
run("yt-script/hooks.py", "score", os.path.join(E, "hooks.txt"), expect=["best: You're pulling sour shots"])
run("yt-script/hooks.py", "formulas", expect=["The Statistic"])
run("yt-title/titles.py", "check", os.path.join(E, "titles.txt"), expect=["formula: X vs Y", "0 YouTube would refuse"])
run("yt-title/titles.py", "check", "Why Your Espresso Tastes Sour", "--thumb", "SOUR ESPRESSO", expect=["thumbnail repeats"])
run("yt-title/titles.py", "check", "A <bad> title", code=1)
run("yt-seo/seo.py", "description", os.path.join(E, "description.txt"), "--length", "10:12",
    "--words", "home espresso, grinder", expect=["search words are up front", "YouTube will show them"])
run("yt-seo/seo.py", "tags", os.path.join(E, "tags.txt"), expect=["ok"])
run("yt-ideas/outliers.py", os.path.join(E, "videos.tsv"), "--min", "2",
    expect=["21.8x", "formula: X vs Y", "Kettle Club (1)"])
run("yt-human/humanizer.py", "score", os.path.join(E, "description.txt"))
print("all good")
