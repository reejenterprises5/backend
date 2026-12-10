# Final QA - Fault Line ep01 "Teton Dam" (step 7, automated + Claude frame review)

Checked 2026-12-10. Judged against `channels/fault-line/style-guide.md` (documentary look, not stickman).
**Claude cannot hear audio.** Loudness was measured with meters only; the owner must watch once before posting (`final_watch` gate).

## Verdict: FAIL (one visual glitch, cheap fix). Everything else passes.

| Check | Result | Detail |
|---|---|---|
| `final_check.py` (deliverables, A/V length, plan length, captions end, chapters, loudness) | PASS | exit 0. Both MP4s 733.93 s (video = audio); plan 734.03 s (diff 0.09 s); last cue 732.5 s |
| Streams / codecs | PASS | Both: H.264 High, 1920x1080, 30 fps, yuv420p; AAC-LC 48 kHz **mono** ~196 kb/s; moov atom at start (faststart). episode.mp4 2.7 Mb/s video, no-subs 3.4 Mb/s |
| Loudness | PASS (marginal) | Both MP4s: **-15.92 LUFS integrated, -1.24 dBTP true peak**, LRA 2.2 LU. Skill tolerance is -14 +-2, so this is inside by only 0.08 LU. True peak is above the -1.5 dBTP target in assemble.py but below -1.0. Fix recommended (below) |
| captions.srt | PASS | 148 cues, sequential, LF, no BOM, no overlaps, 2 lines max, 46 chars/line max, 17.8 chars/s max. For all 40 paragraphs the cue text equals the script text, and the first and last cues match the speech window within 0.1 s |
| Caption sync inside paragraphs | PASS (estimated) | Splits are proportional to character count, not word-aligned. Measured against pauses in the narration: median 0.19 s, p90 0.79 s, worst about 1.2 s (0:10, 0:22, 2:46, 5:45, 10:23) |
| Chapters (YouTube) | PASS | 8 chapters starting at 0:00, all match timing.json starts; shortest 59 s (needs >= 10 s) |
| Black / frozen | PASS | 26 blackdetect and 14 freezedetect hits. All are intentional dark text, timeline or diagram cards, or 4-6 s diagram holds; 0.5 s fade-in at the start. No real black or frozen glitch. No silence > 2.5 s |
| Picture matches words (contact sheet with 10 tiles + 18 targeted frames) | PASS | Right scene for the words in every sample |
| Subtitles vs lower thirds / credits | PASS | No collisions. Gap is 14-30 px; tightest at p001 (credit) and p035 (lower third) |
| Glitches | **FAIL** | Archive-photo scan borders show on screen (see below) |

## Must fix
1. **Scan borders visible on archive photos.** The light film-mount edges of the USBR breach scans show in the frame:
   - p024, 6:49-7:05 (whole scene): about 22 px strip on the left plus the bottom edge. Asset: `assets/usbr-teton-breach-2-CN-549-100-172A.jpg`
   - p031, 9:07-9:18: about 54 px strip on the right (breach-1 / breach-4 photos)
   - Frames: `test-frames/qa-p024-417.0s.png`, `test-frames/qa-p031-552.0s.png`
   - **Fix, step 5 (visual-artist):** crop the borders off the `usbr-teton-breach-*.jpg` assets (about 25-110 px per side; breach-6 has an 82 px left / 108 px top border too, even though it is covered at the current zoom). `doc_render.py` has no crop option; the other way is to start zoom at >= 1.08. Re-render p024 and p031 only. Then **step 6 (video-assembler)** re-assembles.

## Recommended (do in the same re-assembly)
2. **Loudness.** Single-pass dynamic loudnorm undershoots on this low-LRA mono narration. A plain +1.9 dB gain would push true peak to about +0.7 dBTP (clipping), so add a limiter. Tested on a scratch copy, finals untouched: **-14.3 LUFS, -1.4 dBTP**. Audio-only, video stream copied:
   ```
   ffmpeg -i episode.mp4 -map 0:v -map 0:a -c:v copy \
     -af "volume=2.8dB,alimiter=limit=0.79:attack=5:release=50:level=false,aresample=48000" \
     -c:a aac -b:a 192k -movflags +faststart episode.fixed.mp4
   ```
   Do the same for episode-no-subs.mp4. Two-pass linear loudnorm with the measured values only reached -14.6 LUFS (it falls back to dynamic mode because of the true-peak headroom). The lasting fix is to change assemble.py's loudnorm step to two passes plus a limiter.
3. **p018 blank opening.** 5:04-5:09 is an empty dark screen for about 4.8 s until the quote appears at word 9 (`qa-p018-306.5s.png`). Suggestion: `at: word:1`, or add a quiet image or line, during the same re-render.

## Owner should look at (while watching)
- 10:06 (p034): the screen shows "$400 million - $1 billion, damage estimates" while the narration says "$138 million in claims" (the claims line appears later in the scene). Probably fine; your call.
- 0:22 and 5:45: caption changes may lead or lag the voice by about 1 s.
- The overall mix and voice: Claude cannot hear it.

## Files
- Report JSON: `final/qa-report.json` (`frames_reviewed_by_claude: true`, `claude_verdict: FAIL`, `claude_notes`)
- Contact sheet: `work/frames/final-check/final-contact-sheet.png`
- Sample frames: `test-frames/qa-*.png` (18)
