#!/usr/bin/env python3
"""Step 6: put scenes + voice together and produce every deliverable.

Outputs in final/:
    episode.mp4           subtitles burned in (ready to post)
    episode-no-subs.mp4   same video without burned-in subtitles
    captions.srt          separate captions file for YouTube
    chapters.txt          chapter timestamps for the description
    script.md             the approved script (kept with the final version)

Vertical Shorts (episode format "short_vertical", 1080x1920): same outputs, but
captions are shorter (2 lines of <= ~30 chars, split at sentence ends and commas) and are burned in the Shorts style
(dark #222 bold text, off-white outline - matches the reference) centred at y ~1400-1540 instead of the bottom.

HEAVY JOB: run through pipeline/heavy.sh.
"""
import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from common import (episode_dir, episode_format, fmt_ts, frame_size, load_json, load_script, log_event, run,
                    srt_ts, voice_path)

SR = 48000


def read_pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16)


def build_narration(ep, timing, out: Path):
    total = int(round(timing["total"] * SR)) + SR
    track = np.zeros(total, dtype=np.int32)
    for seg in timing["segments"]:
        pcm = read_pcm(voice_path(ep, seg["id"])).astype(np.int32)
        s = int(round(seg["speech_start"] * SR))
        track[s:s + len(pcm)] += pcm[: max(0, total - s)]
    track = np.clip(track, -32768, 32767).astype(np.int16)[: int(round(timing["total"] * SR))]
    raw = out.with_suffix(".raw")
    raw.write_bytes(track.tobytes())
    run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", SR, "-ac", 1, "-i", raw,
         "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", SR, out])
    raw.unlink()


def cues_for(text: str, start: float, dur: float, max_chars=84, line_chars=42, comma_break=None, sentence_min=30):
    words = text.split()
    chunks, cur = [], []
    for w in words:
        if cur and (len(" ".join(cur + [w])) > max_chars or re.search(r"[.?!]$", cur[-1]) and len(" ".join(cur)) > sentence_min
                    or comma_break and cur[-1].endswith(",") and len(" ".join(cur)) >= comma_break):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    total = sum(len(c) for c in chunks) or 1
    t = start
    for c in chunks:
        d = dur * len(c) / total
        line = " ".join(c)
        if len(line) > line_chars:  # break into two balanced lines
            mid = len(line) // 2
            cut = min((i for i, ch in enumerate(line) if ch == " "), key=lambda i: abs(i - mid))
            line = line[:cut] + "\n" + line[cut + 1:]
        yield t, t + d, line
        t += d


# Shorts subtitle style (owner reference 2026-12-18): dark #222 bold text, off-white #F7F4EC outline,
# bottom of the text block at y = 1920 - V_SUB_MARGIN_V (~1540), so 2 lines fill ~1400-1540.
V_SUB = {"font": "Inter", "size": 58, "outline": 5, "shadow": 2, "margin_v": 380, "margin_lr": 90,
         "primary": "&H00222222", "outline_colour": "&H00ECF4F7", "back": "&H78000000"}
V_CUE_CHARS, V_LINE_CHARS = 56, 30   # ~22 px/char at size 58 -> a 30-char line is ~670 px wide


def ass_ts(sec: float) -> str:
    cs = int(round(sec * 100))
    h, cs = divmod(cs, 360000)
    m, cs = divmod(cs, 6000)
    s, cs = divmod(cs, 100)
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def write_ass(cues, path: Path, w: int, h: int):
    v = V_SUB
    head = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {w}", f"PlayResY: {h}", "WrapStyle: 2",
            "ScaledBorderAndShadow: yes", "", "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, "
            "Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, "
            "MarginL, MarginR, MarginV, Encoding",
            f"Style: Short,{v['font']},{v['size']},{v['primary']},{v['primary']},{v['outline_colour']},{v['back']},"
            f"-1,0,0,0,100,100,0,0,1,{v['outline']},{v['shadow']},2,{v['margin_lr']},{v['margin_lr']},"
            f"{v['margin_v']},1", "", "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    body = [f"Dialogue: 0,{ass_ts(s)},{ass_ts(e)},Short,,0,0,0,,{txt.replace(chr(10), chr(92) + 'N')}"
            for s, e, txt in cues]
    path.write_text("\n".join(head + body) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--skip-burn", action="store_true")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    vertical = episode_format(ep) == "short_vertical"
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    renders, final = ep / "work" / "renders", ep / "final"
    final.mkdir(exist_ok=True)

    scene_files = [renders / "scenes" / f"{s['id']}.mp4" for s in timing["segments"]]
    missing = [f.name for f in scene_files if not f.exists()]
    if missing:
        sys.exit(f"missing scene renders: {missing[:10]}")

    # 1. narration with the pauses baked in
    narration = renders / "narration.wav"
    build_narration(ep, timing, narration)

    # 2. picture: concat scenes (all same codec/size/fps -> stream copy)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in scene_files:
            lst.write(f"file '{f}'\n")
    picture = renders / "picture.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", picture])
    Path(lst.name).unlink()

    # 3. captions
    by_id = {p["id"]: p for p in script["paragraphs"]}
    n, lines, cues = 1, [], []
    lim = dict(max_chars=V_CUE_CHARS, line_chars=V_LINE_CHARS, comma_break=20, sentence_min=10) if vertical else {}
    for seg in timing["segments"]:
        for s, e, txt in cues_for(by_id[seg["id"]]["text"], seg["speech_start"], seg["speech"], **lim):
            lines += [str(n), f"{srt_ts(s)} --> {srt_ts(e)}", txt, ""]
            cues.append((s, e, txt))
            n += 1
    srt = final / "captions.srt"
    srt.write_text("\n".join(lines))

    # 4. clean version
    clean = final / "episode-no-subs.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", narration, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", clean])

    # 5. burned-in subtitles
    if not a.skip_burn:
        style = ("FontName=Inter,FontSize=13,Bold=1,PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7,"
                 "BorderStyle=1,Outline=2,Shadow=0,MarginV=22,Alignment=2")
        srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        vf = f"subtitles='{srt_esc}':force_style='{style}'"
        if vertical:  # ASS with the real frame size as PlayRes -> exact pixel position/size, no squashing
            ass = renders / "subs-vertical.ass"
            write_ass(cues, ass, *frame_size(ep))
            ass_esc = str(ass).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
            vf = f"ass='{ass_esc}'"
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-vf", vf,
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "4", "-c:a", "copy",
             "-movflags", "+faststart", final / "episode.mp4"])

    # 6. chapters
    ch = timing["chapters"]
    warn = []
    if vertical:
        pass  # Shorts have no chapter markers; chapters.txt is still written for the record
    elif len(ch) < 3:
        warn.append("YouTube needs at least 3 chapters for chapter markers")
    for c1, c2 in ([] if vertical else zip(ch, ch[1:])):
        if c2["start"] - c1["start"] < 10:
            warn.append(f"chapter '{c1['title']}' is shorter than 10 s (YouTube minimum)")
    (final / "chapters.txt").write_text("\n".join(f"{fmt_ts(0 if i == 0 else c['start'])} {c['title']}"
                                                  for i, c in enumerate(ch)) + "\n")
    shutil.copy(ep / "02-script.md", final / "script.md")
    for w in warn:
        print("WARN", w)
    log_event(ep, "assembled final deliverables")
    print("done:", *sorted(p.name for p in final.iterdir()))


if __name__ == "__main__":
    main()
