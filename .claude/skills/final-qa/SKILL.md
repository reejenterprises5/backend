---
name: final-qa
description: Step 7 automated check - verify video/audio lengths match the plan, captions and chapters are valid, loudness is right, and sample frames line up with the right words; then hand to the owner for the final watch. Use after assembly.
---

# Final QA (step 7)

```bash
python3 pipeline/state.py EP step final_check running
python3 pipeline/final_check.py EP          # exit 0 = all automated checks pass
```
Checks: all deliverables exist; video and audio lengths match (<0.15 s) and
match the timing plan (<0.5 s); last caption ends inside the video; chapters
start at 0:00 and there are >= 3; loudness -14 LUFS (+-2).

## Visual check (you do this)
Read `EP/work/frames/final-check/final-contact-sheet.png`. Vertical Shorts (state.json
`vertical`, or a 9:16 video) get a portrait sheet of full uncropped frames; full-size
PNGs of each sample are next to it. Shorts also get the automatic check "vertical: subtitles
clear of the bottom 350 px" (episode.mp4 minus episode-no-subs.mp4 at every cue; it prints the
text rows). For each tile:
- picture matches the VISUAL note and the SAYS line (right scene at the right words)
- subtitles readable, not covering important drawing
- no glitches (black frames, cut-off text, frozen frame)
Then edit `final/qa-report.json`: `"frames_reviewed_by_claude": true` and add
`"claude_notes": [...]`. Anything wrong -> FAIL with the fix and which step owns it.

## Hand-off
**Done rule:** "done" = your work is finished; the owner's gate is recorded separately.
PASS (automated checks + your frame review) -> `pipeline/state.py EP step final_check done`
(do not wait for the owner). FAIL -> `step final_check failed` with the fix and the owning step.
Then delivery-manager saves + pushes, and the manager asks the owner for the
**final_watch** gate (they watch once; Claude can't hear audio) and records it with
`state.py EP approve final_watch --note "<exact reply>"`. `step delivered done` only after that
approval (`state.py EP require final_watch`) and a verified push. If the owner asks for changes,
the owning step and `final_check` go back to `running`.
