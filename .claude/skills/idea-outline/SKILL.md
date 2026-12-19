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

## Shorts (episode format `short_vertical`) - ep13 lessons
Add this block at the top of `01-outline.md` (under the heading) and list both
questions in the summary for the manager - the owner answers them at the
**outline** gate, not later:
```markdown
## Short setup (owner to confirm)
- Reference look: <link the owner sent, or "default short_vertical cartoon look (photo bg, outlined cartoons)">  <- ASK for a reference video
- Voice: ElevenLabs Adam (Shorts default since 2026-12-19, ~1 credit per character; fallback Kokoro am_adam 0.85)  <- CONFIRM
- CTA line: yes - last line "If that surprised you, like, comment, and subscribe for more." (or similar)
- Length: about 50-55 s (about 8 lines, 130-140 words)
```
- Do not choose a vertical look by yourself: without the owner's answer, write
  "not confirmed yet" and say so in the summary. (ep13: the look was agreed
  mid-visuals and cost a 63-min format rebuild; the voice was re-recorded.)
- A Short has one hook line, 2-3 beats, a payoff and the CTA - no chapter table
  needed (Shorts have no chapter markers); list the beats with seconds instead.
- The manager creates a Short with `new_episode.py "<topic>" --format short_vertical`.

## Quality bar
- Hook MUST follow `channel/hook-examples.md` (owner's rule) and name a real, common myth the episode disproves.
- Hook is a genuine question a curious 14-year-old would ask.
- Titles <= 60 characters, curiosity without clickbait lies; score with vidIQ
  `vidiq_score_title` if available.
- Each chapter moves the "one thing" forward.
