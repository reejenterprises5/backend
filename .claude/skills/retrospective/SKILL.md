---
name: retrospective
description: After each episode, measure what took long or went wrong (step times, voice retakes, layout fixes, owner change requests) and record dated lessons in channel/lessons.md plus proposals for the pipeline-optimizer. Use right after delivery, before cleanup.
---

# Retrospective

Run BEFORE cleanup - it needs `work/`.

Gather:
- `EP/state.json` log: time per step (vs guide: idea 10 min, script 20, voice ~60,
  check 15, visuals 60-120, assembly 20, final 5) and owner time.
- `work/voice/qa.json`: how many lines failed, which patterns (short lines,
  names, numbers), retakes per line.
- `work/frames/layout-issues-first.json`: the FIRST layout check (counts per type - which were false alarms?); `layout-issues.json` / `layout-warnings.json` are the last run.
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
