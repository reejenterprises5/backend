#!/usr/bin/env python3
"""Step 6: put scenes + voice together and produce every deliverable.

Outputs in final/:
    episode.mp4           subtitles burned in (ready to post)
    episode-no-subs.mp4   same video without burned-in subtitles
    captions.srt          separate captions file for YouTube
    chapters.txt          chapter timestamps for the description
    script.md             the approved script (kept with the final version)

Subtitle look (--subtitle-style): "stickman" (default for episodes/) or
"fault-line" (darker documentary style). "auto" (the default) picks
"fault-line" when the episode's state.json has "channel": "fault-line".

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

from common import episode_dir, fmt_ts, load_json, load_script, log_event, run, srt_ts, voice_path

SR = 48000

# libass force_style strings (sizes are in the 384x288 SRT script space: x3.75 at 1080p).
SUBTITLE_STYLES = {
    # stickman channel: dark text with an off-white outline
    "stickman": ("FontName=Inter,FontSize=13,Bold=1,PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7,"
                 "BorderStyle=1,Outline=2,Shadow=0,MarginV=22,Alignment=2"),
    # Fault Line documentary: off-white #EDEAE4 Inter Medium on ONE ~65% black box per cue, inside the
    # bottom 140 px band. BorderStyle=4 (libass >= 0.17) = single box in BackColour (BorderStyle=3 draws a
    # box per line and the overlap shows as a darker stripe); outline is fully transparent.
    "fault-line": ("FontName=Inter Medium,FontSize=12,Bold=0,PrimaryColour=&H00E4EAED,OutlineColour=&HFF000000,"
                   "BackColour=&H59000000,BorderStyle=4,Outline=2,Shadow=0,MarginV=10,Alignment=2"),
}


def subtitle_style(ep: Path, choice: str = "auto") -> str:
    """Resolve 'auto' from state.json's "channel" (only fault-line differs from the default)."""
    if choice == "auto":
        channel = (load_json(ep / "state.json", {}) or {}).get("channel")
        choice = "fault-line" if channel == "fault-line" else "stickman"
    return choice


def subtitles_filter(srt: Path, style_name: str) -> str:
    srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
    return f"subtitles='{srt_esc}':force_style='{SUBTITLE_STYLES[style_name]}'"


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


def cues_for(text: str, start: float, dur: float, max_chars=84):
    words = text.split()
    chunks, cur = [], []
    for w in words:
        if cur and (len(" ".join(cur + [w])) > max_chars or re.search(r"[.?!]$", cur[-1]) and len(" ".join(cur)) > 30):
            chunks.append(cur); cur = []
        cur.append(w)
    if cur:
        chunks.append(cur)
    total = sum(len(c) for c in chunks) or 1
    t = start
    for c in chunks:
        d = dur * len(c) / total
        line = " ".join(c)
        if len(line) > 42:  # break into two balanced lines
            mid = len(line) // 2
            cut = min((i for i, ch in enumerate(line) if ch == " "), key=lambda i: abs(i - mid))
            line = line[:cut] + "\n" + line[cut + 1:]
        yield t, t + d, line
        t += d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--skip-burn", action="store_true")
    ap.add_argument("--subtitle-style", choices=["auto", *SUBTITLE_STYLES], default="auto",
                    help="burned-in subtitle look; auto = fault-line if state.json channel is fault-line, else stickman")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    sub_style = subtitle_style(ep, a.subtitle_style)
    print("subtitle style:", sub_style)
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
    n, lines = 1, []
    for seg in timing["segments"]:
        for s, e, txt in cues_for(by_id[seg["id"]]["text"], seg["speech_start"], seg["speech"]):
            lines += [str(n), f"{srt_ts(s)} --> {srt_ts(e)}", txt, ""]
            n += 1
    srt = final / "captions.srt"
    srt.write_text("\n".join(lines))

    # 4. clean version
    clean = final / "episode-no-subs.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", narration, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", clean])

    # 5. burned-in subtitles
    if not a.skip_burn:
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-vf", subtitles_filter(srt, sub_style),
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "4", "-c:a", "copy",
             "-movflags", "+faststart", final / "episode.mp4"])

    # 6. chapters
    ch = timing["chapters"]
    warn = []
    if len(ch) < 3:
        warn.append("YouTube needs at least 3 chapters for chapter markers")
    for c1, c2 in zip(ch, ch[1:]):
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
