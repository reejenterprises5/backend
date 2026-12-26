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
| 2026-12-26 | Renderer: opt-in dark full-colour scenes (background, fills, opacity, glow, movement, water, flow, snow, stars, steam, camera, fades, shiver/lie poses); checker covers movement, camera, pipes and contrast | Owner approved the dark look for ep03; outline "Renderer limits" listed what was missing | pipeline/stickman.py, pipeline/render_scenes.py, stickman-visuals skill + examples/dark-cutaway.json, channel/style-guide.md | all 49 ep02 scenes: 1,304 sampled frames pixel-identical before/after, 8 full scene renders byte-identical; same 127 issues on deliberately broken layouts; scratch episode through final_check PASS; 10 s ep03 sample. Speed: usual style ~0.7 s per video second before, ~0.6 after; dark sample ~2.0 | revert the commit that adds this row |
