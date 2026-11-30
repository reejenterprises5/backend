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
`REGENERATE: p004 p017` line. The checker also writes each failing id and its
reasons to the state log (`check_voice: 1 lines need regenerating: p017 (word error 12%)`),
because `work/` is deleted later and retrospectives need it.

## Loop (max 3 rounds per line)
1. Retake the bad ids (`voiceover` skill: speed nudge or text fix - Kokoro is deterministic, so an identical retake changes nothing).
2. Re-check only those: `pipeline/heavy.sh python3 pipeline/check_voice.py EP --only p004 p017`
3. Still failing after 3 tries -> reword/merge the line in the script.

## Record how every flagged line was resolved (required before `voice_check done`)
For EACH id the checker flagged, one state-log line:
```bash
python3 pipeline/state.py EP log "voice p017: regenerated (speed 0.83), re-check OK"
python3 pipeline/state.py EP log "voice p031: accepted - Whisper hears 'Lee' as 'Li' (name), audio fine per transcript"
python3 pipeline/state.py EP log "voice p012: reworded in script (merged with p013), re-check OK"
```
Do not say "voice QA passed" (in a commit or report) while any flagged line has no
resolution line. Ep02: 1 flagged line was never identified or explained.

## What fails a line
- Numbers: Whisper writes digits; the checker converts them to words before comparing.
- Normal lines: word error > 8% (names/terms Whisper mishears can be accepted
  manually - note it in qa.json with `"accepted": "reason"`).
- Short lines (<= 4 words, e.g. "They spin."): ANY difference - the usual problem.
- Pace outside 1.2-4.2 words/s (garbled, rushed, long silences or hallucinated sounds).

## Preview for the owner
```bash
python3 pipeline/voice_preview.py EP      # -> work/voice/preview.mp3 (~30 s)
```
Send it to the manager for the **voice_preview** gate. Claude cannot hear audio:
the owner judges tone. Only after approval AND a resolution log line for every flagged id:
`pipeline/state.py EP step voice_check done`.
