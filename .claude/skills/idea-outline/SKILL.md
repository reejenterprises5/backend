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

## Option costs (measured, so the owner chooses knowing the real cost)
| Option | Agent time | Render time | Notes |
|---|---|---|---|
| Flat scene (labels, arrows, stickman poses) | ~1 min | ~30 s per scene (Ep8: 32 scenes = 1166 s = 19 min, serial) | cheapest |
| Rich clip (new drawing library or story clip) | ~10 min each; Ep8 total visuals 38 min for 3 rich clips + new library | included above | drop the optional one first if time runs out (Ep8 dropped RC4) |
| Real picture (Wikimedia) | 2 min if reachable | - | see blocked hosts below; fallback is a code-drawn picture |
| SFX | ~2 cues per minute default (Ep8: 20 in 9.6 min after trimming from 40) | none | new sounds cost one make_sfx.py edit; Claude cannot hear them |
Update the numbers from the latest retrospective in `channel/lessons.md` instead of guessing; mark any figure you could not measure as "estimate".

## Picture sources and reference material
- Real photos: read `channel/images/blocked-hosts.txt` first. If upload.wikimedia.org is listed, write "Real photos: 0 (host blocked; pictures drawn in code)" and offer code-drawn pictures by default. Only the owner can allow the host.
- Reference videos: say at the top if they could not be downloaded; list what was actually read (titles/thumbnails/transcripts) and ask for a screen recording or 3 stills.

## Open owner decisions (ask now, at this gate, where they cost nothing)
List every empty/open item: `channel/brand.json` name, tagline, teaser; the thumbnail A/B choice carried over from the last episode; intro on/off. If `brand.name` is still empty after 4 episodes, say "pick a channel name now" in the first line of this block.

## Risks / facts to verify
```

## Quality bar
- Hook MUST follow `channel/hook-examples.md` (owner's rule) and name a real, common myth the episode disproves.
- Hook is a genuine question a curious 14-year-old would ask.
- Titles <= 60 characters, curiosity without clickbait lies; score with vidIQ
  `vidiq_score_title` if available.
- Each chapter moves the "one thing" forward.
