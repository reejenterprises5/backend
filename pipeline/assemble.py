#!/usr/bin/env python3
"""Step 6: put scenes + voice together and produce every deliverable.

Outputs in final/:
    episode.mp4           subtitles burned in (ready to post)
    episode-no-subs.mp4   same video without burned-in subtitles
    captions.srt          separate captions file for YouTube
    chapters.txt          chapter timestamps for the description
    script.md             the approved script (kept with the final version)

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
# Burned subtitles. Pick one per episode in EP/episode.json: {"subtitles": "light"}
_SUB = "FontName=Inter,FontSize=13,Bold=1,{},BorderStyle=1,Outline=2,Shadow=0,MarginV=22,Alignment=2"
SUBTITLES = {
    "dark": _SUB.format("PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7"),   # default: off-white scenes
    "light": _SUB.format("PrimaryColour=&H00E0EAED,OutlineColour=&H000F0603"),  # #EDEAE0 for dark scenes
}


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


MAX_LINE = 42   # characters per subtitle line, two lines per cue
MIN_CUE = 24    # shorter cues flash by; only used when the whole paragraph is that short


def two_lines(text: str):
    """Text as one line, or two balanced lines of at most MAX_LINE. None if it cannot fit."""
    if len(text) <= MAX_LINE:
        return text
    cuts = [i for i, ch in enumerate(text) if ch == " " and i <= MAX_LINE and len(text) - i - 1 <= MAX_LINE]
    if not cuts:
        return None
    cut = min(cuts, key=lambda i: abs(i - len(text) // 2))
    return text[:cut] + "\n" + text[cut + 1:]


def split_cues(words):
    """Best split of a paragraph into cues: fits two lines, no tiny leftovers, breaks at punctuation."""
    n = len(words)
    best = [(0.0, 0)] + [(float("inf"), 0)] * n
    for end in range(1, n + 1):
        for start in range(end - 1, -1, -1):
            text = " ".join(words[start:end])
            if len(text) > 2 * MAX_LINE + 1:
                break
            if two_lines(text) is None and end - start > 1:
                continue
            cost = best[start][0] + ((len(text) - 60) / 10) ** 2
            if len(text) < MIN_CUE:
                cost += 200
            if not re.search(r"[.?!][\"')]*$", words[end - 1]):
                cost += 6 if re.search(r"[,;:][\"')]*$", words[end - 1]) else 25
            if cost < best[end][0]:
                best[end] = (cost, start)
    chunks, end = [], n
    while end:
        start = best[end][1]
        chunks.insert(0, words[start:end])
        end = start
    return chunks


def cues_for(text: str, start: float, dur: float):
    chunks = split_cues(text.split())
    total = sum(len(" ".join(c)) for c in chunks) or 1
    t = start
    for c in chunks:
        line = " ".join(c)
        d = dur * len(line) / total
        yield t, t + d, two_lines(line) or line
        t += d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--skip-burn", action="store_true")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    renders, final = ep / "work" / "renders", ep / "final"
    final.mkdir(exist_ok=True)

    subtitles = load_json(ep / "episode.json", {}).get("subtitles", "dark")
    if subtitles not in SUBTITLES:
        sys.exit(f"episode.json: subtitles must be one of {', '.join(SUBTITLES)}, not {subtitles!r}")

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
        srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-vf", f"subtitles='{srt_esc}':force_style='{SUBTITLES[subtitles]}'",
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
