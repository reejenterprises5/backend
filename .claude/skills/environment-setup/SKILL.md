---
name: environment-setup
description: Installs and verifies everything the episode pipeline needs (ffmpeg, Python deps, Chatterbox TTS, faster-whisper, model caches, fonts, git/LFS push access, voice sample) and how to save it as the cloud environment's setup script. Use in a fresh environment, when a tool is missing, or for the guide's one-time setup.
---

# Environment setup

## Install (idempotent, ~20 min the first time)
```bash
pipeline/heavy.sh bash pipeline/setup_env.sh
```

## Verify - report each as PASS/FAIL
```bash
ffmpeg -hide_banner -filters | grep -q " subtitles " && echo PASS libass
python3 -c "import numpy, PIL; print('PASS core')"
python3 -c "from chatterbox.tts import ChatterboxTTS; print('PASS chatterbox')"
python3 -c "from faster_whisper import WhisperModel; print('PASS whisper')"
ls channel/voice/                       # a 20-30 s lively voice sample must be here
git push --dry-run origin HEAD          # GitHub access
git lfs version
```

## One-time setup from the guide
1. **GitHub access** - the Claude GitHub App must be installed on
   `reejenterprises5/backend` (github.com/apps/claude). If push fails, tell the
   manager; until fixed, the owner must download deliverables immediately.
2. **Lively voice sample** - the owner records 20-30 s, unscripted, telling
   something they're excited about, slightly more animated than feels natural.
   Save as `channel/voice/sample.wav` (wav, mono, 24 kHz+). A sample read from a
   script gives a flat clone (Episode 1 lesson). Check: 15-40 s long, no music,
   no long silences:
   `ffprobe -v error -show_entries format=duration -of csv=p=0 channel/voice/sample.wav`
3. **Save environment setup** - the manager saves `pipeline/setup_env.sh`
   contents as the setup script of the "backend (voice cloning)" cloud
   environment (environment tools; the owner approves the prompt), so future
   sessions start ready.

## Common failures
- Model download blocked -> the manager asks for the exact Hugging Face hosts
  (see permissions-manager).
- `torch` too large / slow -> CPU wheels from download.pytorch.org (setup does this).
- Out of disk -> run asset-cleaner on delivered episodes; clear `~/.cache/pip`.
