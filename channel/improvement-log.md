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
| 2026-11-29 | Pin av>=14,<17 in setup_env.sh | av 19 breaks faster-whisper 1.2.1 (metadata_errors TypeError) in fresh ep03 container | pipeline/setup_env.sh | setup-engineer: Kokoro test line generated + transcribed correctly with av 16.1.0 | revert commit |
| 2026-11-29 | stickman.py: drop character, write-on text, dashed paths, slide-in (from); render_scenes layout check covers drops; reusable intro sting channel/intro-sting/intro_sting.py | ep03 needed Drip + "Behind the Walls" sting | pipeline/stickman.py, pipeline/render_scenes.py, stickman-visuals skill, channel/intro-sting/ | visual-artist scratch scene + all 55 ep03 scenes rendered, layout check 0 issues | revert commit (additive only) |
| 2026-11-29 | assemble.py: captions join spelled-out letters ("P S I" -> psi, "S E I" -> SEI) via display_text/DISPLAY_MAP | ep03 subtitles showed "P S I" | pipeline/assemble.py | ep03 re-assembled: 0 "P S I" in captions, durations unchanged | revert commit |
