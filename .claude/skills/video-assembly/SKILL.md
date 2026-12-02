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

Sound effects and drawn clips (optional, used automatically when present):
- `python3 pipeline/sfx.py EP check` parses every `Sound:` cue (warns on unknown names, bad levels, word numbers
  past the line); `pipeline/heavy.sh python3 pipeline/sfx.py EP build` synthesizes the effect library into
  `work/sfx/` (80 effects, numpy only, cached); `sfx.py EP resolve` writes `final/sfx-cues.json` (absolute times
  from `work/timing.json`). Re-run `resolve` whenever voice/timing changes (assemble also re-resolves a stale file).
- `python3 pipeline/clips.py EP plan` writes `final/clips.json` (clip times from the paragraph timing, >= 25 s apart);
  `pipeline/heavy.sh python3 pipeline/clips.py EP render` draws the silent viewfinder clips to `work/renders/clips/`.
- assemble.py then mixes the effects under the voice (ducked, about -14..-20 dB relative), normalises the mix to
  -14 LUFS (two-pass), overlays the clips, and writes `final/sfx-mix-report.json`. `--no-sfx`, `--no-clips`
  and `--sfx-db N` override. Episodes without `Sound:` lines or clips assemble exactly as before.
- Claude cannot hear audio: levels are measured (peaks/RMS/LUFS), never listened to - the owner's watch-through
  is the only real check of the sound mix.

Warnings to act on:
- "chapter shorter than 10 s" -> YouTube ignores chapters; tell the manager
  (merge chapters in the script, or drop that chapter heading).
- Missing scene renders -> back to visual-artist.

Subtitle style lives in `assemble.py` (`style=`); dark text with an off-white
outline to match the channel look.
