---
name: environment-setup
description: Installs and verifies everything the episode pipeline needs (ffmpeg, Python deps, Kokoro TTS and its model files, faster-whisper, fonts, git/LFS push access) and how to save it as the cloud environment's setup script. Use in a fresh environment, when a tool is missing, or for the guide's one-time setup.
---

# Environment setup

## Install (idempotent, ~20 min the first time)
```bash
pipeline/heavy.sh bash pipeline/setup_env.sh
```

## Verify - report each as PASS/FAIL
One command runs every check below (~2 s, light - no approval or heavy lock needed):
```bash
python3 pipeline/check_env.py            # exit 0 = READY; --no-push offline; --deep also loads Kokoro + af_heart
```
Never test readiness with ad-hoc imports: the package is `kokoro_onnx`, not
`kokoro` (Episode 3: `import kokoro` raised a false alarm and a needless setup run).
The individual checks, if you need to dig into one:
```bash
ffmpeg -hide_banner -filters | grep -q " subtitles " && echo PASS libass
python3 -c "import numpy, PIL; print('PASS core')"
python3 -c "from kokoro_onnx import Kokoro; print('PASS kokoro')"
ls -la ~/.cache/kokoro/                 # kokoro-v1.0.onnx (~325 MB) + voices-v1.0.bin (~28 MB)
python3 -c "from faster_whisper import WhisperModel; print('PASS whisper')"
git push --dry-run origin HEAD          # GitHub access
git lfs version
```

## One-time setup from the guide
1. **GitHub access** - the Claude GitHub App must be installed on
   `reejenterprises5/backend` (github.com/apps/claude). If push fails, tell the
   manager; until fixed, the owner must download deliverables immediately.
2. **Voice** - no recording needed. The channel uses Kokoro "af_heart" at speed
   0.85 (owner's choice over the cloned voice). Settings: `channel/voice/config.json`.
3. **Save environment setup** - the manager saves `pipeline/setup_env.sh`
   contents as the setup script of the "backend (voice cloning)" cloud
   environment (environment tools; the owner approves the prompt), so future
   sessions start ready.

## Common failures
- Model download blocked -> the manager asks for the exact Hugging Face hosts
  (see permissions-manager).
- `torch` too large / slow -> CPU wheels from download.pytorch.org (setup does this).
- Out of disk -> run asset-cleaner on delivered episodes; clear `~/.cache/pip`.
