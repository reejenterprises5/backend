#!/usr/bin/env python3
"""Make the voice preview the owner listens to (step 4 gate).

Short plans (predicted length under --full-under, default 90 s, i.e. every
vertical Short): EVERY line, laid out exactly the way build_timing.py and
assemble.py will place it - a 0.5 s lead-in, then each line followed by its
real `pause_after` gap - so the preview has the final pacing and length
(Ep 6: old 35 s-capped preview with 0.35 s gaps was 48.2 s vs final 57.5 s;
Ep 7 manual full preview 48.6 s = final 48.5 s).

Long plans: a ~--seconds sample (hook, then lines from the middle), still with
each line's real `pause_after` gap. --full forces every line.

Always prints the predicted final video length (= build_timing.py total).
Output: work/voice/preview.mp3 (or --out PATH)
"""
import argparse
import subprocess
from pathlib import Path

import numpy as np

from common import episode_dir, fmt_ts, load_script, run, voice_path

SR = 24000  # Kokoro's native rate


def read_pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--seconds", type=float, default=30, help="sample length for long plans (default 30)")
    ap.add_argument("--full-under", type=float, default=90,
                    help="plans predicted shorter than this get every line (default 90 s)")
    ap.add_argument("--full", action="store_true", help="every line, whatever the length")
    ap.add_argument("--lead-in", type=float, default=0.5, help="silence before the first line (= build_timing.py)")
    ap.add_argument("--out", help="output mp3 (default work/voice/preview.mp3)")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    paras = load_script(ep)["paragraphs"]

    clips, missing = {}, []
    for p in paras:
        f = voice_path(ep, p["id"])
        if f.exists():
            clips[p["id"]] = read_pcm(f)
        else:
            missing.append(p["id"])
    speech = sum(len(c) for c in clips.values()) / SR
    pauses = sum(p["pause_after"] for p in paras)
    predicted = a.lead_in + speech + pauses

    full = a.full or predicted < a.full_under
    if full:
        picked = [p for p in paras if p["id"] in clips]
    else:  # long-form sample: hook, then the middle onwards, until ~a.seconds
        order = paras[:2] + paras[len(paras) // 2:]
        picked, total = [], a.lead_in
        for p in order:
            if p["id"] not in clips:
                continue
            picked.append(p)
            total += len(clips[p["id"]]) / SR + p["pause_after"]
            if total >= a.seconds:
                break

    # same placement as build_timing.py: lead-in, then line + its pause_after
    t, starts = a.lead_in, []
    for p in picked:
        starts.append(t)
        t += len(clips[p["id"]]) / SR + p["pause_after"]
    track = np.zeros(int(round(t * SR)) + 1, dtype=np.int16)
    for p, s in zip(picked, starts):
        c = clips[p["id"]]
        i = int(round(s * SR))
        track[i:i + len(c)] = c[: len(track) - i]

    out = Path(a.out) if a.out else ep / "work" / "voice" / "preview.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    raw = out.with_name(out.name + ".raw")
    raw.write_bytes(track.tobytes())
    try:
        run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", SR, "-ac", 1, "-i", raw, "-b:a", "160k", out])
    finally:
        raw.unlink(missing_ok=True)

    words = sum(len(p["tts_text"].split()) for p in paras)
    mode = "full (every line, real gaps)" if full else f"sample of {len(picked)}/{len(paras)} lines, real gaps"
    print(f"preview: {out}  {t:.1f}s  [{mode}]")
    print(f"predicted final video: {predicted:.1f}s ({fmt_ts(predicted)}) = lead-in {a.lead_in:.1f}"
          f" + speech {speech:.1f} + pauses {pauses:.1f}; {len(paras)} lines, {words} words")
    if missing:
        print(f"WARN missing voice for {', '.join(missing)} - preview and prediction leave them out")


if __name__ == "__main__":
    main()
