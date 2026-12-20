---
name: video-assembly
description: Step 6 - combine scene renders and voice into the final MP4 with pauses, burned-in subtitles, a captions file, a no-subtitles version and chapter times. Use after all scenes are rendered.
---

# Video assembly (step 6)

```bash
python3 pipeline/state.py EP step assembly running
pipeline/heavy.sh python3 pipeline/assemble.py EP
python3 pipeline/state.py EP step assembly done
```

What it does:
1. Narration track: each voice line placed at its planned time, pauses from the
   script (0.35 s default, 0.8 s after questions, 1.4 s at chapter changes),
   normalized to -14 LUFS.
2. Picture: scene clips concatenated (stream copy - they're already timed).
3. `final/captions.srt` from the script text (not the TTS text), max 2 lines of 42 chars.
   Cue times come from the Whisper word times in timing.json (each cue starts on its first word); a line
   without them falls back to a word-count spread and prints `WARN captions pNNN` - report those lines.
   Quick caption check without encoding: `python3 pipeline/assemble.py EP --cues-only /tmp/dir`.
4. `final/episode-no-subs.mp4` (clean version) and `final/episode.mp4` (subtitles burned in).
5. `final/chapters.txt` (starts at 0:00) and `final/script.md`.

Warnings to act on:
- "chapter shorter than 10 s" -> YouTube ignores chapters; tell the manager
  (merge chapters in the script, or drop that chapter heading).
- Missing scene renders -> back to visual-artist.

Subtitle style lives in `assemble.py` (`style=`); dark text with an off-white
outline to match the channel look. After burning, assemble prints
`subtitles: <font> <size> text #RRGGBB, outline #RRGGBB ...`, read back from the
style actually used (the .ass for Shorts). Quote that line in your report - never
describe the colours from memory (ep13's report got them wrong).

## Vertical Shorts (episode format `short_vertical`, 1080x1920)
Same command and same outputs (episode.mp4, episode-no-subs.mp4, captions.srt,
chapters.txt, script.md). Differences: captions are shorter (2 lines of about 30
characters, split at sentence ends and commas); burned subtitles use
`work/renders/subs-vertical.ass` (dark #222 bold Inter 58 px, off-white #F7F4EC outline, bottom of
the text at y 1540, so they sit at about y 1400-1540, not at the bottom). Style
is `V_SUB` in `assemble.py`. No chapter warnings (Shorts have no chapter
markers). Loudness uses **two-pass** loudnorm (printed as `loudnorm 2-pass: input ...`)
and `final_check.py` holds Shorts to -14 LUFS +-1 LU. Caption lines never end on
an article/preposition/conjunction ("out of", "the", "a", "and"...): the weak word moves
to the next line. `final_check.py` checks the frame size and length (3:00 max) and marks
the 3-chapter rule n/a. `cut_short.py` refuses vertical episodes: post
`final/episode.mp4` directly.
