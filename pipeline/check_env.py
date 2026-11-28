#!/usr/bin/env python3
"""Readiness check: is this environment ready to make an episode? Prints PASS / FAIL / WARN
per item (the checks from the `environment-setup` skill) and exits 1 if anything required fails.

Use this - never ad-hoc imports (Episode 3: `import kokoro` failed because the package is
`kokoro_onnx`, and that false alarm caused a needless setup run). Light: no models are
loaded unless --deep, so it can run while waiting at an owner gate.

    python3 pipeline/check_env.py              # ~5 s
    python3 pipeline/check_env.py --no-push    # skip the GitHub push dry-run (offline)
    pipeline/heavy.sh python3 pipeline/check_env.py --deep   # also load Kokoro + af_heart

FAIL -> run the `setup-engineer` (pipeline/setup_env.sh). Push FAIL -> tell the manager.
"""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

from common import REPO, voice_config

results = []


def report(status, name, detail=""):
    results.append(status)
    print(f"{status:4} {name}" + (f" - {detail}" if detail else ""), flush=True)


def sh(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=REPO)
        return r.returncode, (r.stdout + r.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)


def py_import(name, code):
    rc, out = sh([sys.executable, "-c", code], timeout=120)
    report("PASS" if rc == 0 else "FAIL", name, "" if rc == 0 else out.splitlines()[-1][:160] if out else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-push", action="store_true", help="skip `git push --dry-run` (needs network)")
    ap.add_argument("--deep", action="store_true", help="also load the Kokoro model and check the af_heart voice")
    a = ap.parse_args()

    # ffmpeg with libass (burned-in subtitles need the `subtitles` filter)
    if shutil.which("ffmpeg"):
        rc, out = sh(["ffmpeg", "-hide_banner", "-filters"])
        report("PASS" if " subtitles " in out else "FAIL", "ffmpeg + libass", "" if " subtitles " in out else "no subtitles filter")
    else:
        report("FAIL", "ffmpeg", "not installed")
    report("PASS" if shutil.which("ffprobe") else "FAIL", "ffprobe")

    py_import("python core (numpy, PIL, soundfile)", "import numpy, PIL, soundfile")
    py_import("kokoro (kokoro_onnx)", "from kokoro_onnx import Kokoro")
    py_import("faster-whisper", "from faster_whisper import WhisperModel")

    cfg = voice_config()["kokoro"]
    kdir = Path(os.path.expanduser(cfg["model_dir"]))
    for f, min_mb in (("kokoro-v1.0.onnx", 300), ("voices-v1.0.bin", 20)):
        p = kdir / f
        mb = p.stat().st_size / 1e6 if p.exists() else 0
        report("PASS" if mb >= min_mb else "FAIL", f"kokoro model file {f}", f"{mb:.0f} MB in {kdir}")

    hub = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    cached = any(hub.glob("models--*faster-whisper-small*"))
    report("PASS" if cached else "WARN", "whisper 'small' model cached", "" if cached else "downloads on first check_voice run")

    sys.path.insert(0, str(REPO / "pipeline"))
    from stickman import FONT_CANDIDATES, HAND_FONT
    fonts = [p for p in [HAND_FONT, *map(Path, FONT_CANDIDATES)] if p.exists()]
    report("PASS" if fonts else "WARN", "drawing font", str(fonts[0]) if fonts else "PIL default font - text will look wrong")
    rc, out = sh(["fc-list", ":family=Inter"]) if shutil.which("fc-list") else (1, "")
    report("PASS" if rc == 0 and out else "WARN", "subtitle font Inter", "" if out else "libass will fall back to another font")

    rc, out = sh(["git", "lfs", "version"])
    report("PASS" if rc == 0 else "FAIL", "git lfs", out.splitlines()[0] if rc == 0 and out else "not installed")
    if not a.no_push:
        rc, out = sh(["git", "push", "--dry-run", "origin", "HEAD"], timeout=60)
        report("PASS" if rc == 0 else "FAIL", "GitHub push (dry run)", "" if rc == 0 else (out.splitlines() or [""])[-1][:160])

    if a.deep:
        code = (f"from kokoro_onnx import Kokoro; k = Kokoro({str(kdir / 'kokoro-v1.0.onnx')!r}, "
                f"{str(kdir / 'voices-v1.0.bin')!r}); v = k.get_voices(); "
                f"assert {cfg['voice']!r} in v, 'voice missing'")
        py_import(f"kokoro loads + voice {cfg['voice']}", code)

    fails = results.count("FAIL")
    print(f"\n{'READY' if not fails else 'NOT READY'}: {results.count('PASS')} pass, {fails} fail, "
          f"{results.count('WARN')} warn" + ("" if not fails else " - run setup-engineer (pipeline/setup_env.sh)"))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
