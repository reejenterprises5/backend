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
4. `final/episode-no-subs.mp4` (clean version) and `final/episode.mp4` (subtitles burned in).
5. `final/chapters.txt` (starts at 0:00) and `final/script.md`.

Warnings to act on:
- "chapter shorter than 10 s" -> YouTube ignores chapters; tell the manager
  (merge chapters in the script, or drop that chapter heading).
- Missing scene renders -> back to visual-artist.

Subtitle style lives in `assemble.py` (`SUBTITLE_STYLES`), chosen with
`--subtitle-style {auto,stickman,fault-line}` (default `auto`):
- `stickman` - dark text with an off-white outline (the stickman channel look).
  Used for every episode whose `state.json` has no `"channel": "fault-line"`.
- `fault-line` - off-white (#EDEAE4) Inter Medium on one ~65% black box per cue,
  inside the bottom 140 px band, max 2 lines. Picked automatically when
  `state.json` has `"channel": "fault-line"` (owner-approved for Fault Line).
  Uses libass BorderStyle=4 (needs libass >= 0.17).
Never use one channel's style on the other. The episode argument may be a path,
so Fault Line episodes work directly:
`pipeline/heavy.sh python3 pipeline/assemble.py channels/fault-line/episodes/ep01-teton-dam`
