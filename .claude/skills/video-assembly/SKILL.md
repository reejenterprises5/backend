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
1b. Sound effects (only if the script has `Sound:` lines or `EP/sfx.json`): cues are
   resolved to absolute times from `work/timing.json`, rendered by `pipeline/sfx.py`
   (library in `channel/sfx/`), and mixed UNDER the already normalised voice (default
   -9 dB, voice untouched, length/captions/chapters unchanged) into both versions.
   Outputs `final/sfx-cues.json`. `WARN sfx: ... clipped` -> lower `gain_db` on loud cues.
   No cues -> exactly the old behaviour.
2. Picture: scene clips concatenated (stream copy - they're already timed).
2b. Clip inserts (only if `EP/clips.json` exists): overlaid on the picture before subtitles (subtitles stay on
   top), clip audio dropped, length unchanged, in BOTH versions. Only the picture is re-encoded (about 1-2x
   realtime), scenes are not re-rendered. Missing clip file -> assemble stops. No clips.json -> old behaviour.
3. `final/captions.srt` from the script text (not the TTS text), max 2 lines of 42 chars.
4. `final/episode-no-subs.mp4` (clean version) and `final/episode.mp4` (subtitles burned in).
5. `final/chapters.txt` (starts at 0:00) and `final/script.md`.

Warnings to act on:
- "chapter shorter than 10 s" -> YouTube ignores chapters; tell the manager
  (merge chapters in the script, or drop that chapter heading).
- Missing scene renders -> back to visual-artist.

Subtitle style lives in `assemble.py` (`style=`); dark text with an off-white
outline to match the channel look.

## Video clip inserts (`EP/clips.json`, optional)
Real/stock clips shown over (or instead of) part of a scene. List of entries:
```json
[{"id": "c1", "file": "work/clips/x.webm",
  "para": "p012", "at": 2.0,
  "duration": 4, "trim_start": 0,
  "mode": "inset", "position": "top-right",
  "credit": "Video: Name / CC BY 4.0"}]
```
- When: `para` + `at` (seconds after that paragraph's speech starts; also `word:N` or `N%`, same as
  sfx cues) OR absolute `"time"` in seconds. `duration` >= 0.6 s. `trim_start` = seconds skipped inside the clip
  (if the clip runs out, its last frame is held).
- `mode`: `inset` (default; framed picture-in-picture, 55% width, thin black border + off-white margin,
  0.25 s fade in/out) or `full` (full-frame cutaway, fade). `position` (inset): `top-right` (default),
  `top-left`, `top-center`, `centre`, `left`, `right` - all keep clear of the subtitle box (x 420-1500, y 880-1010).
- `credit`: short on-screen text, drawn bottom-left (left of the subtitles) while the clip shows. Required for any
  clip whose `work/clips/sources.json` licence needs attribution (CC BY...); empty for public domain / CC0.
- The clip's own audio is always dropped. Check times with `python3 pipeline/clips.py resolve EP`.
