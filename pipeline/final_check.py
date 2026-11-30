#!/usr/bin/env python3
"""Step 7: automated final check. Writes final/qa-report.json.

Checks: video/audio lengths match, length matches the timing plan, captions
end inside the video, chapters valid, loudness near -14 LUFS, sfx cue list written, and extracts
sample frames (with the words that should be spoken there) for a visual check.
Claude cannot hear audio: the owner's single watch-through is the final check.
"""
import argparse
import random
import re
import subprocess
import sys

from PIL import Image, ImageDraw

from common import episode_dir, load_json, load_script, now, run, save_json, stream_duration
from stickman import font


def loudness(path, with_peak=False):
    """Integrated loudness (LUFS); with_peak=True -> (LUFS, true peak dBTP)."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    lufs = float(m[-1]) if m else None
    if not with_peak:
        return lufs
    p = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", err)
    return lufs, (float(p[-1]) if p and p[-1] != "-inf" else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--samples", type=int, default=8)
    a = ap.parse_args()
    ep = episode_dir(a.episode)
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
    srt = (final / "captions.srt").read_text() if (final / "captions.srt").exists() else ""
    ends = re.findall(r"--> (\d+):(\d+):(\d+),(\d+)", srt)
    if ends:
        h, m, s, ms = map(int, ends[-1])
        last = h * 3600 + m * 60 + s + ms / 1000
        check("captions end inside video", last <= timing["total"] + 0.1, f"last cue {last:.1f}s")
    chap = (final / "chapters.txt").read_text().splitlines() if (final / "chapters.txt").exists() else []
    check("chapters start at 0:00", bool(chap) and chap[0].startswith("0:00"))
    check("at least 3 chapters", len(chap) >= 3, f"{len(chap)} chapters")
    if (final / "episode.mp4").exists():
        lufs, tp = loudness(final / "episode.mp4", with_peak=True)
        check("loudness about -14 LUFS", lufs is not None and -16.5 <= lufs <= -12.5, f"{lufs} LUFS")
        check("true peak under -1 dBTP", tp is not None and tp <= -1.0, f"{tp} dBTP")
    # sound effects (pipeline/sfx.py): the cue list must exist so a human can see what was mixed where.
    # Claude cannot hear them - the owner's final watch is the real check of taste and level.
    cues = load_json(ep / "work" / "sfx_cues.json")
    if cues is None:
        check("sfx cue list written (work/sfx_cues.json)", False, "missing - re-run assemble.py")
    else:
        mx = cues.get("mix", {})
        check("sfx cue list written (work/sfx_cues.json)", True,
              f"{len(cues['cues'])} cues ({cues.get('per_minute')}/min), enabled={cues['enabled']}, "
              f"volume {cues['volume_db']} dB vs speech, peak {mx.get('peak_dbfs')} dBFS")
        if cues["enabled"]:
            # Ep03 lesson: at -18 dB the owner heard no effects at all. Audible but under the voice = -6..-12.
            check("sfx level audible but under the voice (-12..-6 dB vs speech)",
                  -12.0 <= float(cues["volume_db"]) <= -6.0, f"{cues['volume_db']} dB")
            check("sfx mix peak under -1 dBFS (limiter)", mx.get("peak_dbfs") is not None and mx["peak_dbfs"] <= -1.0,
                  f"{mx.get('peak_dbfs')} dBFS, limiter max {mx.get('limiter_max_reduction_db')} dB")

    # sample frames for Claude to look at: does the picture match the words?
    by_id = {p["id"]: p for p in script["paragraphs"]}
    segs = timing["segments"]
    random.seed(0)
    picks = sorted(random.sample(range(len(segs)), min(a.samples, len(segs))))
    out = ep / "work" / "frames" / "final-check"
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for i in picks:
        seg = segs[i]
        t = seg["speech_start"] + seg["speech"] * 0.6
        png = out / f"{seg['id']}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", final / "episode.mp4", "-frames:v", "1", png])
        im = Image.open(png).resize((960, 540))
        tile = Image.new("RGB", (960, 640), "white")
        tile.paste(im, (0, 0))
        d = ImageDraw.Draw(tile)
        txt = f"{seg['id']} @ {t:.1f}s  VISUAL: {by_id[seg['id']]['visual'][:90]}"
        d.text((10, 552), txt, fill="black", font=font(18))
        d.text((10, 582), "SAYS: " + by_id[seg["id"]]["text"][:110], fill="#444", font=font(18))
        tiles.append(tile)
    sheet = Image.new("RGB", (1920, 640 * ((len(tiles) + 1) // 2)), "white")
    for i, tl in enumerate(tiles):
        sheet.paste(tl, ((i % 2) * 960, (i // 2) * 640))
    sheet.save(out / "final-contact-sheet.png")
    print("sample frames:", out / "final-contact-sheet.png")

    save_json(final / "qa-report.json", {"checked": now(), "pass": ok, "checks": checks,
                                         "frames_reviewed_by_claude": False, "owner_watched": False})
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
