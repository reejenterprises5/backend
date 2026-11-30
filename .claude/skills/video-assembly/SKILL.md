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
1b. **Background sound effects (every episode; NO music, ever - owner rule 2026-11-30).**
   `pipeline/sfx.py` reads `scenes.json` + `work/timing.json` and writes
   `work/renders/sfx.wav` (spot effects synced to elements: whoosh per scene,
   chapter swish, pop/tick for dots and labels, pencil/marker scribble while lines
   draw, a "reveal" accent for sparks / MYTH stamps / big orange text) and
   `work/renders/ambience.wav` (very quiet room tone). The effects are ducked
   under the voice (sidechain) and mixed into `work/renders/mix.wav`; levels and
   stats go to `work/renders/mix.json`. Both MP4s get this mix.
   Settings: `channel/sfx/config.json` (enabled, effects_db, ambience, ambience_db,
   min_gap, max_per_second, ducking). Sounds: `channel/sfx/*.wav`, synthesised
   from noise by `pipeline/sfx_library.py` (no downloads, no paid APIs, no tones).
   `--no-sfx` = narration only (debugging; final check then fails),
   `--no-ambience` = effects without the room tone.
2. Picture: scene clips concatenated (stream copy - they're already timed).
3. `final/captions.srt` from the script text (not the TTS text), max 2 lines of 42 chars.
4. `final/episode-no-subs.mp4` (clean version) and `final/episode.mp4` (subtitles burned in).
5. `final/chapters.txt` (starts at 0:00) and `final/script.md`.

Owner preview of a level change on an existing cut (needs work/voice + timing):
`pipeline/heavy.sh python3 pipeline/sfx.py EP --preview final/episode.mp4 --ss 0 --t 60 --out work/sfx-preview-start.mp4`.
Never add music, melodic beds or tonal loops; never download or buy sounds
without the owner's OK. Claude cannot hear audio - report the numbers
(`mix.json`: effects/min, dB under the voice) and let the owner judge by ear.

Warnings to act on:
- "chapter shorter than 10 s" -> YouTube ignores chapters; tell the manager
  (merge chapters in the script, or drop that chapter heading).
- Missing scene renders -> back to visual-artist.

Subtitle style lives in `assemble.py` (`style=`); dark text with an off-white
outline to match the channel look.
