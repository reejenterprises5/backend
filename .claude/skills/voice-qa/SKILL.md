---
name: voice-qa
description: Step 4 - transcribe every voice line with Whisper, compare to the script, regenerate slips (especially very short lines), and build the 30-second preview for the owner. Use after voice generation.
---

# Voice QA (step 4)

```bash
python3 pipeline/state.py EP step voice_check running
pipeline/heavy.sh python3 pipeline/check_voice.py EP          # exit 2 = some lines bad
```
Output: `work/voice/qa.json` (expected vs heard, error, pace) and a
`REGENERATE: p004 p017` line.

## Loop (max 3 rounds per line)
1. Retake the bad ids (`voiceover` skill: speed nudge or text fix - Kokoro is deterministic, so an identical retake changes nothing).
2. Re-check only those: `pipeline/heavy.sh python3 pipeline/check_voice.py EP --only p004 p017`
3. Still failing after 3 tries -> reword/merge the line in the script.

## What fails a line
- Numbers: Whisper writes digits; the checker converts them to words before comparing.
- Normal lines: word error > 8% (names/terms Whisper mishears can be accepted
  manually - note it in qa.json with `"accepted": "reason"`).
- Short lines (<= 4 words, e.g. "They spin."): ANY difference - the usual problem.
- Pace outside 1.2-4.2 words/s (garbled, rushed, long silences or hallucinated sounds).

## Warnings (never fail a line)
`WARN comma after 'So' not in transcript ... - listen at 0.3 s`: the script has a
comma/sentence break that Whisper did not write, which usually means the voice did not
pause there (ep13: "So are we alone", "you like, comment"). Claude cannot hear
audio - list these spots for the owner with the voice preview ("please listen at
p001 0.3 s"); retake only if the owner hears a problem.

qa.json also keeps `word_starts` (Whisper word times per line); `build_timing.py`
copies them into `timing.json` so `word:N` visual cues hit the real word. A retaken
line must be re-checked (`--only`) or its stale times are ignored (even spread).

## Preview for the owner
```bash
python3 pipeline/voice_preview.py EP      # -> work/voice/preview.mp3 (~30 s)
```
Send it to the manager for the **voice_preview** gate. Claude cannot hear audio:
the owner judges tone. Only after approval: `pipeline/state.py EP step voice_check done`.
