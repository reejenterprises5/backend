#!/usr/bin/env python3
"""Generate the channel's default intro (<= 6 s) and outro (<= 15 s, with end-screen space).

Channel style: off-white background, black ink, one orange spark. Sounds come from
pipeline/make_sfx.py (synthesized locally). Output: channel/intro.mp4, channel/outro.mp4,
used by `assemble.py EP --intro --outro`.

The channel name/tagline come from channel/brand.json ({"name": "...", "tagline": "..."}) or
--name/--tagline. With no name the intro is just the stickman and the spark.

    pipeline/heavy.sh python3 pipeline/make_intro_outro.py
    python3 pipeline/make_intro_outro.py --name "My Channel" --tagline "Big ideas, tiny drawings" --only intro

The outro leaves two empty areas for YouTube end-screen elements (a video on the right, the
subscribe/channel circle in the middle), drawn as faint outlines; set them up in YouTube Studio
over the last ~10 s. Claude cannot hear audio - the owner should listen to both clips.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

import make_sfx
from common import CHANNEL, VIDEO
from stickman import DRAW, H, W, Canvas

FPS, SR = VIDEO["fps"], make_sfx.SR


def build_audio(dur, hits, level=0.3):
    """hits: [(seconds, effect_name)] -> int16 mono track of length dur."""
    track = np.zeros(int(dur * SR))
    for t, name in hits:
        x = make_sfx.finish(make_sfx.EFFECTS[name]()).astype(np.float64) / 32768 * level
        s = int(t * SR)
        track[s:s + len(x)] += x[: len(track) - s]
    return np.round(np.clip(track, -1, 1) * 32767).astype(np.int16)


def render(out: Path, dur: float, els: list, hits, ss: int):
    wav = out.with_suffix(".wav")
    make_sfx.write_wav(wav, build_audio(dur, hits))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                           "-r", str(FPS), "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", "-c:a", "aac", "-b:a", "128k",
                           "-ac", "1", "-ar", str(SR), "-shortest", "-movflags", "+faststart", str(out)],
                          stdin=subprocess.PIPE)
    n = round(dur * FPS)
    for f in range(n):
        t = f / FPS
        cv = Canvas(ss)
        for el in els:
            if t >= el["at"]:
                DRAW[el["type"]](cv, el, min(1.0, (t - el["at"]) / el.get("dur", 0.5)), t)
        ff.stdin.write(cv.finish().tobytes())
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit(f"ffmpeg failed on {out.name}")
    wav.unlink()
    print(f"wrote {out} ({n / FPS:.1f}s)")


def intro_elements(name, tagline):
    els = [{"type": "spark", "x": 1230, "y": 330, "r": 90, "at": 0.3, "dur": 0.4},
           {"type": "stickman", "x": 560, "y": 880, "h": 480, "pose": "wave", "at": 0.7, "dur": 0.6}]
    if name:
        els.append({"type": "text", "text": name, "x": 1230, "y": 560, "size": 112, "at": 1.3, "dur": 0.6})
        els.append({"type": "path", "points": [[1230 - 40 * len(name) // 2 * 1.4, 650], [1230 + 40 * len(name) // 2 * 1.4, 650]],
                    "color": "accent", "width": 8, "at": 1.8, "dur": 0.5})
    if tagline:
        els.append({"type": "text", "text": tagline, "x": 1230, "y": 740, "size": 46, "color": "muted", "at": 2.1, "dur": 0.6})
    return els


def outro_elements():
    return [{"type": "stickman", "x": 330, "y": 900, "h": 460, "pose": "wave", "at": 0.3, "dur": 0.6},
            {"type": "text", "text": "Thanks for watching!", "x": 1100, "y": 130, "size": 84, "at": 0.8, "dur": 0.6},
            {"type": "spark", "x": 1700, "y": 130, "r": 50, "at": 1.2, "dur": 0.4},
            # end-screen space (YouTube Studio: end screen elements go over these, from ~second 4)
            {"type": "circle", "x": 760, "y": 560, "r": 150, "color": "muted", "width": 4, "at": 1.6, "dur": 0.8},
            {"type": "box", "xy": [1060, 330, 1780, 735], "color": "muted", "width": 4, "at": 1.8, "dur": 0.8}]


def main():
    ap = argparse.ArgumentParser()
    brand = {}
    bf = CHANNEL / "brand.json"
    if bf.exists():
        brand = json.loads(bf.read_text())
    ap.add_argument("--name", default=brand.get("name", ""))
    ap.add_argument("--tagline", default=brand.get("tagline", ""))
    ap.add_argument("--only", choices=["intro", "outro"])
    ap.add_argument("--intro-seconds", type=float, default=4.5)
    ap.add_argument("--outro-seconds", type=float, default=12.0)
    ap.add_argument("--ss", type=int, default=2)
    a = ap.parse_args()
    if a.intro_seconds > 6 or a.outro_seconds > 15:
        sys.exit("intro must be <= 6 s and outro <= 15 s")
    if a.only in (None, "intro"):
        render(CHANNEL / "intro.mp4", a.intro_seconds, intro_elements(a.name, a.tagline),
               [(0.3, "pop"), (0.7, "whoosh"), (1.4, "boop")], a.ss)
    if a.only in (None, "outro"):
        render(CHANNEL / "outro.mp4", a.outro_seconds, outro_elements(), [(0.3, "whoosh"), (0.9, "ding")], a.ss)


if __name__ == "__main__":
    main()
