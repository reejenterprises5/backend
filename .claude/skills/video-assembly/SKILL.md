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

Options (all off by default; existing behaviour is unchanged without them):
- Sound effects: `sfx` cues in `scenes.json` are mixed automatically (ducked under the voice, loudness
  still -14 LUFS). Skipped cues are printed as `WARN sfx skipped`; more than 3 cues per minute prints `WARN sfx` (aim at about 2/min). `--no-sfx` turns them off.
  Library and format: `channel/sfx/README.md` (`python3 pipeline/make_sfx.py` regenerates it).
- Intro/outro: `assemble.py EP --intro --outro` (defaults `channel/intro.mp4` <= 6 s and `channel/outro.mp4`
  <= 15 s with end-screen space; or `--intro PATH`). Make/replace them with
  `pipeline/heavy.sh python3 pipeline/make_intro_outro.py [--name ... --tagline ...]` (name in
  `channel/brand.json`). Captions and chapters are shifted by the intro length (first chapter stays 0:00),
  the no-subs file has the same intro/outro, and `work/assembly.json` tells `final_check.py` the new length.
  The owner decides whether an intro is used (it costs retention); the outro end screen is set up in YouTube Studio.

Warnings to act on:
- "chapter shorter than 10 s" -> YouTube ignores chapters; tell the manager
  (merge chapters in the script, or drop that chapter heading).
- Missing scene renders -> back to visual-artist.

Subtitle style lives in `assemble.py` (`style=`); dark text with an off-white
outline to match the channel look.
