#!/usr/bin/env python3
"""Environment self-test, run at the end of setup_env.sh. Fails loudly (exit 1) instead of letting the setup-engineer
debug it in the middle of an episode.

    python3 pipeline/selftest_env.py [--sfx-dir DIR]

Checks: python packages import (av must work with faster-whisper: av 19 broke it, so av is pinned to <16), ffmpeg is
installed, and one SFX wav is real audio (not a Git LFS pointer file: fix with `git lfs pull --include "channel/sfx/*"`).
"""
import argparse
import importlib
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def run_checks(sfx_dir: Path) -> list[str]:
    bad = []
    for mod in ("numpy", "PIL", "soundfile", "av", "faster_whisper", "kokoro_onnx"):
        try:
            importlib.import_module(mod)
        except Exception as e:  # noqa: BLE001
            bad.append(f"import {mod} failed: {type(e).__name__}: {e}" + (
                " (pip pinned av>=14,<16: run `python3 -m pip install 'av>=14,<16'`)" if mod in ("av", "faster_whisper") else ""))
    if not shutil.which("ffmpeg"):
        bad.append("ffmpeg not installed")
    wavs = sorted(sfx_dir.glob("*.wav"))
    if not wavs:
        bad.append(f"no SFX wav files in {sfx_dir}")
    else:
        w = next((x for x in wavs if x.name != "preview-all.wav"), wavs[0])
        head = w.read_bytes()[:64]
        if head.startswith(b"version https://git-lfs"):
            bad.append(f"{w.name} is a Git LFS pointer, not audio: run `git lfs pull --include \"channel/sfx/*\"`")
        elif shutil.which("ffmpeg"):
            r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(w), "-f", "s16le", "-ac", "1", "-ar", "48000", "-"],
                               capture_output=True)
            if r.returncode != 0 or len(r.stdout) < 2000:
                bad.append(f"could not read SFX {w.name} with ffmpeg: {r.stderr.decode()[:200]}")
    return bad


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sfx-dir", type=Path, default=REPO / "channel" / "sfx")
    a = ap.parse_args()
    bad = run_checks(a.sfx_dir)
    for b in bad:
        print("SELFTEST FAIL:", b, file=sys.stderr)
    if bad:
        sys.exit(1)
    print("selftest ok: packages import, ffmpeg present, SFX readable")


if __name__ == "__main__":
    main()
