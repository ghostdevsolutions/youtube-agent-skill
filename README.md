# youtube-agent-skill

Fifteen Claude skills that help you run a YouTube channel, from the idea to the comment section.
They write the script in your voice and score the opening before you record. They cut a list of
edits from your transcript, make test thumbnails and captioned Shorts from your own footage, and
find the exact second viewers leave and what you were saying when they did. That finding goes into
the next script.

Free and MIT licensed. No sign-up, no API key. **Nothing goes on YouTube until you say yes.** The
skills write, cut and read. You upload, and replies are posted only after you approve them.

## Install

**The easy way.** In the Claude desktop app, open the **Code** tab (needs Claude Pro or higher), pick
any folder and paste:

```
https://github.com/GhostDevSolutions/youtube-agent-skill
Install this skill, then confirm /yt-script works.
```

**As a plugin**, inside Claude Code:

```
/plugin marketplace add GhostDevSolutions/youtube-agent-skill
/plugin install youtube-agent@youtube-agent-skill
```

**By hand** (Mac, Linux, or Windows with Git Bash):

```bash
git clone https://github.com/GhostDevSolutions/youtube-agent-skill.git
mkdir -p ~/.claude/skills && cp -R youtube-agent-skill/skills/yt-* ~/.claude/skills/
```

That copies sixteen folders: the fifteen skills plus `yt-lib`, the code they share. Keep `yt-lib`.
For one project only, copy them into that project's `.claude/skills/` instead. The skills show up
in a **new** chat.

**What you need:** Python 3 for the tools (`python3 --version`; on Windows it's often `python`).
`/yt-thumb` and `/yt-shorts` also need ffmpeg (Mac: `brew install ffmpeg`, Windows: `winget install
ffmpeg`). The skills that read YouTube Studio (`/yt-stats`, `/yt-comments`, and optionally
`/yt-retention`, `/yt-plan`, `/yt-ideas`) need Claude in Chrome connected under **Customize >
Connectors**, signed in to YouTube. They only read Studio, never change anything, and never ask for
your password.

**For Claude, what "install this skill" means:** copy every `skills/yt-*` folder of this repo into
`~/.claude/skills/`, then tell the user what's listed under "What you need" above.

To remove everything: `rm -rf ~/.claude/skills/yt-* ~/.claude/youtube`

## Start here: your voice

The first time you run `/yt-script`, it asks for two or three of your own scripts or transcripts.
From those it writes `~/.claude/youtube/voice.md` (how you talk, the words that are yours, the ones
that never are, what you won't claim) and `~/.claude/youtube/channel.md`. Every skill reads both.
This matters more on YouTube than anywhere else, because you have to say the words out loud.

## The fifteen

| command | what it does |
| --- | --- |
| `/yt-script` | The full script in your voice: five scored openings, timed sections with what's on screen, one ask. Reads your retention notes first. |
| `/yt-hook` | Openings alone: five written, scored, top three with what's on screen in the first second. |
| `/yt-title` | Ten titles from [thirty formulas](skills/yt-title/titles.json), checked together with the thumbnail text so they don't repeat each other. |
| `/yt-thumb` | Three test thumbnails from your video's sharpest frames, 1280x720, under 2 MB, ready for Test & compare. |
| `/yt-shorts` | The moments that work on their own, a new first line for each, then cut vertical with captions burned in. |
| `/yt-edit` | A cut list from your transcript: long pauses, filler, retakes, with timecodes and the new runtime. |
| `/yt-chapters` | Chapters drafted from the transcript and checked against YouTube's rules so they actually show. |
| `/yt-seo` | The description, tags and hashtags, aimed at what people really search, checked against YouTube's limits. |
| `/yt-retention` | Finds the exact second people leave and why, from a Studio export or straight from Studio. Writes the fix down for the next script. |
| `/yt-comments` | Sorts comments, drafts replies in your voice, picks the one to pin. Posts only on your yes. |
| `/yt-ideas` | Videos in your niche that beat their own channel's usual views, the title shapes they share, and the questions in their comments. |
| `/yt-stats` | Your week from Studio: what moved, best vs worst, one thing to repeat and one to stop. |
| `/yt-plan` | A week that fits your real hours: one main video, one cheap one, Shorts from the main one, timed to your viewers. |
| `/yt-audit` | The whole channel, ending in the ONE fix that matters most this week. |
| `/yt-human` | Takes the AI tells out of anything the other skills write. |

## The loop

`/yt-retention` finds where people left your last video and saves the reason to
`~/.claude/youtube/retention-notes.md`. `/yt-script` reads that file before every script and tells
you which past mistakes the new one avoids. Each video learns from the one before.

## Try the tools

Every tool is plain Python 3 with no installs, runs on your machine and sends nothing anywhere.
From a copy of this repo, on the sample files in `examples/`:

```bash
python3 skills/yt-retention/retention.py read examples/curve.txt --transcript examples/take.srt
python3 skills/yt-script/hooks.py score examples/hooks.txt
python3 skills/yt-title/titles.py check examples/titles.txt --thumb "ONE CLICK FIX"
python3 skills/yt-edit/cuts.py examples/raw-take.srt
python3 skills/yt-chapters/chapters.py check examples/description.txt --length 10:12
python3 skills/yt-seo/seo.py description examples/description.txt --words "home espresso, grinder"
python3 skills/yt-ideas/outliers.py examples/videos.tsv --min 2
python3 tests/smoke.py        # runs all of the above and checks the results
```

```
1. 0:38 to 0:50: 73% to 58% (-15 points, 17.5x the usual slide)
   said: "But first, a quick story about how I got into coffee. Back in college I worked at a cafe
   that only sold drip."
```

That drop is a long intro. The note goes into your retention notes, and the next script starts on
the first step.

## Straight talk

- **It doesn't post for you.** Every skill ends with something to paste or upload, and a question.
  YouTube's API could allow auto-posting; this pack doesn't do it on purpose.
- **It doesn't invent numbers.** If a skill needs a figure it doesn't have, it asks or writes the
  line without it.
- **The hook score is a heuristic.** It reliably tells a flat, generic opening from a sharp one. It
  can't tell you which of two good openings will win. Low means look again; high is not a promise.
- **Formula labels describe the words.** When `/yt-ideas` says an outlier used "X vs Y", that's about
  the title, not a claim about why it got views.
- **Tags barely matter**, and this pack says so instead of selling you a tag generator.
- **Research reads public pages only.** It never logs in as you to look at other channels.

## License

MIT. See [LICENSE](LICENSE).
