#!/usr/bin/env bash
# Run a heavy job (voice generation, transcription, rendering, encoding) with an
# exclusive lock. Lesson from Episode 1: two heavy jobs sharing the 4 CPU cores
# slowed both down by more than 10x. A second heavy job waits for the first.
#
#   pipeline/heavy.sh python3 pipeline/generate_voice.py episodes/ep02-...
set -euo pipefail
LOCK="${YT_HEAVY_LOCK:-/tmp/yt-heavy-job.lock}"
exec 9>"$LOCK"
if ! flock -n 9; then
  echo "[heavy] another heavy job is running; waiting for it to finish..." >&2
  flock 9
fi
echo "[heavy] lock acquired: $*" >&2
"$@"
