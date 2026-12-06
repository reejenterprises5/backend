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
`target_minutes` counts the WHOLE video: narration + intro (4.5 s) + outro (12 s) when planned.
Size the narration to target minus those clips, using the voice's measured words per minute
(`channel/voice/wpm.json`; af_heart@0.85 = about 161 wpm, so 10 min with outro ~= 1,400 words;
150 wpm only if the voice is unmeasured). `prep_script.py` prints the estimated final length
and warns at more than 5% off, saying how many words to add or cut - fix it at the first draft.

## After writing
```bash
python3 pipeline/prep_script.py EP     # fix every WARN, re-run until clean
```
Then hand to fact-checker. Never start voice before the owner approves.

## Length margin (Ep8)
`prep_script.py` plans with the rolling-average measured words per minute (`channel/voice/wpm.json`) and prints the pause total and the estimated final length. Aim at target minus the outro plus about 2% (slightly over, never short); the "add/cut about N words" warning already includes that margin. A script with many questions or chapter ends carries more pause seconds, so check the printed pause total.
