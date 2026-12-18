#!/usr/bin/env python3
"""Step 7: automated final check. Writes final/qa-report.json.

Checks: video/audio lengths match, length matches the timing plan, captions
end inside the video, chapters valid, loudness near -14 LUFS, and extracts
sample frames (with the words that should be spoken there) for a visual check.
Claude cannot hear audio: the owner's single watch-through is the final check.
"""
import argparse
import random
import re
import subprocess
import sys

from PIL import Image, ImageDraw

from common import (episode_dir, episode_format, frame_size, load_json, load_script, now, run, save_json,
                    stream_duration)
from stickman import font


def loudness(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


def video_size(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.strip()
    try:
        w, h = out.split(",")[:2]
        return int(w), int(h)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--samples", type=int, default=8)
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    vertical = episode_format(ep) == "short_vertical"
    want_w, want_h = frame_size(ep)
    final = ep / "final"
    timing = load_json(ep / "work" / "timing.json")
    script = load_script(ep)
    checks, ok = [], True

    def check(name, passed, detail=""):
        nonlocal ok
        ok &= bool(passed)
        checks.append({"check": name, "pass": bool(passed), "detail": detail})
        print(("PASS " if passed else "FAIL ") + name, detail)

    for f in ("episode.mp4", "episode-no-subs.mp4", "captions.srt", "chapters.txt", "script.md"):
        check(f"exists: {f}", (final / f).exists())
    for f in ("episode.mp4", "episode-no-subs.mp4"):
        p = final / f
        if not p.exists():
            continue
        v, au = stream_duration(p, "v"), stream_duration(p, "a")
        check(f"{f}: video/audio length match", v and au and abs(v - au) < 0.15, f"video {v:.2f}s audio {au:.2f}s")
        check(f"{f}: length matches plan", v and abs(v - timing["total"]) < 0.5, f"{v:.2f}s vs plan {timing['total']:.2f}s")
        size = video_size(p)
        check(f"{f}: frame size {want_w}x{want_h}", size == (want_w, want_h), f"{size}")
    if vertical and (final / "episode.mp4").exists():
        v = stream_duration(final / "episode.mp4", "v") or 0
        check("Shorts length <= 3:00", v <= 180, f"{v:.1f}s" + (" (over 60 s: fine for Shorts since 2024)" if v > 60 else ""))
    srt = (final / "captions.srt").read_text() if (final / "captions.srt").exists() else ""
    ends = re.findall(r"--> (\d+):(\d+):(\d+),(\d+)", srt)
    if ends:
        h, m, s, ms = map(int, ends[-1])
        last = h * 3600 + m * 60 + s + ms / 1000
        check("captions end inside video", last <= timing["total"] + 0.1, f"last cue {last:.1f}s")
    chap = (final / "chapters.txt").read_text().splitlines() if (final / "chapters.txt").exists() else []
    check("chapters start at 0:00", bool(chap) and chap[0].startswith("0:00"))
    if vertical:
        check("at least 3 chapters", True, "n/a for Shorts (no chapter markers)")
    else:
        check("at least 3 chapters", len(chap) >= 3, f"{len(chap)} chapters")
    if (final / "episode.mp4").exists():
        lufs = loudness(final / "episode.mp4")
        if vertical:   # Shorts use two-pass loudnorm in assemble.py -> hold them to +-1 LU (ep13: -15.9)
            check("loudness -14 LUFS +-1 LU (Shorts)", lufs is not None and -15.0 <= lufs <= -13.0, f"{lufs} LUFS")
        else:
            check("loudness about -14 LUFS", lufs is not None and -16.5 <= lufs <= -12.5, f"{lufs} LUFS")

    # sample frames for Claude to look at: does the picture match the words?
    by_id = {p["id"]: p for p in script["paragraphs"]}
    segs = timing["segments"]
    random.seed(0)
    picks = sorted(random.sample(range(len(segs)), min(a.samples, len(segs))))
    out = ep / "work" / "frames" / "final-check"
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    tw, th = (960, 540) if not vertical else (480, 853)   # tile picture size
    for i in picks:
        seg = segs[i]
        t = seg["speech_start"] + seg["speech"] * 0.6
        png = out / f"{seg['id']}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", final / "episode.mp4", "-frames:v", "1", png])
        im = Image.open(png).resize((tw, th))
        tile = Image.new("RGB", (tw, th + 100), "white")
        tile.paste(im, (0, 0))
        d = ImageDraw.Draw(tile)
        n = 90 if not vertical else 44
        txt = f"{seg['id']} @ {t:.1f}s  VISUAL: {by_id[seg['id']]['visual'][:n]}"
        d.text((10, th + 12), txt, fill="black", font=font(18))
        d.text((10, th + 42), "SAYS: " + by_id[seg["id"]]["text"][:n + 20], fill="#444", font=font(18))
        tiles.append(tile)
    cols = 2 if not vertical else 4
    sheet = Image.new("RGB", (cols * tw, (th + 100) * ((len(tiles) + cols - 1) // cols)), "white")
    for i, tl in enumerate(tiles):
        sheet.paste(tl, ((i % cols) * tw, (i // cols) * (th + 100)))
    sheet.save(out / "final-contact-sheet.png")
    print("sample frames:", out / "final-contact-sheet.png")

    save_json(final / "qa-report.json", {"checked": now(), "pass": ok, "checks": checks,
                                         "frames_reviewed_by_claude": False, "owner_watched": False})
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
