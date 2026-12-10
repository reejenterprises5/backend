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
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

from common import episode_dir, fmt_ts, load_json, load_script, log_event, run, srt_ts, voice_path

SR = 48000


def read_pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16)


# Loudness targets (YouTube): -14 LUFS integrated, true peak <= -1.5 dBTP.
# The narration is aimed 0.5 dB under the true-peak target so the AAC encode
# (which can overshoot a little) still lands at or below -1.5 dBTP.
LOUD_I, LOUD_TP, LOUD_LRA = -14.0, -1.5, 11.0
NARR_TP = LOUD_TP - 0.5
I_WINDOW = (-15.0, -13.0)   # accepted integrated loudness of the result
TP_HARD = -1.0              # never deliver above this


def loudnorm_measure(path: Path, tp: float = NARR_TP) -> dict:
    """loudnorm pass 1: measure input_i / input_tp / input_lra / input_thresh / target_offset."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
                          f"loudnorm=I={LOUD_I}:TP={tp}:LRA={LOUD_LRA}:print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", err, re.S)
    if not m:
        raise RuntimeError("loudnorm measurement failed:\n" + err[-800:])
    return {k: float(v) for k, v in json.loads(m.group(0)).items() if k != "normalization_type"}


def ebur128(path: Path) -> tuple[float, float]:
    """(integrated LUFS, true peak dBTP) as measured by ffmpeg's ebur128 filter."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af",
                          "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    summary = err[err.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", summary).group(1))
    tp = float(re.search(r"True peak:\s+Peak:\s+(-?[\d.]+|-inf) dBFS", summary, re.S).group(1))
    return i, tp


def loudnorm_linear(src: Path, meas: dict, out: Path, tp: float = NARR_TP):
    """loudnorm pass 2 with the pass-1 numbers, linear=true (a pure gain change when possible)."""
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
         f"loudnorm=I={LOUD_I}:TP={tp}:LRA={LOUD_LRA}:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}"
         f":measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}"
         ":linear=true:print_format=summary", "-ar", SR, "-c:a", "pcm_s16le", out])


def normalize_loudness(src: Path, out: Path):
    """Two-pass loudnorm to -14 LUFS / -1.5 dBTP.

    Linear mode is a plain gain change, but loudnorm only stays linear if
    measured_TP + gain <= TP; otherwise it silently switches to dynamic mode and
    undershoots (Ep 5: -15.9 LUFS). In that case peaks are first tamed with a
    lookahead limiter (sample-peak limit placed so the needed gain leaves
    true-peak headroom), then the limited track is re-measured and normalised
    linearly. Because limiting also lowers loudness (so the needed gain grows),
    the ceiling is re-tightened from the re-measured numbers until linear mode fits.
    """
    meas = loudnorm_measure(src)
    gain = LOUD_I - meas["input_i"]
    print(f"[loudness] pass 1: I={meas['input_i']:.1f} LUFS TP={meas['input_tp']:.1f} dBTP "
          f"LRA={meas['input_lra']:.1f} -> gain {gain:+.1f} dB", flush=True)
    if meas["input_tp"] + gain <= NARR_TP:
        loudnorm_linear(src, meas, out)
        i, tp = ebur128(out)
        print(f"[loudness] linear: I={i:.1f} LUFS TP={tp:.1f} dBTP", flush=True)
        if I_WINDOW[0] <= i <= I_WINDOW[1] and tp <= NARR_TP + 0.2:
            return
    limited = out.with_name(out.stem + ".limited.wav")
    ceiling_db = NARR_TP - gain   # true-peak ceiling before the gain; tightened until linear fits
    over = 1.0
    try:
        for _ in range(12):
            ceiling_db = max(-24.0, min(0.0, ceiling_db))
            # limiter runs at 192 kHz so its sample-peak ceiling is effectively a true-peak ceiling;
            # fast attack/release (1/10 ms) only shaves transients (Ep 5 test: keeps ~0.5 dB more
            # loudness per dB of peak removed than the default 5/50 ms)
            run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af",
                 f"aresample=192000,alimiter=limit={10 ** (ceiling_db / 20):.5f}:attack=1:release=10"
                 f":level=0:latency=1,aresample={SR}", "-c:a", "pcm_s24le", limited])
            meas = loudnorm_measure(limited)
            g2 = LOUD_I - meas["input_i"]
            over = meas["input_tp"] + g2 - NARR_TP   # >0: linear loudnorm would fall back to dynamic
            print(f"[loudness] limiter {ceiling_db:.1f} dBTP: TP={meas['input_tp']:.1f} I={meas['input_i']:.1f} "
                  f"-> gain {g2:+.1f} dB, headroom {-over:+.1f} dB", flush=True)
            if over > 0:
                # limiting also lowers loudness (~0.5 dB per dB of ceiling), so step ~2x the shortfall
                ceiling_db -= max(0.25, 2 * over)
                continue
            loudnorm_linear(limited, meas, out)
            i, tp = ebur128(out)
            print(f"[loudness] limited + linear: I={i:.1f} LUFS TP={tp:.1f} dBTP", flush=True)
            if I_WINDOW[0] <= i <= I_WINDOW[1] and tp <= NARR_TP + 0.2:
                return
            ceiling_db -= 0.5
    finally:
        limited.unlink(missing_ok=True)
    if over > 0:  # never got linear headroom: last resort, loudnorm (dynamic) on the original
        loudnorm_linear(src, loudnorm_measure(src), out)
        i, tp = ebur128(out)
    if not (I_WINDOW[0] <= i <= I_WINDOW[1] and tp <= TP_HARD):
        sys.exit(f"loudness out of range after limiting: I={i:.1f} LUFS TP={tp:.1f} dBTP")
    print(f"WARN loudness I={i:.1f} LUFS TP={tp:.1f} dBTP: within hard limits but above the -1.5 dBTP aim")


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
    pre = out.with_name(out.stem + ".pre.wav")
    run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", SR, "-ac", 1, "-i", raw, pre])
    raw.unlink()
    try:
        normalize_loudness(pre, out)
    finally:
        pre.unlink(missing_ok=True)


def balanced_chunks(words, max_chars):
    """Split one sentence into the fewest roughly equal chunks of <= max_chars."""
    k = 1
    while True:
        target = len(" ".join(words)) / k
        chunks, cur = [], []
        for w in words:
            if cur and len(" ".join(cur + [w])) > target + 4 and len(chunks) < k - 1:
                chunks.append(cur); cur = []
            cur.append(w)
        chunks.append(cur)
        if all(len(" ".join(c)) <= max_chars for c in chunks) or k >= len(words):
            return chunks
        k += 1


def cues_for(text: str, start: float, dur: float, max_chars=84, line_chars=42, sentence_aligned=False):
    words = text.split()
    chunks, cur = [], []
    if sentence_aligned:  # vertical: cues follow sentences; long ones split evenly; short ones may join
        sentences, cur = [], []
        for w in words:
            cur.append(w)
            if re.search(r"[.?!]$", w):
                sentences.append(cur); cur = []
        if cur:
            sentences.append(cur)
        for sen in sentences:
            for piece in balanced_chunks(sen, max_chars):
                if chunks and len(" ".join(chunks[-1])) <= 30 and len(" ".join(chunks[-1] + piece)) <= max_chars:
                    chunks[-1] = chunks[-1] + piece
                else:
                    chunks.append(piece)
        cur = []
    else:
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
        if len(line) > line_chars:  # break into two balanced lines
            mid = len(line) // 2
            cut = min((i for i, ch in enumerate(line) if ch == " "), key=lambda i: abs(i - mid))
            line = line[:cut] + "\n" + line[cut + 1:]
        yield t, t + d, line
        t += d


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--skip-burn", action="store_true")
    ap.add_argument("--vertical", action="store_true", help="9:16 Short subtitle sizing (auto-detected from scene height > width)")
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

    vertical = a.vertical
    if not vertical:
        try:
            wh = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                 "-of", "csv=p=0", str(picture)], capture_output=True, text=True).stdout.strip().split(",")
            vertical = int(wh[1]) > int(wh[0])
        except Exception:
            vertical = False

    flag = load_json(ep / "state.json", {}).get("vertical")
    if flag is not None and bool(flag) != vertical:
        print(f"WARN state.json vertical={flag} but the scenes are {'9:16' if vertical else '16:9'}; "
              "subtitles follow the scenes", flush=True)

    # 3. captions (vertical: sentence-aligned cues, 2 lines of <= ~34 chars, so the widest line stays ~x 230-850 on a 1080 frame
    # and clears bottom-corner photo credits; Ep 5 p001 'Photo: NASA' at x ~888)
    max_chars, line_chars = (68, 34) if vertical else (84, 42)
    by_id = {p["id"]: p for p in script["paragraphs"]}
    n, lines = 1, []
    for seg in timing["segments"]:
        for s, e, txt in cues_for(by_id[seg["id"]]["text"], seg["speech_start"], seg["speech"], max_chars, line_chars,
                                  sentence_aligned=vertical):
            lines += [str(n), f"{srt_ts(s)} --> {srt_ts(e)}", txt, ""]
            n += 1
    srt = final / "captions.srt"
    srt.write_text("\n".join(lines))

    # 4. clean version
    clean = final / "episode-no-subs.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", narration, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", clean])
    i, tp = ebur128(clean)
    print(f"[loudness] delivered (AAC): I={i:.1f} LUFS TP={tp:.1f} dBTP", flush=True)
    if not (I_WINDOW[0] <= i <= I_WINDOW[1]) or tp > TP_HARD:
        sys.exit(f"delivered loudness out of range: I={i:.1f} LUFS TP={tp:.1f} dBTP (want -14, TP <= {TP_HARD})")

    # 5. burned-in subtitles
    if not a.skip_burn:
        # MarginV is in libass PlayResY=288 units (x6.67 on a 1920-high frame). Vertical: 60 -> text bottom
        # ~400 px above the frame bottom, clear of the Shorts title/channel/description overlay (Ep 8: MarginV 27
        # put the text 170-265 px up, under that overlay on phones). final_check fails subs in the bottom 350 px.
        # Vertical FontSize 7 (6 until 2026-12-10; Ep 9 QA: small on phones): text ~y 1422-1531, x ~210-870.
        # 16:9 unchanged.
        fsize, mv = (7, 60) if vertical else (13, 22)
        style = (f"FontName=Inter,FontSize={fsize},Bold=1,PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7,"
                 f"BorderStyle=1,Outline=2,Shadow=0,MarginV={mv},Alignment=2")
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
        if vertical or flag:  # Shorts have no chapter markers; the 10 s rule means nothing there (Ep 6/7)
            break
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
