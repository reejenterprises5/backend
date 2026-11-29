# Improvement log

Every change made by `pipeline-optimizer` (or a permission change by the manager):
date | change | why / evidence | files | how tested | rollback

| Date | Change | Why | Files | Tested | Rollback |
|------|--------|-----|-------|--------|----------|
| 2026-11-28 | Initial agent system | Production guide | all | synthetic episode end to end | - |
| 2026-11-28 | Default voice -> Kokoro af_heart 0.85 (Chatterbox optional) | Owner prefers Episode 1 AI voice over cloned voice | generate_voice.py, common.py, setup_env.sh, channel/voice/config.json, voiceover skill + agents | 3-line episode generated, voice QA passed, full pipeline passed | set engine to chatterbox in config.json |
| 2026-11-28 | Voice QA: ffmpeg decoding + digits-to-words on transcript | PyAV version clash; false failures on numbers | check_voice.py | re-ran QA on Kokoro lines: all pass | revert commit |
| 2026-11-28 | Saved pipeline/setup_env.sh as the cloud environment's setup script (owner approved) | Sessions start ready instead of installing each time | environment "backend (voice cloning)" | ran the same command from the checkout parent folder: setup complete | remove the script in environment settings |
| 2026-11-28 | Allowed host lfs.github.com on the environment (owner approved) | Git LFS push of final videos was blocked | environment network | ep02 finals pushed | remove host in environment settings |
| 2026-11-28 | Layout check uses measured subtitle box (x 420-1500, y 880-1010) instead of bottom 140 px | ep02 final QA: subtitles overlapped labels in p027/p020 | pipeline/render_scenes.py | 7 ep02 scenes flagged + fixed, final check PASS | revert commit |
| 2026-11-29 | Permanent host Ada (nerdy stick woman) + intro/outro with subscribe ask, from Episode 3 | Owner's request | pipeline/stickman.py (host element), render_scenes.py + prep_script.py (checks), channel/character.md/.json, assets/host-model-sheet.png, channel-style, script-writing, idea-outline, stickman-visuals, youtube-packaging, style-guide, hook-examples, lessons | scratch ep2 (no checks), ep3 without Ada (flagged), ep4 with Ada (clean); model sheet rendered | set from_episode very high in character.json, or revert commit |
| 2026-11-29 | Story/packaging techniques from reference Short (Louisiana Purchase, 19M views) | Owner asked to learn from it | channel/references/, script-writing, idea-outline, shorts-cutting, youtube-packaging, lessons | rules only, no code; visuals not yet studied (vidIQ out of credits) | revert commit |
| 2026-11-29 | Techniques from reference Short 2 (tires on a train): odd-pairing titles, stakes, setback before twist; idea added | Owner asked to learn from it | channel/references/ref-002, script-writing, youtube-packaging, lessons, ideas | rules only; studied from title + snippet (vidIQ out of credits, youtube.com blocked) | revert commit |
