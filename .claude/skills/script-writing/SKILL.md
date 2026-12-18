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
```
- `## ` lines start chapters (they become YouTube chapters - keep >= 3, each >= 10 s).
- Every paragraph has exactly one `Visual:` line right after it.
- `<!-- comments -->` are ignored.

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

## Shorts (`short_vertical`)
- Target about 50-55 s spoken: about 8 short paragraphs, 130-140 words at 0.85 speed (ep13: 8 lines = 53.3 s).
- Put the like/comment/subscribe CTA in the **first draft** as the last line,
  e.g. "If that surprised you, like, comment, and subscribe for more." (the owner
  asked for it on ep13 after approval, forcing a re-approval).
- Hook in one line (the 3-beat hook pattern squeezed into 1-2 sentences).

## After writing
```bash
python3 pipeline/prep_script.py EP     # fix every WARN, re-run until clean
```
Then hand to fact-checker. Never start voice before the owner approves.
