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

import clips
import sfx
from common import episode_dir, ffprobe_duration, fmt_ts, load_json, load_script, log_event, run, save_json, srt_ts, voice_path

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


def mix_sfx(narration: Path, cues, total: float, out: Path, track_out: Path):
    voice = read_pcm(narration).astype(np.float64) / 32768
    track = sfx.render_track(cues, total)
    n = len(voice)
    track = np.pad(track, (0, max(0, n - len(track))))[:n]
    sfx.write_wav(track_out, np.clip(track, -1, 1))
    mix = voice + track
    over = int(np.sum(np.abs(mix) > 1.0))
    if over:
        print(f"WARN sfx: {over} samples clipped - lower gain_db on loud cues")
    sfx.write_wav(out, np.clip(mix, -1, 1), SR)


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
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    renders, final = ep / "work" / "renders", ep / "final"
    final.mkdir(exist_ok=True)

    cues = sfx.resolve(ep, script, timing)  # [] when the episode has no Sound lines / sfx.json
    scene_files = [renders / "scenes" / f"{s['id']}.mp4" for s in timing["segments"]]
    missing = [f.name for f in scene_files if not f.exists()]
    if missing:
        sys.exit(f"missing scene renders: {missing[:10]}")

    # 1. narration with the pauses baked in
    narration = renders / "narration.wav"
    build_narration(ep, timing, narration)

    # 1b. sound effects mixed UNDER the finished (already normalised) voice track: the voice is untouched,
    # length and timing stay identical, so captions/chapters are unaffected. No cues -> narration used as is.
    mixed = narration
    if cues:
        mixed = renders / "narration-sfx.wav"
        mix_sfx(narration, cues, timing["total"], mixed, renders / "sfx-track.wav")
        save_json(final / "sfx-cues.json", cues)
        print(f"sfx: {len(cues)} cues mixed")
    else:
        (final / "sfx-cues.json").unlink(missing_ok=True)

    # 2. picture: concat scenes (all same codec/size/fps -> stream copy)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in scene_files:
            lst.write(f"file '{f}'\n")
    picture = renders / "picture.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", picture])
    Path(lst.name).unlink()

    # 2b. video clip inserts (EP/clips.json): overlaid on the picture BEFORE subtitles, clip audio dropped,
    # length unchanged. Only the picture is re-encoded (scenes are not re-rendered). No clips.json -> skipped.
    entries = clips.resolve(ep, script, timing)
    if entries:
        bad = [e["src"] for e in entries if not e["path"].exists()]
        if bad:
            sys.exit(f"missing clip files: {bad}")
        with tempfile.TemporaryDirectory() as td:
            extra, fc, label = clips.build_filter(entries, Path(td))
            with_clips = renders / "picture-clips.mp4"
            run(["ffmpeg", "-y", "-v", "error", "-i", picture, *extra, "-filter_complex", fc, "-map", f"[{label}]",
                 "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p",
                 "-t", f"{ffprobe_duration(picture):.3f}", with_clips])
        picture = with_clips
        print(f"clips: {len(entries)} inserts overlaid")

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
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", mixed, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", clean])

    # 5. burned-in subtitles
    if not a.skip_burn:
        style = ("FontName=Inter,FontSize=13,Bold=1,PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7,"
                 "BorderStyle=1,Outline=2,Shadow=0,MarginV=22,Alignment=2")
        srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-vf", f"subtitles='{srt_esc}':force_style='{style}'",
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
