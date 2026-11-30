---
name: retrospective
description: After each episode, measure what took long or went wrong (step times, voice retakes, layout fixes, owner change requests) and record dated lessons in channel/lessons.md plus proposals for the pipeline-optimizer. Use right after the final_watch approval, before packaging and cleanup.
---

# Retrospective

Run right after the owner's final_watch approval, in the same session, before
packaging and cleanup - it needs `work/`. If `work/` is gone, use the state log:
`check_voice:` lines list failing ids + reasons, `voice pNNN:` lines say how
each was resolved, and `render_scenes --check:` lines list layout-issue scene ids.

Gather:
- `EP/state.json` log: time per step (vs guide: idea 10 min, script 20, voice ~60,
  check 15, visuals 60-120, assembly 20, final 5) and owner time.
- `work/voice/qa.json`: how many lines failed, which patterns (short lines,
  names, numbers), retakes per line.
- `work/frames/layout-issues.json`: layout problems found.
- Approval notes in `state.json`: what the owner asked to change at each gate.
- `final/qa-report.json` and Claude's frame notes.

Write a dated section at the top of `channel/lessons.md`:
```markdown
## Episode N - <title> (YYYY-MM-DD)
- Time: total X h (owner Y min). Slowest step: ... because ...
- Voice: N/M lines retaken; cause: ...
- Visuals: ...
- Owner feedback: ...
- Keep doing: ...
### Proposals for pipeline-optimizer
1. <change> - evidence - expected gain
```
Lessons must be specific and actionable ("merge lines under 4 words", not "be careful").
