---
name: fact-checking
description: How to fact-check an episode script - extract every checkable claim, verify against reliable sources, fix clear errors, and flag uncertain points for the owner in 02-factcheck.md. Use after a script is written and before the owner approves it.
---

# Fact-checking

1. List every checkable claim in `EP/02-script.md`: dates, numbers, names,
   "first/only/biggest", cause-and-effect statements, quotes.
2. Verify each with at least one reliable source (encyclopedias, university /
   government / standards bodies, peer-reviewed reviews, primary sources).
   Popular-science simplifications are fine if not wrong - note them as OK (simplified).
3. Write `EP/02-factcheck.md`:

| # | Paragraph | Claim | Verdict | Source | Suggested wording |
|---|-----------|-------|---------|--------|-------------------|

Verdicts: **OK**, **FIX** (clearly wrong - apply the fix in the script),
**CHECK** (disputed/unclear - owner decides).
4. Keep numbers written as words when editing. Edit only `02-script.md`, never
   `script.json` (generated); the manager re-runs `pipeline/prep_script.py EP`
   after the fact-check.
5. Summary at the top: N claims, N fixed, N for the owner.
