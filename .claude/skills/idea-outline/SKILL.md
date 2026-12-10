---
name: idea-outline
description: Step 1 - how to turn a topic and target length into title options, a hook, the "one thing" to follow, a twist, a payoff and a timed chapter outline (01-outline.md). Use when starting a new episode.
---

# Idea + outline (step 1)

Inputs: topic, target minutes, owner notes. Read first: `channel/lessons.md`,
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

## The one thing we follow
<object/character> - how it moves through the story

## Twist
<surprising reframe, ~60-70% in>

## Payoff
<one line that answers the hook>

## Chapters
| # | Chapter | Covers | Min |
|---|---------|--------|-----|
| 1 | ... | ... | 1.0 |
(at least 3 chapters, each >= 0:30; minutes add up to the target)

## Visual ideas
- 3-5 signature drawings that will carry the episode

## Risks / facts to verify
```

## Length (Shorts)
Time the hook and the whole Short with the SAME numbers `prep_script.py` uses, not 3.0 words/s
(Ep 9: 3.0 words/s predicted 48.0 s, the final was 51.0 s):
```bash
python3 pipeline/prep_script.py --estimate "<hook words>"     # or a text file with all spoken lines
```
speech = the higher of words / 2.8 and syllables / 4.0; on screen add 0.5 s lead-in + the pauses
(hook: + 1.4 s chapter-end pause; keep it <= 12 s). Long words (> 1.45 syllables/word) take longer.

## Quality bar
- Hook MUST follow `channel/hook-examples.md` (owner's rule) and name a real, common myth the episode disproves.
- Hook is a genuine question a curious 14-year-old would ask.
- Titles <= 60 characters, curiosity without clickbait lies; score with vidIQ
  `vidiq_score_title` if available.
- Each chapter moves the "one thing" forward.
