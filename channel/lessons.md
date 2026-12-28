# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## New survival-story channel (2026-12-28)
- **Check the title gap BEFORE the outline.** The Silo script and voice were finished before anyone searched YouTube for
  the setting; the owner spotted that it was taken. ~25 grain-silo survival videos existed, most under 2 months old
  (e.g. "I Hid Inside a Grain Silo for 200 Days of Endless Snow", RBjhGplqrXM Yellowstone version, F1YLvZRMLsc 25K views).
  Search at least three phrasings of place + "winter", + "zombie", + "secret bunker" first.
- **Narrator: a man's voice.** Owner chose Kokoro `bm_george` (British) for this channel only. The explainer channel keeps `af_heart`.
- Look approved by the owner: painted shots (samples/silo v2).

## Hook rule (owner, 2026-11-28)
- Every video opens: "You've used X your whole life, but have you ever wondered...? Most people think..., but the reality is completely different." See `channel/hook-examples.md`. Applies from Episode 2 on; Episode 1 unchanged.

## Voice decision (2026-11-28)
- Owner listened to the cloned voice and prefers the original Episode 1 AI voice:
  **Kokoro `af_heart`, speed 0.85**. Use it for all episodes unless the owner says otherwise.
- Kokoro runs ~1 s per line on CPU (vs ~1 h per episode for Chatterbox), so step 3 now takes minutes.
- Kokoro is deterministic: retake a bad line by nudging speed or fixing the text, not by re-running.
- Whisper writes numbers as digits - the voice checker converts them before comparing.

## Audience
_(filled in from analytics)_

## Episode 1 (from the production guide; the voice notes apply to the cloned voice, no longer used)
- **Voice sample sets the tone.** A sample read from a script gave a flat clone;
  settings could only partly fix it. Use a lively, unscripted 20-30 s sample.
- **Version 3 is the sweet spot.** Exaggeration 0.8 sounded right; 1.1 was over the top.
- **Time visuals to the final voice.** Animating to a placeholder voice forced a
  re-timing pass that sped scenes up by up to 1.5x.
- **Run one heavy job at a time.** Two jobs sharing the 4 CPU cores slowed both by more than 10x.
- **Share files via Google Drive** with "Anyone with the link"; private links can't be downloaded.
- **Download deliverables right away** - session files are deleted when the session
  ends, until GitHub access is fixed.
- **Very short lines** like "They spin." are the usual voice problem - merge or extend them.
