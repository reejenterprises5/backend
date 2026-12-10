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

## Preview for the owner
```bash
python3 pipeline/voice_preview.py EP      # -> work/voice/preview.mp3
```
Plans under 90 s (every Short): every line with the real `pause_after` gaps and the
0.5 s lead-in, so the preview length = the final video length. Long plans: a ~30 s
sample with real gaps (`--full` for every line). It prints the predicted final length;
pass that number to the manager with the preview.
Send it to the manager for the **voice_preview** gate. Claude cannot hear audio:
the owner judges tone.

**Done rule:** "done" = your work is finished; the owner's gate is recorded separately.
When every line passes and the preview is built, run `pipeline/state.py EP step voice_check done`
(do not wait for the owner). The manager records the owner's answer with
`state.py EP approve voice_preview --note "<exact reply>"`, and timing/visuals start only after
`state.py EP require voice_preview` passes. If the owner asks for retakes, set
`step voice_check running` again and redo the loop.
