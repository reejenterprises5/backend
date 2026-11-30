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
(see `channel-style`).

**Episode 3 onward - host intro and outro** (`channel/character.md`):
- Right after the hook, Ada introduces herself with `intro_line` from
  `channel/character.json` (in the hook paragraph or the next one - never a short
  standalone line). Visual: Ada waves.
- The last chapter is `## Outro`: the payoff line, then `outro_line` from
  `character.json` (the subscribe ask). Visual: Ada waves goodbye beside the spark.
- Narration is in Ada's voice ("I", "let's") where it feels natural.
- `prep_script.py` warns if the intro or outro is missing.

Episodes 1-2 (before `from_episode`): end with one line of payoff + a soft call to
action (max one sentence).

## Storytelling techniques (from reference videos - `channel/references/`)
- **Domino chain twist (T2):** explain the real cause as 3-5 linked steps ("and
  because of that... so... which meant..."). One step per paragraph, so each can
  get its own drawing.
- **Two sides with needs (T3):** if people, objects or forces "want" something,
  say what each one needs. It makes the ending feel obvious afterwards.
- **Human-scale number (T4):** the payoff gets one number brought down to everyday
  size: per person, per day, per acre, per second ("four cents an acre").
- **Expectation flip (T1):** when it fits, the myth/reality beat sets up a small
  expectation and the story delivers a much bigger (or smaller) truth.

- **A person with something to lose (T10):** if a real inventor or decision-maker is in
  the story, say early on what they risked (job, money, reputation).
- **Setback before the twist (T11):** the idea seems to work, then something breaks;
  fixing it reveals the real answer.

## Length
~158 words per minute of finished video (measured on the elevator Episode 3: Kokoro
af_heart at 0.85 speaks ~164 wpm; pauses bring the final to ~158). 10 min ~= 1,580
words, 15 min ~= 2,370. (`prep_script.py` on this branch still estimates at 150 wpm,
so its minutes run ~5% high.)

## After writing
```bash
python3 pipeline/prep_script.py EP     # fix every WARN, re-run until clean
```
Then hand to fact-checker. Never start voice before the owner approves.
