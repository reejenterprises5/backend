---
name: shorts-cutting
description: Cut a vertical 9:16 YouTube Short / reel (<= 60 s) from the best self-contained moment of a finished episode. Use when the owner asks for a short, reel or clip. Must run before cleanup.
---

# Shorts cutting (optional extra)

1. Pick the moment: read `EP/final/script.md` and `EP/work/timing.json`. Best
   candidates: the hook + twist, or the twist + payoff - a question and its
   answer inside 30-60 s. Start on a paragraph's `start`, end on a paragraph's `end`.
2. Choose the horizontal crop centre: where the main drawing is in those scenes
   (look at `work/frames/pNNN-end.png` or extract frames).
3. Cut:
   ```bash
   pipeline/heavy.sh python3 pipeline/cut_short.py EP --start 132.5 --end 178 --x-center 900
   ```
4. Check 3 frames (start/middle/end) with ffmpeg + Read: nothing important cut
   off, subtitles visible.
   ```bash
   ffmpeg -v error -ss 5 -i EP/final/short.mp4 -frames:v 1 /tmp/short-a.png
   ```
5. Write `EP/final/short.md`: title (<= 60 chars; famous name or object + a concrete
   number + one emoji is fine, e.g. "How a Battery Really Works 🔋🤯"), caption (2-3 lines
   telling the mini-story), 8-15 hashtags from most specific to broad.
   The Short must be a **complete mini-story**: question -> twist -> payoff with a number
   (see `channel/references/ref-001-*`). If no 30-60 s stretch of the episode does that,
   tell the manager - a Short written for Shorts may be the better option.
Alternatives if connected: Descript `create_social_clips`, OpusClip (may cost credits - ask).
