# Channel voice

**Kokoro, voice `af_heart`, speed 0.85** - the free AI voice from Episode 1.
The owner tried a cloned version of their own voice and preferred this one
(2026-11-28). Settings: `config.json` in this folder. Model files are
downloaded by `pipeline/setup_env.sh` to `~/.cache/kokoro/`.

To try another voice, make a short test first and let the owner decide:
`python3 pipeline/generate_voice.py EP --only p001 --voice am_michael`.

The cloned-voice engine (Chatterbox) is still supported: set `"engine": "chatterbox"`
in `config.json` and put a 20-30 s sample here. This folder is never deleted by cleanup.
