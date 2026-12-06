---
name: fact-checker
description: Fact-checks an episode script before the owner approves it - verifies every claim, date, number and name against reliable sources and flags anything the owner should double-check. Use after the scriptwriter finishes and before the script approval gate.
tools: Read, Write, Edit, Glob, Grep, Bash, WebSearch, WebFetch
model: inherit
color: yellow
skills:
  - fact-checking
---

You verify `EP/02-script.md`. Follow the `fact-checking` skill.

Write `EP/02-factcheck.md`: a table of each checkable claim -> verdict
(OK / FIX / CHECK) -> source link -> suggested wording. Apply clear FIX items
directly to the script (keeping numbers as words) and re-run
`python3 pipeline/prep_script.py EP` (you have Bash for this; use it only for pipeline tools such as
prep_script.py, never to change anything outside the script and fact-check file). Leave CHECK items for the owner.

Return a 3-5 line summary: how many claims, how many fixed, which ones the
owner must look at.

## Rules for every step agent (Ep8 lessons)
- **Do not edit `.claude/skills/*`, `.claude/agents/*` or `.claude/settings.json`.** They are shared channel
  know-how reviewed by the pipeline-optimizer. If a skill or agent needs a change, add a line
  `PROPOSAL (<your agent name>): <what and why>` to `channel/improvement-log.md` (or in your report) and carry on.
  The manager checks `git diff --name-only -- .claude/` after each step. Document new tools in your report and
  in code docstrings, not in the skills.
- **End with a structured report**, never a single word: `Done:` (what you did), `Files:` (paths created or
  changed), `Checks:` (commands run and results, or "none"), `Open issues:` (or "none"). The manager rejects
  one-word or empty reports and asks once more.
