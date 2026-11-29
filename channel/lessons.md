# Lessons

Newest first. `retrospective-coach` adds a section after every episode;
`performance-analyst` adds audience lessons. Read before starting an episode.

## Hook rule (owner, 2026-11-28)
- Every video opens: "You've used X your whole life, but have you ever wondered...? Most people think..., but the reality is completely different." See `channel/hook-examples.md`. Applies from Episode 2 on; Episode 1 unchanged.

## Voice decision (2026-11-28)
- Owner listened to the cloned voice and prefers the original Episode 1 AI voice:
  **Kokoro `af_heart`, speed 0.85**. Use it for all episodes unless the owner says otherwise.
- Kokoro runs ~1 s per line on CPU (vs ~1 h per episode for Chatterbox), so step 3 now takes minutes.
- Kokoro is deterministic: retake a bad line by nudging speed or fixing the text, not by re-running.
- Whisper writes numbers as digits - the voice checker converts them before comparing.

## Host character (owner, 2026-11-28)
- From Episode 3 every video is explained by **Ada**, a nerdy stick woman (`host`
  element), with an intro after the hook and an outro asking viewers to subscribe.
  Episodes 1-2 stay as they are. Rules: `channel/character.md`.

## Reference: Louisiana Purchase Short (19M views) - 2026-11-29
- Techniques adopted: expectation flip, domino-chain twist, two sides with needs,
  human-scale payoff number, number + famous name in the title, complete mini-story
  Shorts. Full notes: `channel/references/ref-001-louisiana-purchase-short.md`.

## Reference: "Why They Put Tires on a Train" Short - 2026-11-29
- Techniques: odd pairing in the title, a person with something to lose, a setback
  before the twist, history-engineering oddities. Notes: `channel/references/ref-002-*`.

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
