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
import textwrap

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from common import episode_dir, is_vertical, load_json, load_script, now, run, save_json, stream_duration, video_size
from stickman import font

SUB_CLEAR_PX = 350  # Shorts UI (title, channel, description) covers about the bottom 350 px on phones


def loudness(path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


def portrait_sheet(ep, final, segs, picks, by_id, out):
    """9:16 contact sheet: full uncropped frames (405x720 tiles, 4 per row) with wrapped VISUAL/SAYS text.
    Full-size PNGs of every sampled frame stay in work/frames/final-check/ for a closer look."""
    tw, th, txt_h, cols = 405, 720, 230, 4
    f = font(17)
    tiles = []
    for i in picks:
        seg = segs[i]
        t = seg["speech_start"] + seg["speech"] * 0.6
        png = out / f"{seg['id']}.png"
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", final / "episode.mp4", "-frames:v", "1", png])
        im = Image.open(png).convert("RGB")
        im.thumbnail((tw, th))
        tile = Image.new("RGB", (tw, th + txt_h), "white")
        tile.paste(im, ((tw - im.width) // 2, 0))
        d = ImageDraw.Draw(tile)
        y = th + 6
        d.text((8, y), f"{seg['id']} @ {t:.1f}s", fill="black", font=font(19)); y += 26
        for label, body, col, n in (("VISUAL: ", by_id[seg["id"]]["visual"], "black", 3),
                                    ("SAYS: ", by_id[seg["id"]]["text"], "#444", 4)):
            lines = textwrap.wrap(label + body, 42)
            if len(lines) > n:
                lines = lines[:n]; lines[-1] = lines[-1][:39] + "..."
            for ln in lines:
                d.text((8, y), ln, fill=col, font=f); y += 21
            y += 4
        tiles.append(tile)
    rows = max(1, (len(tiles) + cols - 1) // cols)
    sheet = Image.new("RGB", (cols * tw + (cols - 1) * 8, rows * (th + txt_h) + (rows - 1) * 8), "#bbbbbb")
    for i, tl in enumerate(tiles):
        sheet.paste(tl, ((i % cols) * (tw + 8), (i // cols) * (th + txt_h + 8)))
    sheet.save(out / "final-contact-sheet.png")
    print("sample frames (portrait):", out / "final-contact-sheet.png")


def sub_rows(ep_mp4, clean_mp4, t, out):
    """Rows (top, bottom) of burned-subtitle pixels at time t: episode.mp4 minus episode-no-subs.mp4,
    thresholded and eroded so encoder noise drops out. None if no subtitle is visible."""
    ims = []
    for src, tag in ((ep_mp4, "subs"), (clean_mp4, "clean")):
        png = out / f"subpos-{tag}.png"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.2f}", "-i", str(src), "-frames:v", "1", str(png)],
                       check=True)
        ims.append(Image.open(png).convert("RGB"))
    diff = ImageChops.difference(*ims).convert("L").point(lambda v: 255 if v > 60 else 0).filter(ImageFilter.MinFilter(3))
    box = diff.getbbox()
    return (box[1], box[3]) if box else None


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
        sv, sa = (f"{x:.2f}" if x else "?" for x in (v, au))  # "?" = no stream (e.g. an un-pulled Git LFS pointer)
        check(f"{f}: video/audio length match", v and au and abs(v - au) < 0.15, f"video {sv}s audio {sa}s")
        check(f"{f}: length matches plan", v and abs(v - timing["total"]) < 0.5, f"{sv}s vs plan {timing['total']:.2f}s")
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

    # vertical Shorts: burned subtitles must stay out of the bottom 350 px (Shorts title/channel overlay; Ep 8)
    size = video_size(final / "episode.mp4") if (final / "episode.mp4").exists() else None
    if size and size[1] > size[0] and (final / "episode-no-subs.mp4").exists() and srt:
        tmp = ep / "work" / "frames" / "final-check"
        tmp.mkdir(parents=True, exist_ok=True)
        cues = re.findall(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)", srt)
        tops, bottoms = [], []
        for c in cues:
            n = list(map(int, c))
            t0 = n[0] * 3600 + n[1] * 60 + n[2] + n[3] / 1000
            t1 = n[4] * 3600 + n[5] * 60 + n[6] + n[7] / 1000
            r = sub_rows(final / "episode.mp4", final / "episode-no-subs.mp4", (t0 + t1) / 2, tmp)
            if r:
                tops.append(r[0]); bottoms.append(r[1])
        for f in tmp.glob("subpos-*.png"):
            f.unlink()
        if bottoms:
            gap = size[1] - max(bottoms)
            check("vertical: subtitles clear of the bottom 350 px", gap >= SUB_CLEAR_PX,
                  f"{len(bottoms)}/{len(cues)} cues measured; text y {min(tops)}-{max(bottoms)}, lowest pixel {gap} px "
                  f"above the bottom edge (need >= {SUB_CLEAR_PX})")
        else:
            check("vertical: subtitles clear of the bottom 350 px", False, f"no burned subtitles found in {len(cues)} cues")

    # sample frames for Claude to look at: does the picture match the words?
    by_id = {p["id"]: p for p in script["paragraphs"]}
    segs = timing["segments"]
    random.seed(0)
    picks = sorted(random.sample(range(len(segs)), min(a.samples, len(segs))))
    out = ep / "work" / "frames" / "final-check"
    out.mkdir(parents=True, exist_ok=True)
    # vertical Shorts get a portrait sheet (state.json "vertical", else the video's own resolution)
    flag = is_vertical(ep)
    portrait = (size[1] > size[0]) if size else bool(flag)
    if flag is not None and size and flag != portrait:
        print(f"WARN state.json vertical={flag} but the video is {size[0]}x{size[1]}; sheet follows the video")
    if portrait:
        portrait_sheet(ep, final, segs, picks, by_id, out)
        save_json(final / "qa-report.json", {"checked": now(), "pass": ok, "checks": checks,
                                             "frames_reviewed_by_claude": False, "owner_watched": False})
        sys.exit(0 if ok else 1)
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
