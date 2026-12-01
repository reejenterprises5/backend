---
name: script-writing
description: Step 2 - how to write the narration script in the exact 02-script.md format the pipeline parses (chapters, one paragraph per scene, a Visual note per paragraph, numbers as words), in the Episode 1 structure. Use when writing or revising an episode script.
---

# Script writing (step 2)

Precondition: `python3 pipeline/state.py EP require outline`.

## Format (parsed by `pipeline/prep_script.py`)
```markdown
# <Episode title>

## <Chapter title>
<Paragraph: 1-4 sentences, spoken. One paragraph = one voice file = one scene.>
Visual: <what is on screen - concrete: who, what, where, what moves>

<next paragraph>
Visual: ...
Pause: 1.2        <- optional, seconds of silence after this paragraph
Sound: punch@word:3, whoosh@0.5 -6dB   <- optional sound effects, see below
```
- `## ` lines start chapters (they become YouTube chapters - keep >= 3, each >= 10 s).
- Every paragraph has exactly one `Visual:` line right after it.
- `<!-- comments -->` are ignored.

## Sound effects (`Sound:` line)
Every demonstration (hit, lift, speed, break, healing, crack, score...) gets a
sound effect. Put ONE `Sound:` line right after the paragraph's `Visual:` line
(before `Pause:`). Items are separated by `,` or `;`; each is `name[@when][ GAINdB]`:
- `@2.5` seconds after the paragraph's speech starts (default 0, may be negative `@-0.3`),
  `@40%` 40% through the spoken line, `@word:9` at the 9th spoken word.
- optional gain in dB relative to 0 dBFS, e.g. `-6dB` (default -9 dB = clearly under the voice).
Example: `Sound: punch@word:3, bone-crack@60% -4dB`.
Names: `python3 pipeline/sfx.py list` (punch, heavy-hit, whoosh, swoosh, car-lift, clank,
metal-thud, bone-crack, mend, air-rush, crowd-rush, wall-crack, glass-crack, rubble,
ding, spark, footsteps, footsteps-walk). Cues resolve to absolute times from the final
voice timing, so they stay in sync. Check with `python3 pipeline/sfx.py resolve EP`
after `build_timing.py`. Alternative: `EP/sfx.json` (list of
`{"para":"p007","at":"word:4","name":"mend","gain_db":-8}` or `{"time":83.2,"name":"ding"}`).
Don't stack more than ~1 cue per 3-4 s; skip effects on plain talking scenes. Unknown
names or bad syntax show up as WARN in `prep_script.py`. A missing effect can be added
in `pipeline/sfx.py` (pipeline-optimizer) - synthesized locally, never downloaded or paid.

## Rules for the voice
- **Numbers as words**: "eighteen thirty-one", "forty-five percent",
  "three point seven volts". prep_script converts leftovers but check its output.
- Spell out symbols and abbreviations the way they should be said ("D N A" vs "DNA").
- **Avoid very short standalone lines** ("They spin.") - the voice model slips on
  them. Merge into the neighbouring paragraph or extend: "And then - they spin."
- Paragraphs 15-60 words. No parentheses, no lists, no headings inside paragraphs.
- Questions end with "?" so the pipeline adds a longer pause.

## Structure
The first paragraph MUST use the owner's hook pattern in `channel/hook-examples.md`
(familiar -> "have you ever wondered...?" -> "Most people think..., but the reality is completely different.").
Hook question -> follow one thing -> twist -> payoff that answers the hook
(see `channel-style`). End with one line of payoff + a soft call to action
(max one sentence).

## Length
~150 words per spoken minute. 10 min ~= 1,500 words.

## After writing
```bash
python3 pipeline/prep_script.py EP     # fix every WARN, re-run until clean
```
Then hand to fact-checker. Never start voice before the owner approves.
