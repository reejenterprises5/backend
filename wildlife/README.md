# Wildlife project (separate from the stickman channel pipeline)

Owner decision 2026-12-22: built from scratch, does not use `episodes/`, `pipeline/`, the Kokoro voice or the stickman style.

- Long videos, target 2 per month, story-driven wildlife documentary style
- Voice: ElevenLabs **George** (voice_id JBFqnCBsd6RMkjVDRZzb, eleven_multilingual_v2), chosen by owner 2026-12-22. Sample pace about 165 words/min; about 1 credit per character
- Clips: Google Flow, made by the owner a few per day from our prompts
- Assembly: here (ffmpeg)
- Always label as AI-generated; animal facts must be checked; no fake "real footage" claims
- ElevenLabs free plan is non-commercial only: needs a paid plan before a monetized upload

`00-old-60s-test/` = the earlier 60-second test (kept for its prompts).

## Video 1: `01-cassowary-father/`
`progress.md` (READ FIRST: where we are, what is next), `script.md` (approved), `factcheck.md`, `shotlist.md`, `flow-prompts.md` (daily batches of 5), `schedule.md`. Change prompts in `build_shots.py`, then run it.
