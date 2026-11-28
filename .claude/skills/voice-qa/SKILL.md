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
- A passing line can still hide a wrong NAME (Episode 3: "Elisha" heard as
  "Alicia" passed at 2.9%). Read the `flags` in qa.json - each name Whisper
  didn't hear back is listed there - and make sure that line is in the preview.
- Short lines (<= 4 words, e.g. "They spin."): ANY difference - the usual problem.
- Pace outside 1.2-4.2 words/s (garbled, rushed, long silences or hallucinated sounds).

## Preview for the owner
```bash
python3 pipeline/voice_preview.py EP      # -> work/voice/preview.mp3: ~30 s tone sample + every name line
python3 pipeline/voice_preview.py EP --lines p001 p006 p034   # exact lines, if you need to hand-pick
```
**Every name line goes in the preview.** The default adds every line with a
capitalised name after the tone sample and prints what plays when (e.g.
`0:41 p006 names: Elisha Otis`). Check its list: if it missed a name (a name
at the start of a sentence, a name in lower case), rebuild with `--lines` and
ALL the ids you want - the printed ones plus the missed line (`--lines`
replaces the automatic picks).
Send the manager the file AND the printed list for the **voice_preview** gate.
Claude cannot hear audio: the owner's ear is the only check on tone and names. Only after approval: `pipeline/state.py EP step voice_check done`.
