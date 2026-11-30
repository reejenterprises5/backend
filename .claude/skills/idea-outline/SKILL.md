---
name: idea-outline
description: Step 1 - how to turn a topic and target length into title options, a hook, the "one thing" to follow, a twist, a payoff and a timed chapter outline (01-outline.md). Use when starting a new episode.
---

# Idea + outline (step 1)

Inputs: topic, target minutes, owner notes. Read first: `channel/references/*.md`, `channel/lessons.md`,
`channel/ideas.md`, newest `channel/analytics/*.md`.

## Write `EP/01-outline.md`
```markdown
# Outline: <topic> (<N> min)

## Title options
1. <recommended> - why
2. ...
3. ...

## Hook (first 10 s)
<spoken words, in the owner's 3-beat pattern from channel/hook-examples.md:
 familiar -> "have you ever wondered...?" -> "Most people think..., but the reality is completely different.">

## Host intro / outro (Episode 3 onward)
Ada's intro line after the hook, and a final `Outro` chapter (payoff + subscribe ask).
See `channel/character.md`. Include the Outro (~0.25 min) in the chapter table.

## The one thing we follow
<object/character> - how it moves through the story

## Twist
<surprising reframe, ~60-70% in - ideally a domino chain of 3-5 causes (channel/references/, T2)>

## Payoff
<one line that answers the hook, with one human-scale number (T4)>

## Chapters
| # | Chapter | Covers | Min |
|---|---------|--------|-----|
| 1 | ... | ... | 1.0 |
(at least 3 chapters, each >= 0:30; minutes add up to the target)

## Visual ideas
- 3-5 signature drawings that will carry the episode

## Risks / facts to verify
```

## Quality bar
- Hook MUST follow `channel/hook-examples.md` (owner's rule) and name a real, common myth the episode disproves.
  Check it before the outline gate: `python3 pipeline/prep_script.py --check-hook "<hook text>"` (prints `hook OK`
  or a WARN per missing beat; `prep_script.py EP` repeats the check on the script's first paragraph).
- Hook is a genuine question a curious 14-year-old would ask.
- Titles <= 60 characters, curiosity without clickbait lies; score with vidIQ
  `vidiq_score_title` if available.
- Each chapter moves the "one thing" forward.
