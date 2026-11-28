#!/usr/bin/env python3
"""Make the ~30 second voice preview the owner listens to (step 4 gate).

Takes the hook plus lines from the middle, so tone across the episode is heard.
Output: work/voice/preview.mp3
"""
import argparse
import tempfile
from pathlib import Path

from common import episode_dir, ffprobe_duration, load_script, run, voice_path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--seconds", type=float, default=30)
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    paras = load_script(ep)["paragraphs"]
    order = paras[:2] + paras[len(paras) // 2:]  # hook, then middle onwards
    picked, total = [], 0.0
    for p in order:
        f = voice_path(ep, p["id"])
        if not f.exists():
            continue
        picked.append(f); total += ffprobe_duration(f) + 0.4
        if total >= a.seconds:
            break
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in picked:
            lst.write(f"file '{f}'\n")
    out = ep / "work" / "voice" / "preview.mp3"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name,
         "-af", "apad=pad_dur=0.4", "-t", str(a.seconds + 5), "-b:a", "160k", out])
    Path(lst.name).unlink()
    print(out)


if __name__ == "__main__":
    main()
