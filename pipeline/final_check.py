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

import clips
import sfx
from PIL import Image, ImageDraw

from common import episode_dir, ffprobe_duration, load_json, load_script, now, run, save_json, stream_duration
from stickman import font


def fmt(sec):
    return f"{int(sec) // 60}:{int(sec) % 60:02d}"


def loudness(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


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
        lufs = loudness(final / "episode.mp4")
        check("loudness about -14 LUFS", lufs is not None and -16.5 <= lufs <= -12.5, f"{lufs} LUFS")

    # sound effects (only when the episode has cues; episodes without any are unaffected)
    try:
        cues = sfx.resolve(ep, script, timing)
    except (ValueError, KeyError) as e:
        cues = []
        check("sfx cues resolve", False, str(e))
    if cues:
        total = timing["total"]
        bad = [c for c in cues if not (0 <= c["t"] <= total - 0.2)]
        check("sfx cues inside video", not bad, f"{len(cues)} cues, {len(bad)} outside 0-{total:.1f}s: "
              + ", ".join(f"{c['name']}@{c['t']}" for c in bad[:5]))
        missing = sorted({c["name"] for c in cues if not sfx.known(c["name"])})
        check("sfx effects exist", not missing, ", ".join(missing))
        check("sfx cues mixed into final", (final / "sfx-cues.json").exists()
              and len(load_json(final / "sfx-cues.json", [])) == len(cues),
              "re-run assemble.py if cues changed after assembly")
        dense = sum(1 for a, b in zip(cues, cues[1:]) if b["t"] - a["t"] < 0.25)
        if dense:
            print(f"NOTE {dense} cue pairs closer than 0.25 s - check they are meant to overlap")
        print(f"NOTE {len(cues)} sound cues = {len(cues) / (total / 60):.1f} per minute; Claude cannot hear them - owner checks by ear")

    # video clip inserts (only when EP/clips.json exists)
    (final / "attribution.md").unlink(missing_ok=True)
    if (ep / "clips.json").exists():
        try:
            entries = clips.resolve(ep, script, timing)
        except (ValueError, KeyError) as e:
            entries = []
            check("clips.json resolves", False, str(e))
        sources = clips.load_sources(ep)
        if not sources:
            print("NOTE no work/clips/sources.json - licences not checked; attribution.md lists credits only")
        total = timing["total"]
        used = []
        for e in entries:
            ok_file = e["path"].exists()
            dur = None
            if ok_file:
                r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(e["path"]), "-map", "0:v:0", "-f", "null", "-"],
                                   capture_output=True, text=True)
                try:
                    dur = ffprobe_duration(e["path"]) if r.returncode == 0 and not r.stderr.strip() else None
                except Exception:
                    dur = None
            check(f"clip {e['id']}: file decodes", ok_file and dur is not None, e["file"])
            if dur is not None and e["trim_start"] + e["duration"] > dur + 0.1:
                print(f"NOTE clip {e['id']}: wants {e['trim_start'] + e['duration']:.1f}s but file is {dur:.1f}s - last frame is held")
            check(f"clip {e['id']}: inside the video", 0 <= e["t"] and e["end"] <= total + 0.05,
                  f"{e['t']:.1f}-{e['end']:.1f}s of {total:.1f}s")
            rec = clips.source_for(e, sources)
            if sources and rec is None:
                check(f"clip {e['id']}: listed in sources.json", False, e["file"])
            if clips.needs_attribution(rec):
                check(f"clip {e['id']}: credit text present", bool(e["credit"]),
                      f"licence {rec.get('licence') or rec.get('license')!r} needs attribution; set 'credit' in clips.json")
            used.append((e, rec))
        if entries:
            lines = ["# Video clip credits (paste into the video description)", ""]
            for e, rec in used:
                txt = (rec or {}).get("attribution_text") or e["credit"]
                if txt:
                    lines.append(f"- {txt}  ({fmt(e['t'])})")
            if len(lines) == 2:
                lines.append("- (all clips public domain / no attribution needed)")
            (final / "attribution.md").write_text("\n".join(lines) + "\n")
            print("attribution:", final / "attribution.md")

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
