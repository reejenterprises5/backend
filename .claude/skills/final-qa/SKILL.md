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
start at 0:00 and there are >= 3; loudness -14 LUFS (+-2). If the episode has sound
effects: every cue resolves, lies inside the video, the effect exists and `final/sfx-cues.json`
matches (re-run assemble if the script changed). Episodes without cues skip these.
If `EP/clips.json` exists: each clip file decodes, lies inside the video, has `credit` text when its licence
needs attribution; `final/attribution.md` is written for the description.
You cannot hear the effects - the owner's watch judges them.

## Visual check (you do this)
Read `EP/work/frames/final-check/final-contact-sheet.png`. For each tile:
- picture matches the VISUAL note and the SAYS line (right scene at the right words)
- subtitles readable, not covering important drawing
- no glitches (black frames, cut-off text, frozen frame)
Then edit `final/qa-report.json`: `"frames_reviewed_by_claude": true` and add
`"claude_notes": [...]`. Anything wrong -> FAIL with the fix and which step owns it.

## Hand-off
PASS -> delivery-manager saves + pushes, manager asks the owner for the
**final_watch** gate (they watch once; Claude can't hear audio). After approval:
`pipeline/state.py EP step final_check done`, then `step delivered done`.
