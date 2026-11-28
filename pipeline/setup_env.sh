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
python3 -m pip install -q numpy pillow soundfile faster-whisper kokoro-onnx
# Kokoro model files (the channel voice: af_heart) - ~350 MB, cached outside the repo
KDIR="$HOME/.cache/kokoro"; mkdir -p "$KDIR"
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$KDIR/$f" ] || curl -sSL -o "$KDIR/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
# Optional cloned-voice engine (only if the owner switches back): YT_INSTALL_CHATTERBOX=1
if [ "${YT_INSTALL_CHATTERBOX:-0}" = 1 ]; then
  python3 -m pip install -q torch torchaudio --index-url https://download.pytorch.org/whl/cpu || true
  python3 -m pip install -q chatterbox-tts
fi
# warm the model caches so the first episode doesn't wait on downloads
python3 - <<'PY' || echo "WARN: model warm-up failed (network?) - will download on first use"
from faster_whisper import WhisperModel
WhisperModel("small", device="cpu", compute_type="int8")
print("models cached")
PY
echo "setup complete"
