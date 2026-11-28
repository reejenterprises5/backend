---
name: voiceover-chatterbox
description: Step 3 - generate the voiceover in the owner's cloned voice with Chatterbox TTS at the "version 3" setting (exaggeration 0.8), one WAV per paragraph, and redo single lines. Use after the script is approved or when voice QA flags lines.
---

# Voiceover with Chatterbox (step 3)

## Preconditions
```bash
python3 pipeline/state.py EP require script
python3 pipeline/prep_script.py EP          # script.json must match the approved script
ls channel/voice/                           # lively 20-30 s sample
```

## Generate (heavy, ~1 h for 10 min on 4 CPU cores - run in background)
```bash
python3 pipeline/state.py EP step voiceover running
pipeline/heavy.sh python3 pipeline/generate_voice.py EP > EP/work/voice/generate.log 2>&1
python3 pipeline/state.py EP step voiceover done
```
It skips lines that already exist, so it's safe to resume after interruption.

## Redo specific lines
```bash
pipeline/heavy.sh python3 pipeline/generate_voice.py EP --only p004 p017 --seed 11
```
Use a different seed each retake. If a line fails 3 times, the text is the
problem: ask the scriptwriter to reword/merge it (then re-run prep_script and
regenerate only that id).

## Settings (Episode 1 lessons - do not drift)
| setting | value | why |
|---|---|---|
| exaggeration | **0.8** | "version 3" sounded right; 1.1 was over the top |
| cfg_weight | 0.5 | default pacing |
| temperature | 0.8 | default |
The sample sets the tone more than settings do: if it sounds flat, the fix is
a livelier sample, not a higher exaggeration.

Per-line settings are recorded in `work/voice/settings.json`.
