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
python3 pipeline/new_episode.py "why the sky is blue" --minutes 1 --vertical   # Short: state.json vertical=true
python3 pipeline/state.py EP set vertical true|false                # fix the flag later
python3 pipeline/state.py EP show                                   # resume: where are we?
```
If `setup` isn't done in this environment, run `setup-engineer` first.

## The steps

| # | Step | Subagent | Output | Gate after |
|---|------|----------|--------|-----------|
| 1 | Idea + outline (~10 min) | idea-strategist | `01-outline.md` | **outline** |
| 2 | Script (~20 min) | scriptwriter -> fact-checker | `02-script.md`, `02-factcheck.md`, `script.json` | **script** |
| 3 | Voiceover (Kokoro af_heart, a few min) | voiceover-producer | `work/voice/pNNN.wav` | - |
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
"done" = the agent's work for that step is finished (e.g. voice_check done when the preview is
built, final_check done when final_check.py + the frame review PASS). Owner gates are recorded
separately with `state.py EP approve <gate>`; the next step checks `state.py EP require <gate>`,
never the step status. Owner asks for changes -> set the step back to `running`.
Step names: setup idea script voiceover voice_check visuals assembly final_check delivered cleaned.

## Approval gates (owner decisions)
Ask the owner in one short message with exactly what to decide:
- **outline**: show title options, hook, chapter list. "Approve or change?"
- **script**: link the script + fact-check CHECK items. Nothing is recorded before this.
- **voice_preview**: give `work/voice/preview.mp3` (Shorts: full length with real pauses; long-form: ~30 s sample) + the predicted final length it prints. "Does the tone sound right?"
- **final_watch**: give `final/episode.mp4`. "Please watch once - I can't hear audio."

Record: `python3 pipeline/state.py EP approve <gate> --note "<owner's exact reply>"`.
Always pass `--note` with the owner's EXACT words, copied verbatim (e.g. `--note "Approve + show °F too"`),
including any change they asked for; the tool warns when the note is empty. Forgot it? Do NOT re-run
`approve` (that moves the approval time); add `state.py EP log "owner words for <gate>: <exact reply>"`.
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
