#!/usr/bin/env bash
# One-time / per-container setup. Idempotent. Save this as the cloud
# environment's setup script so sessions start ready (~20 min saved).
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v ffmpeg >/dev/null; then
  (apt-get update -qq && apt-get install -y -qq ffmpeg) || echo "WARN: install ffmpeg manually"
fi
command -v git-lfs >/dev/null && git lfs install --local >/dev/null || true
python3 -m pip install -q --upgrade pip
python3 -m pip install -q numpy pillow faster-whisper
# CPU-only torch keeps the download small; chatterbox pulls the rest
python3 -m pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu || true
python3 -m pip install -q chatterbox-tts
# warm the model caches so the first episode doesn't wait on downloads
python3 - <<'PY' || echo "WARN: model warm-up failed (network?) - will download on first use"
from faster_whisper import WhisperModel
WhisperModel("small", device="cpu", compute_type="int8")
from chatterbox.tts import ChatterboxTTS
ChatterboxTTS.from_pretrained(device="cpu")
print("models cached")
PY
echo "setup complete"
