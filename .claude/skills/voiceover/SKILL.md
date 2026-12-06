---
name: voiceover
description: Step 3 - generate the voiceover with the channel voice, Kokoro "am_adam" at speed 0.85 (owner default since 2026-12-06; settings in channel/voice/config.json), one WAV per paragraph, and retake single lines. Use after the script is approved or when voice QA flags lines.
---

# Voiceover (step 3)

**Channel voice: Kokoro, voice `am_adam`, speed 0.85** (default since 2026-12-06; before that `af_heart` 0.85) - the free AI voice
from Episode 1. The owner tried their cloned voice and prefers this one
(2026-11-28). Settings live in `channel/voice/config.json`. Do not switch
voice, engine or speed unless the owner asks.

## Preconditions
```bash
python3 pipeline/state.py EP require script
python3 pipeline/prep_script.py EP          # script.json must match the approved script
ls ~/.cache/kokoro/                         # kokoro-v1.0.onnx + voices-v1.0.bin (setup_env.sh)
```

## Generate (~1 s per line on 4 CPU cores - a 10-min episode takes a few minutes)
```bash
python3 pipeline/state.py EP step voiceover running
pipeline/heavy.sh python3 pipeline/generate_voice.py EP
python3 pipeline/state.py EP step voiceover done
```
It skips lines that already exist, so it's safe to resume.

## Retake specific lines
Kokoro is deterministic - the same text and speed give the same audio, so a
plain retake changes nothing. Options, in order:
1. Tiny speed nudge for that line only: `--only p004 --speed 0.82` (or 0.88).
2. Fix the text: punctuation steers delivery (add a comma for a breath, "?" for
   rising tone, spell out awkward words phonetically in the script, e.g. "Fair-a-day").
   Then `prep_script.py` and regenerate only that id.
3. Very short lines ("They spin.") -> merge into the neighbouring paragraph.

Per-line settings are recorded in `work/voice/settings.json`.

## Other engines (only if the owner asks)
- Other Kokoro voices: `--voice am_michael` etc. Make a short test for the owner first.
- Cloned voice (Chatterbox): set `"engine": "chatterbox"` in
  `channel/voice/config.json`, install with `YT_INSTALL_CHATTERBOX=1 bash pipeline/setup_env.sh`,
  put a sample in `channel/voice/`. Settings: exaggeration 0.8.
