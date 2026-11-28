# Improvement log

Every change made by `pipeline-optimizer` (or a permission change by the manager):
date | change | why / evidence | files | how tested | rollback

| Date | Change | Why | Files | Tested | Rollback |
|------|--------|-----|-------|--------|----------|
| 2026-11-28 | Initial agent system | Production guide | all | synthetic episode end to end | - |
| 2026-11-28 | Default voice -> Kokoro af_heart 0.85 (Chatterbox optional) | Owner prefers Episode 1 AI voice over cloned voice | generate_voice.py, common.py, setup_env.sh, channel/voice/config.json, voiceover skill + agents | 3-line episode generated, voice QA passed, full pipeline passed | set engine to chatterbox in config.json |
| 2026-11-28 | Voice QA: ffmpeg decoding + digits-to-words on transcript | PyAV version clash; false failures on numbers | check_voice.py | re-ran QA on Kokoro lines: all pass | revert commit |
| 2026-11-28 | Saved pipeline/setup_env.sh as the cloud environment's setup script (owner approved) | Sessions start ready instead of installing each time | environment "backend (voice cloning)" | ran the same command from the checkout parent folder: setup complete | remove the script in environment settings |
| 2026-11-28 | Renderer: new elements cross, scissors, wheel, gauge, doors, group (+ fill/dash, stickman angle, allow_overlap); checker looks inside groups; static sparks no longer force per-frame redraws | Episode 3 needed elevators, moving cars and a saboteur; the library could not draw them | pipeline/stickman.py, pipeline/render_scenes.py, stickman-visuals skill | each element on a scratch scene; full Episode 3 render + layout check 0 issues; existing elements unchanged (additive) | revert commit ed2a833 |
