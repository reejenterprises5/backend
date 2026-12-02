#!/usr/bin/env python3
"""Step 6: put scenes + voice together and produce every deliverable.

Outputs in final/:
    episode.mp4           subtitles burned in (ready to post)
    episode-no-subs.mp4   same video without burned-in subtitles
    captions.srt          separate captions file for YouTube
    chapters.txt          chapter timestamps for the description
    script.md             the approved script (kept with the final version)

Sound effects and drawn clips (optional, auto-detected, fully backwards compatible):
    final/sfx-cues.json   (pipeline/sfx.py EP resolve; re-resolved here if stale or if the script has Sound lines)
                          -> mixed UNDER the narration (ducked while the voice speaks, about -14..-20 dB relative),
                             then the whole mix is loudness-normalised to -14 LUFS (two-pass, true peak -1.5 dB)
    final/clips.json      (pipeline/clips.py EP plan) -> the silent viewfinder clips are overlaid on the picture
    final/sfx-mix-report.json  levels measured on the mix (sfx vs voice, peaks, LUFS)
    --no-sfx / --no-clips skip them; --sfx-db N shifts every sound effect by N dB.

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

from common import episode_dir, fmt_ts, load_json, load_script, log_event, run, save_json, srt_ts, voice_path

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


def loudnorm_two_pass(src: Path, out: Path, I=-14.0, TP=-1.5, LRA=11.0) -> dict:
    """Measured (two-pass, linear) loudness normalisation to `out` (16-bit WAV, 48 kHz). Returns the first-pass measurement."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(src), "-af",
                          f"loudnorm=I={I}:TP={TP}:LRA={LRA}:print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = json.loads(err[err.rindex("{"):err.rindex("}") + 1])
    af = (f"loudnorm=I={I}:TP={TP}:LRA={LRA}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", af + ",alimiter=limit=0.84:level=false", "-ar", SR,
         "-ac", 1, "-c:a", "pcm_s16le", out])
    return m


def measure(path: Path) -> dict:
    """Integrated loudness (LUFS) + sample peak (dBFS) of an audio file."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    pcm = read_pcm(path).astype(np.float64) / 32768
    return {"lufs": float(lufs[-1]) if lufs else None,
            "peak_dbfs": round(float(20 * np.log10(np.abs(pcm).max() + 1e-12)), 2),
            "clipped_samples": int((np.abs(pcm) >= 0.9999).sum())}


def wants_sfx(ep: Path, script: dict) -> bool:
    return (ep / "final" / "sfx-cues.json").exists() or any(p.get("sound") for p in script["paragraphs"])


def build_mix(ep: Path, script: dict, timing: dict, narration: Path, out: Path, master_db: float | None = None):
    """Narration + synthesized sound effects (sfx.py), ducked under the voice, normalised to -14 LUFS."""
    import sfx
    final = ep / "final"
    cues_path = final / "sfx-cues.json"
    doc = load_json(cues_path)
    if not doc or abs(doc.get("total", -1) - timing["total"]) > 0.01 or doc.get("episode") != ep.name:
        print("sfx-cues.json missing or stale for this timing: re-resolving")
        doc = sfx.resolve_cues(ep, timing, "timing.json (assemble)")
        final.mkdir(exist_ok=True)
        save_json(cues_path, doc)
    for w in doc.get("warnings", []):
        print("WARN sfx:", w)
    sfx.build_library(ep, sorted({c["effect"] for c in doc["cues"]}), quiet=True)       # cached; builds only what is missing
    voice = read_pcm(narration).astype(np.float32) / 32768
    mixed, stats = sfx.mix_with_sfx(voice, doc["cues"], ep, **({"master_db": master_db} if master_db is not None else {}))
    raw = out.with_suffix(".premix.wav")
    sfx.write_wav(raw, np.clip(mixed * 0.5, -1, 1))          # -6 dB headroom for the pre-normalisation file; loudnorm restores it
    m = loudnorm_two_pass(raw, out)
    raw.unlink()
    res = measure(out)
    report = {"cues": len(doc["cues"]), "sfx_stats_db": stats, "narration": measure(narration),
              "final_mix": res, "loudnorm_first_pass": m, "master_db": master_db if master_db is not None else sfx.MASTER_DB}
    save_json(final / "sfx-mix-report.json", report)
    print(f"sfx mix: {len(doc['cues'])} cues; one-shots {stats['oneshot_below_voice_db']} dB / beds {stats['bed_below_voice_db']} dB below the voice (RMS); "
          f"mix {res['lufs']} LUFS, peak {res['peak_dbfs']} dBFS, clipped samples {res['clipped_samples']}")
    if res["clipped_samples"] or res["peak_dbfs"] > -0.5:
        print("WARN sfx mix: peaks too hot")
    return report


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
    ap.add_argument("--no-sfx", action="store_true", help="narration only (ignore Sound cues)")
    ap.add_argument("--no-clips", action="store_true", help="do not overlay final/clips.json")
    ap.add_argument("--sfx-db", type=float, default=None, help="shift all sound effects by this many dB")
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
    audio = narration
    if not a.no_sfx and wants_sfx(ep, script):
        audio = renders / "mix.wav"
        build_mix(ep, script, timing, narration, audio, a.sfx_db)

    # 2. picture: concat scenes (all same codec/size/fps -> stream copy)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in scene_files:
            lst.write(f"file '{f}'\n")
    picture = renders / "picture.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", picture])
    Path(lst.name).unlink()
    clips_doc = load_json(final / "clips.json") if not a.no_clips else None
    if clips_doc and clips_doc.get("clips"):
        import clips as clips_mod
        clips_mod.ensure_clips_rendered(ep, clips_doc["clips"])
        with_clips = renders / "picture-clips.mp4"
        clips_mod.overlay_clips(ep, picture, clips_doc["clips"], with_clips)
        picture = with_clips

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
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", audio, "-map", "0:v", "-map", "1:a",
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
