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
   normalized to -14 LUFS / true peak <= -1.5 dBTP with two-pass loudnorm
   (linear). If the voice is too peaky for a pure gain change, a fast 192 kHz
   limiter shaves the peaks first (printed as `[loudness] limiter ...`). The
   delivered AAC is measured too; assembly stops if it's outside -15..-13 LUFS or
   above -1.0 dBTP. (Claude can't hear the limiting, so if the owner reports
   pumping or harsh plosives, look at how low the limiter ceiling went.)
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

Vertical Shorts (`--vertical`, or auto when the scenes are taller than wide; the
"chapter shorter than 10 s" warnings are skipped when vertical or state.json `vertical` is true):
FontSize 7 (6 until 2026-12-10), MarginV 60, so a 2-line cue's text sits at about y 1422-1531 with its bottom about
390 px above the frame bottom, clear of the Shorts title/channel/description overlay
(Ep 8's MarginV 27 put it 170-265 px up, under that overlay). `final_check.py` FAILs a
Short with subtitle pixels in the bottom 350 px. Cues follow
sentences, in 2 lines of up to about 34 chars (about x 210-870), so they also
clear bottom-corner photo credits. 16:9 output is unchanged (FontSize 13, MarginV 22,
lines of 42). Note: the renderer's vertical keep-clear zone (`SUB_BOX` in
stickman.py) is still the bottom 140 px, so `--check` does not flag drawings
under the subtitles. Check frames for overlap around y 1420-1540, x 210-870.
