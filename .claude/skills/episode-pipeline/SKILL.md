---
name: episode-pipeline
description: The manager's playbook for producing one YouTube episode end to end - the 7 steps from the production guide, which subagent does each, the approval gates, state tracking, heavy-job rules and saving. Use when starting, resuming or checking the status of an episode.
---

# Episode pipeline

Source: "YouTube Episode Production Guide". About 3-4 h per episode, ~20-30
min of the owner's time. Commands run from the repo root; `EP` = the episode
folder, e.g. `episodes/ep02-how-batteries-work`.

## Start / resume
```bash
python3 pipeline/new_episode.py "how batteries work" --minutes 10   # prints EP
python3 pipeline/new_episode.py "are we alone" --format short_vertical [--number 14]   # a Short (1 min, 1080x1920)
python3 pipeline/state.py EP show                                   # resume: where are we?
```
If `setup` isn't done in this environment, run `setup-engineer` first.

## The steps

| # | Step | Subagent | Output | Gate after |
|---|------|----------|--------|-----------|
| 1 | Idea + outline (~10 min) | idea-strategist | `01-outline.md` | **outline** |
| 2 | Script (~20 min) | scriptwriter -> fact-checker | `02-script.md`, `02-factcheck.md`, `script.json` | **script** |
| 3 | Voiceover (Kokoro af_heart; Shorts: ElevenLabs Adam, made by the manager) | voiceover-producer (long) / manager (Shorts) | `work/voice/pNNN.wav` | - |
| 4 | Voice check (~15 min) | voice-qa-inspector | `work/voice/qa.json`, `preview.mp3` | **voice_preview** |
| 5 | Visuals (~1-2 h) | visual-artist | `work/timing.json`, `scenes.json`, `work/renders/scenes/` | - |
| 6 | Assembly (~20 min) | video-assembler | `final/*` | - |
| 7 | Final check + delivery | final-qa-inspector -> delivery-manager (+ packaging-specialist) | `final/qa-report.json`, pushed | **final_watch** |
| after | Improve | retrospective-coach -> pipeline-optimizer; later performance-analyst, audience-listener, trend-scout | `channel/*` | - |
| after | Cleanup | asset-cleaner | only `final/` + `state.json` remain | - |

For each step:
```bash
python3 pipeline/state.py EP step <step> running
# ... delegate to the subagent ...
python3 pipeline/state.py EP step <step> done     # or failed
```
Step names: setup idea script voiceover voice_check visuals assembly final_check delivered cleaned.

**Final-QA brief:** tell final-qa-inspector to mark `final_check` done **only after the owner's
`final_watch` approval** - an automated PASS alone is not enough (final-qa skill; ep15 brief got this wrong).

**Waits that are not gates** (worker restart, download retry, permission prompt, stalled subagent):
log them so the retrospective can explain the gap -
`python3 pipeline/state.py EP log --wait "voice: waiting for ElevenLabs download"` (logged as
`WAIT: ...`; the next log line ends it). Ep15 had 2 h and 4 h gaps with no reason logged.

## Approval gates (owner decisions)
Ask the owner in one short message with exactly what to decide:
- **outline**: show title options, hook, chapter list. "Approve or change?"
  For a Short also ask: reference video/look, and confirm the voice (default ElevenLabs Adam, see voiceover skill; Kokoro am_adam 0.85 fallback). Target 125-135 words for ElevenLabs Adam - see the outline's "Short setup" block.
- **script**: link the script + fact-check CHECK items. Nothing is recorded before this.
- **voice_preview**: give `work/voice/preview.mp3` (~30 s). "Does the tone sound right?"
- **final_watch**: give `final/episode.mp4`. "Please watch once - I can't hear audio."

Record: `python3 pipeline/state.py EP approve <gate> --note "<what they said>"`.
Downstream subagents verify with `pipeline/state.py EP require <gate>`.
If the owner changes the script after voice exists: regenerate only changed
paragraphs (`generate_voice.py --only ...`), then redo steps 4-7.

## Heavy jobs - one at a time
Prefix heavy commands with `pipeline/heavy.sh` (an exclusive lock). Heavy:
generate_voice, check_voice, render_scenes (full render), assemble, setup installs.
Run long ones in the background and keep the owner posted. Light work
(packaging, trend research, fact-checking) can run alongside.

## Saving
After every step, `delivery-manager` commits + pushes text outputs. Videos go
through Git LFS at delivery. Session files vanish when a session ends - if push
isn't working, tell the owner to download deliverables right away.

## Done = 
`final/` has episode.mp4, episode-no-subs.mp4, captions.srt, chapters.txt,
script.md, qa-report.json (pass), metadata.md if requested; pushed; owner
approved final_watch; retrospective done; cleanup done.
