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

from common import episode_dir, fmt_ts, load_json, load_script, log_event, run, srt_ts, voice_path, word_clock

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


def _split(ws, max_chars):
    """Split a too-long sentence near its middle, at a comma if possible, never leaving a tiny tail."""
    text = " ".join(ws)
    if len(text) <= max_chars or len(ws) < 6:
        return [ws]
    best = None
    for i in range(3, len(ws) - 2):
        cost = abs(len(" ".join(ws[:i])) - len(text) / 2) / len(text)
        if ws[i - 1][-1] in ",;:":
            cost -= .35
        elif ws[i].lower() in ("and", "but", "or", "that", "which", "while", "who", "because", "with", "by", "in", "to"):
            cost -= .1
        if ws[i - 1].lower() in ("a", "an", "the", "if", "and", "but", "or", "that", "of", "to", "in", "by", "with", "his", "their", "was", "were", "is"):
            cost += .3          # do not leave a small word hanging at the end of a line
        if best is None or cost < best[0]:
            best = (cost, i)
    return _split(ws[:best[1]], max_chars) + _split(ws[best[1]:], max_chars)


def voice_pauses(path, floor=.012, shortest=.12):
    """[(start, end)] of the quiet gaps inside one voice line, in seconds."""
    pcm = read_pcm(path).astype(np.float32) / 32768
    hop = SR // 100
    rms = np.sqrt((pcm[: len(pcm) // hop * hop].reshape(-1, hop) ** 2).mean(1))
    res, a = [], None
    for i, quiet in enumerate(np.append(rms < floor, False)):
        if quiet and a is None:
            a = i
        elif not quiet and a is not None:
            if a > 0 and i < len(rms) and (i - a) / 100 >= shortest:
                res.append((a / 100, i / 100))
            a = None
    return res


def cues_for(text, start, dur, pauses=(), max_chars=84):
    """One subtitle per sentence (long ones split), changing in the narrator's own pauses."""
    words, clock = text.split(), word_clock(text)
    sents, cur = [], []
    for w in words:
        cur.append(w)
        if re.search(r'[.?!]["\u201d]?$', w):
            sents.append(cur); cur = []
    if cur:
        sents.append(cur)
    # a very short sentence shares the screen with its neighbour instead of flashing by
    joined = []
    for s in sents:
        if joined and min(len(" ".join(s)), len(" ".join(joined[-1]))) < 22 and len(" ".join(joined[-1] + s)) <= max_chars:
            joined[-1] = joined[-1] + s
        else:
            joined.append(s)
    chunks = [c for s in joined for c in _split(s, max_chars)]
    edges, k, last = [0.0], 0, 0.0
    for c in chunks[:-1]:
        k += len(c)
        t = clock[k] * dur
        full = c[-1][-1] in '.?!"\u201d'
        near = [(abs(b - t) - (.5 * (b - a) if full else 0), b - .05) for a, b in pauses if abs(b - t) < (.9 if full else .45) and b - .05 > last + .5]
        if near:
            t = min(near)[1]
        edges.append(t); last = t
    edges.append(dur)
    for c, a, b in zip(chunks, edges, edges[1:]):
        line = " ".join(c)
        if len(line) > 42:  # break into two balanced lines
            mid = len(line) // 2
            cut = min((i for i, ch in enumerate(line) if ch == " "), key=lambda i: abs(i - mid))
            line = line[:cut] + "\n" + line[cut + 1:]
        yield start + a, start + b, line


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
        for s, e, txt in cues_for(by_id[seg["id"]]["text"], seg["speech_start"], seg["speech"],
                                  voice_pauses(voice_path(ep, seg["id"]))):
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
        style = ("FontName=Inter,FontSize=13,Bold=1,PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7,"
                 "BorderStyle=1,Outline=2,Shadow=0,MarginV=22,Alignment=2")
        srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-vf", f"subtitles='{srt_esc}':force_style='{style}'",
             "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-threads", "4", "-c:a", "copy",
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
