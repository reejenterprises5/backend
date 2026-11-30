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
1b. Sound effects (`pipeline/sfx.py`): cues derived from `scenes.json`
   (see stickman-visuals), placed at segment start + element time (so the
   lead-in and every pause are included), and mixed under the voice. Each
   effect's loudest 100 ms sits `volume_db` (-18) below the average speech
   level; overall loudness stays at -14 LUFS. Both videos get this track.
   The cue list (kept and dropped, with reasons, plus mix levels) is in
   `work/sfx_cues.json`. Settings are in `channel/sfx/config.json`: `enabled`,
   `volume_db`, `min_gap_s`, `max_per_scene`, `trim_db`, `auto`. Use
   `--no-sfx` for a version without them. The sounds are made by code:
   `python3 pipeline/sfx.py make` regenerates `channel/sfx/*.wav`.
2. Picture: scene clips concatenated (stream copy - they're already timed).
3. `final/captions.srt` from the script text (not the TTS text), max 2 lines of 42 chars.
4. `final/episode-no-subs.mp4` (clean version) and `final/episode.mp4` (subtitles burned in).
5. `final/chapters.txt` (starts at 0:00) and `final/script.md`.

Warnings to act on:
- "chapter shorter than 10 s" -> YouTube ignores chapters; tell the manager
  (merge chapters in the script, or drop that chapter heading).
- Missing scene renders -> back to visual-artist.

Subtitle style lives in `assemble.py` (`style=`); dark text with an off-white
outline to match the channel look.
