"""ytlib.py - the shared parts of the pack: times, transcripts, YouTube's chapter rules, ffmpeg and
headless-browser helpers. Every tool imports this instead of keeping its own copy.

This folder has no SKILL.md on purpose: it is not a skill, just code the skills share. Keep it
installed next to the other yt-* folders.
"""
import json
import os
import platform
import re
import shutil
import subprocess
import sys

# ------------------------------------------------------------------------------------------ time

def secs(s):
    """75, 1:15, 01:15, 00:01:15,500 -> seconds as a float."""
    s = str(s).strip().replace(",", ".")
    try:
        v = 0.0
        for part in s.split(":"):
            v = v * 60 + float(part)
        return v
    except ValueError:
        sys.exit(f"not a time: {s}")


def clock(t, ms=False):
    """Seconds -> 4:05 or 1:04:05, or with ms=True the srt form 00:04:05,250."""
    total_ms = int(round(max(0.0, float(t)) * 1000))
    h, rest = divmod(total_ms, 3_600_000)
    m, rest = divmod(rest, 60_000)
    s, msec = divmod(rest, 1000)
    if ms:
        return f"{h:02d}:{m:02d}:{s:02d},{msec:03d}"
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"

# ------------------------------------------------------------------------------------ transcripts

CUE_TIME = re.compile(r"\s*(\d[\d:.,]*)\s*-->\s*(\d[\d:.,]*)")
PLAIN_TIME = re.compile(r"^((?:\d{1,2}:)?\d{1,2}:\d{2})\s*(.*)$")
TAG = re.compile(r"<[^>]+>")


def _plain(text):
    """A transcript copied from YouTube's "Show transcript": a time, then its words (same line or next)."""
    starts, pending = [], None
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            continue
        m = PLAIN_TIME.match(line)
        if m:
            pending = secs(m.group(1))
            if m.group(2):
                starts.append((pending, m.group(2)))
                pending = None
        elif pending is not None:
            starts.append((pending, line))
            pending = None
        elif starts:
            starts[-1] = (starts[-1][0], starts[-1][1] + " " + line)
    return [(t, min(starts[i + 1][0], t + 10) if i + 1 < len(starts) else t + 5, w)
            for i, (t, w) in enumerate(starts)]


def load_transcript(path):
    """srt, vtt, whisper json or a pasted YouTube transcript -> [(start, end, text)], in order."""
    if not os.path.isfile(path):
        sys.exit(f"no such transcript: {path}")
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        raw = f.read().replace("\r\n", "\n")
    if path.lower().endswith(".json"):
        data = json.loads(raw)
        segs = data.get("segments", []) if isinstance(data, dict) else data
        cues = [(float(s["start"]), float(s["end"]), (s.get("text") or "").strip()) for s in segs]
    elif "-->" not in raw:
        cues = _plain(raw)
    else:
        cues, cur = [], None
        for line in raw.split("\n"):
            m = CUE_TIME.match(line)
            if m:
                cur = [secs(m.group(1)), secs(m.group(2)), []]
                cues.append(cur)
            elif not line.strip():
                cur = None
            elif cur is not None:
                cur[2].append(TAG.sub("", line.strip()))
        cues = [(a, b, " ".join(t).strip()) for a, b, t in cues]
    return sorted((c for c in cues if c[2]), key=lambda c: c[0])


def said_between(cues, a, b, lead=4.0):
    """What was said from a little before a to b: people leave on what they just heard."""
    lo = max(0.0, a - lead)
    return " ".join(w for s, e, w in cues if e > lo and s < b + 0.5)

# --------------------------------------------------------------------------------------- chapters

CHAPTER_MIN = 10  # seconds: YouTube ignores the whole list if any chapter is shorter
CHAPTER_LINE = re.compile(r"^\s*\(?((?:\d{1,2}:)?\d{1,2}:\d{2})\)?\s*[-–—:|.)]?\s*(.*)$")


def parse_chapters(text):
    """Lines that start with a time -> [(seconds, name)]."""
    out = []
    for line in text.splitlines():
        m = CHAPTER_LINE.match(line)
        if m:
            out.append((int(secs(m.group(1))), m.group(2).strip() or "(no name)"))
    return out


def chapter_problems(chapters, length=None):
    """Everything that would stop YouTube showing these chapters. Empty list = they will render."""
    if not chapters:
        return ['no chapters: lines that start with a time, like "0:00 Intro"']
    problems = []
    if chapters[0][0] != 0:
        problems.append(f"the first chapter starts at {clock(chapters[0][0])}: it has to be 0:00")
    if len(chapters) < 3:
        problems.append(f"{len(chapters)} chapters: YouTube needs at least 3")
    for (a, name), (b, _) in zip(chapters, chapters[1:]):
        if b <= a:
            problems.append(f"{clock(b)} comes after {clock(a)}: chapters must go in order")
        elif b - a < CHAPTER_MIN:
            problems.append(f'"{name}" is {b - a:.0f} s long: each chapter needs {CHAPTER_MIN} s or more')
    if length is not None:
        last, name = chapters[-1]
        if last >= length:
            problems.append(f'"{name}" starts at {clock(last)}, after the video ends ({clock(length)})')
        elif length - last < CHAPTER_MIN:
            problems.append(f'"{name}" is {length - last:.0f} s long: each chapter needs {CHAPTER_MIN} s or more')
    return problems

# ------------------------------------------------------------------------------- ffmpeg, browser

def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def need(tool):
    if not shutil.which(tool):
        sys.exit(f"{tool} not found. Install ffmpeg first (Mac: brew install ffmpeg; Windows: winget install ffmpeg; "
                 f"Linux: your package manager), then run this again.")


def has_filter(name):
    r = run(["ffmpeg", "-hide_banner", "-filters"])
    return re.search(rf"^\s*\S+\s+{re.escape(name)}\s", r.stdout, re.M) is not None


def find_browser():
    """Chrome, Edge, Chromium or Brave, for drawing text. Set CHROME to override."""
    env = os.environ.get("CHROME")
    if env and os.path.exists(env):
        return env
    system, paths = platform.system(), []
    if system == "Darwin":
        for app in ("Google Chrome", "Chromium", "Microsoft Edge", "Brave Browser"):
            paths += [f"/Applications/{app}.app/Contents/MacOS/{app}",
                      os.path.expanduser(f"~/Applications/{app}.app/Contents/MacOS/{app}")]
    elif system == "Windows":
        for base in (os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""),
                     os.environ.get("LOCALAPPDATA", "")):
            if base:
                paths += [os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                          os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe")]
    for p in paths:
        if os.path.exists(p):
            return p
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "chrome"):
        if shutil.which(name):
            return shutil.which(name)
    return None


def screenshot(html_path, png_path, width, height, transparent=False):
    """Render a local HTML file to PNG with a headless browser on a throwaway profile.
    Returns False when there is no browser or it could not draw."""
    browser = find_browser()
    if not browser:
        return False
    profile = os.path.join(os.path.dirname(os.path.abspath(png_path)), "browser-profile")
    cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           "--no-default-browser-check", f"--user-data-dir={profile}", f"--window-size={width},{height}",
           f"--screenshot={png_path}"]
    if transparent:
        cmd.append("--default-background-color=00000000")
    cmd.append("file:///" + os.path.abspath(html_path).replace(os.sep, "/").lstrip("/"))
    run(cmd, timeout=120)
    if not os.path.exists(png_path):  # older browsers only know the old headless flag
        cmd[1] = "--headless"
        run(cmd, timeout=120)
    return os.path.exists(png_path)


def here(file):
    """The folder a tool lives in."""
    return os.path.dirname(os.path.abspath(file))
