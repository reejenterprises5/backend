#!/usr/bin/env python3
"""Step 6: put scenes + voice together and produce every deliverable.

Outputs in final/:
    episode.mp4           subtitles burned in (ready to post)
    episode-no-subs.mp4   same video without burned-in subtitles
    captions.srt          separate captions file for YouTube
    chapters.txt          chapter timestamps for the description
    script.md             the approved script (kept with the final version)

Optional (all off unless asked for / present):
    --intro [PATH]   prepend an intro clip (default channel/intro.mp4, <= 6 s)
    --outro [PATH]   append an outro clip (default channel/outro.mp4, <= 15 s)
    --no-sfx         ignore the "sfx" cues in scenes.json (see channel/sfx/README.md)
Captions and chapters are shifted by the intro length; the no-subs file has the same intro/outro.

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

from common import (CHANNEL, VIDEO, episode_dir, fmt_ts, load_json, load_script, log_event, run, save_json, srt_ts,
                    stream_duration, true_peak_db, voice_path)
from render_scenes import resolve_time

SR = 48000
SFX_DIR = CHANNEL / "sfx"
SFX_LEVEL_DB = -9.0    # SFX loudness (RMS) relative to the voice's speaking level
DUCK_DEPTH = 0.5       # while the voice speaks, SFX are turned down by this fraction (0.5 = -6 dB)
MAX_INTRO, MAX_OUTRO = 6.0, 15.0


def read_pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.int16)


def write_wav(path: Path, pcm: np.ndarray):
    import wave
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.astype(np.int16).tobytes())


SFX_PER_MIN_WARN = 3.0   # Ep8: about 40 cues in 9.6 min (4/min) were trimmed to 20 (2/min) by hand: too busy
SFX_PER_MIN_TARGET = 2.0


def sfx_density(n_cues: int, narration_seconds: float) -> tuple[float, str | None]:
    """(cues per minute, warning above SFX_PER_MIN_WARN)."""
    per_min = n_cues / (narration_seconds / 60) if narration_seconds > 0 else 0.0
    if per_min > SFX_PER_MIN_WARN:
        return per_min, (f"{n_cues} sound effects = {per_min:.1f} per minute (above {SFX_PER_MIN_WARN:g}/min is too busy; "
                         f"aim at about {SFX_PER_MIN_TARGET:g}/min): trim cues in scenes.json")
    return per_min, None


def collect_sfx(ep, script, timing, scenes):
    """Resolve scenes.json "sfx" cues to (absolute seconds, file, gain_db, duck). Missing files are skipped."""
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}
    cues, skipped = [], []
    for seg in timing["segments"]:
        for c in (scenes.get(seg["id"]) or {}).get("sfx", []):
            c = {"cue": c} if isinstance(c, str) else dict(c)
            name = c.get("cue") or c.get("name") or ""
            f = SFX_DIR / (name if name.endswith(".wav") else f"{name}.wav")
            try:
                t = seg["start"] + resolve_time(c.get("at"), seg, words[seg["id"]])
            except (ValueError, TypeError):
                skipped.append(f"{seg['id']}: bad time {c.get('at')!r} for {name!r}")
                continue
            if not name or not f.exists():
                skipped.append(f"{seg['id']}: unknown sound {name!r} (not in {SFX_DIR})")
            elif t >= timing["total"]:
                skipped.append(f"{seg['id']}: {name!r} at {t:.1f}s is after the end")
            else:
                cues.append((t, f, float(c.get("gain", 0)), bool(c.get("duck", True))))
    return cues, skipped


def mix_sfx(voice: np.ndarray, cues) -> np.ndarray:
    """Add SFX under the voice: level set relative to the speech, turned down while the voice speaks."""
    v = voice.astype(np.float64) / 32768
    win = int(0.02 * SR)
    env = np.sqrt(np.convolve(v ** 2, np.ones(win) / win, "same"))
    ref = np.percentile(env, 90)
    active = env > 0.15 * ref if ref > 0 else np.zeros(len(v), bool)
    v_rms = float(np.sqrt(np.mean(v[active] ** 2))) if active.any() else 0.1
    v_peak = float(np.percentile(np.abs(v), 99.9)) or 0.3
    k = int(0.25 * SR)  # duck: ~0.25 s smoothing so the effects fade under the voice instead of chopping
    duck = 1 - DUCK_DEPTH * np.clip(np.convolve(active.astype(float), np.hanning(k) / np.hanning(k).sum(), "same"), 0, 1)
    wet, dry = np.zeros(len(v)), np.zeros(len(v))
    for t, f, gain, do_duck in cues:
        x = read_pcm(f).astype(np.float64) / 32768
        loud = np.abs(x) > 0.1 * np.abs(x).max()
        rms = float(np.sqrt(np.mean(x[loud] ** 2))) or 1.0
        scale = v_rms * 10 ** ((SFX_LEVEL_DB + gain) / 20) / rms
        scale = min(scale, v_peak * 0.8 / np.abs(x).max())  # never louder than the voice's peaks
        s0 = int(round(t * SR))
        seg = (x * scale)[: max(0, len(v) - s0)]
        (wet if do_duck else dry)[s0:s0 + len(seg)] += seg
    out = v + wet * duck + dry
    return np.clip(out * 32768, -32768, 32767).astype(np.int16)


def build_narration(ep, timing, out: Path, cues=()):
    total = int(round(timing["total"] * SR)) + SR
    track = np.zeros(total, dtype=np.int32)
    for seg in timing["segments"]:
        pcm = read_pcm(voice_path(ep, seg["id"])).astype(np.int32)
        s = int(round(seg["speech_start"] * SR))
        track[s:s + len(pcm)] += pcm[: max(0, total - s)]
    track = np.clip(track, -32768, 32767).astype(np.int16)[: int(round(timing["total"] * SR))]
    if cues:
        track = mix_sfx(track, cues)
    raw = out.with_suffix(".raw")
    raw.write_bytes(track.tobytes())
    loudnorm_two_pass(raw, out)
    raw.unlink()


TARGET_I, TARGET_TP, TARGET_LRA = -14.0, -1.5, 11.0


def measure_lufs(path: Path):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


def loudnorm_two_pass(raw: Path, out: Path):
    """Two-pass loudnorm. Pass 1 measures the narration + SFX track only (intro/outro audio and the silent
    outro are added later, so they cannot pull the measurement down); pass 2 applies the measured values as one
    linear gain with a true-peak limit. Ep6: single pass gave -15.8 LUFS instead of -14."""
    src = ["-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", str(raw)]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *src, "-af",
                        f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    try:
        j = json.loads(m.group(0))
        meas = {k: float(j[k]) for k in ("input_i", "input_tp", "input_lra", "input_thresh", "target_offset")}
        if meas["input_i"] < -69:
            raise ValueError("track is silent")
    except (AttributeError, ValueError, KeyError) as e:
        print(f"WARN loudnorm measurement failed ({e}); using single pass")
        run(["ffmpeg", "-y", "-v", "error", *src, "-af", f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}",
             "-ar", SR, out])
        return
    gain = TARGET_I - meas["input_i"]
    if meas["input_tp"] + gain <= TARGET_TP:
        # headroom is enough: loudnorm's exact linear mode (one constant gain)
        af = (f"loudnorm=I={TARGET_I}:TP={TARGET_TP}:LRA={TARGET_LRA}:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}"
              f":measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}:linear=true")
    else:
        # peaks would pass the true-peak limit (peaky TTS/SFX): loudnorm then gives up and undershoots, so apply
        # the gain ourselves and catch only the peaks with a limiter
        ceil = 10 ** (TARGET_TP / 20)
        for _ in range(4):   # the limiter takes some loudness back: add it again until within 0.3 LU of the target
            af = f"volume={gain:.2f}dB,alimiter=limit={ceil:.3f}:attack=3:release=60:level=disabled"
            run(["ffmpeg", "-y", "-v", "error", *src, "-af", af, "-ar", SR, out])
            got = measure_lufs(out)
            if got is None or abs(got - TARGET_I) <= 0.3 or gain > 12:
                break
            gain += TARGET_I - got
        print(f"loudnorm limiter path: result {got} LUFS")
        return
    run(["ffmpeg", "-y", "-v", "error", *src, "-af", af, "-ar", SR, out])
    print(f"loudnorm two-pass: measured {meas['input_i']:.1f} LUFS (TP {meas['input_tp']:.1f}) -> target {TARGET_I} (gain {gain:+.1f} dB)")


PRE_ENCODE_TP = -1.3   # limiter ceiling (dBTP) before the AAC encode; final_check fails above -1.0 dBTP (AAC overshoots a little)


def limit_true_peak(wav: Path, ceiling: float = PRE_ENCODE_TP):
    """Final safety limiter on the complete audio track (narration + SFX + intro/outro): keeps the true peak at or
    below `ceiling` dBTP. Ep7: loudnorm left -0.3 dBFS, too hot for YouTube's re-encode. Loudness is hardly touched
    (only the peaks are trimmed). Rewrites `wav` in place; returns (before, after) true peaks."""
    before = true_peak_db(wav)
    if before is None or before <= ceiling:
        return before, before
    lim, tmp = ceiling, wav.with_suffix(".lim.wav")
    after = before
    for _ in range(5):   # alimiter works on sample peaks; lower the limit until the measured true peak fits
        run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-af",
             f"alimiter=limit={10 ** (lim / 20):.4f}:attack=3:release=60:level=disabled", "-ar", SR, "-c:a", "pcm_s16le", tmp])
        after = true_peak_db(tmp)
        if after is None or after <= ceiling + 0.05:
            break
        lim -= after - ceiling + 0.05
    tmp.replace(wav)
    print(f"true-peak limiter: {before:.1f} -> {after:.1f} dBTP (ceiling {ceiling})")
    return before, after


def aac_safe_limit(wav: Path, max_tp: float = -1.0, ceiling: float = PRE_ENCODE_TP):
    """Limit `wav`, then test-encode it like the final audio (AAC 192k) and tighten the limiter until the ENCODED
    true peak is <= max_tp (AAC overshoots the input peaks by up to 1 dB or more). Returns the encoded true peak."""
    limit_true_peak(wav, ceiling)
    probe = wav.with_suffix(".probe.m4a")
    tp = None
    for _ in range(4):
        run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-c:a", "aac", "-b:a", "192k", probe])
        tp = true_peak_db(probe)
        if tp is None or tp <= max_tp:
            break
        ceiling -= (tp - max_tp) + 0.1
        limit_true_peak(wav, ceiling)
    probe.unlink(missing_ok=True)
    print(f"encoded (AAC) true peak {tp} dBTP (limit {max_tp})")
    return tp


def build_chapters(chapters, off: float, narration_total: float, outro: float):
    """[(seconds in the final video, title)]. Script chapters are shifted by the intro length `off`. With an outro
    clip, a script chapter called "Outro" is the narrated sign-off, which ends before the clip starts, so it is
    renamed and a real "Outro" chapter is added where the clip begins (off + narration length)."""
    out = [(0.0 if i == 0 else c["start"] + off, c["title"]) for i, c in enumerate(chapters)]
    if outro:
        out = [(t, "Subscribe and what's next" if title.strip().lower() == "outro" else title) for t, title in out]
        out.append((off + narration_total, "Outro"))
    return out


def prepare_clip(path: Path, limit: float, renders: Path, tag: str):
    """Check an intro/outro clip and re-encode its picture to the scenes' exact format (stream-copy concat).
    Returns (picture_path, duration_s, audio_pcm_int16 of the same length)."""
    d = stream_duration(path, "v")
    if not d:
        sys.exit(f"{tag}: {path} has no video stream")
    if d > limit + 0.05:
        sys.exit(f"{tag}: {path.name} is {d:.1f}s, limit is {limit:.0f}s")
    n = max(1, round(d * VIDEO["fps"]))
    pic = renders / f"{tag}.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", path, "-an", "-vf", f"scale={VIDEO['width']}:{VIDEO['height']},fps={VIDEO['fps']}",
         "-frames:v", n, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", pic])
    length = int(round(n / VIDEO["fps"] * SR))
    pcm = read_pcm(path) if stream_duration(path, "a") else np.zeros(0, np.int16)
    pcm = np.pad(pcm[:length], (0, max(0, length - len(pcm))))
    return pic, n / VIDEO["fps"], pcm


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
    ap.add_argument("--intro", nargs="?", const=str(CHANNEL / "intro.mp4"), help="intro clip (default channel/intro.mp4)")
    ap.add_argument("--outro", nargs="?", const=str(CHANNEL / "outro.mp4"), help="outro clip (default channel/outro.mp4)")
    ap.add_argument("--no-sfx", action="store_true", help="ignore sfx cues in scenes.json")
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
    for opt, path in (("--intro", a.intro), ("--outro", a.outro)):
        if path and not Path(path).exists():
            sys.exit(f"{opt}: {path} not found (make it with pipeline/make_intro_outro.py)")

    # 1. narration with the pauses baked in (+ sound effects ducked under the voice)
    cues, skipped = ([], []) if a.no_sfx else collect_sfx(ep, script, timing, load_json(ep / "scenes.json", {}))
    for m in skipped:
        print("WARN sfx skipped:", m)
    if cues:
        dens, dwarn = sfx_density(len(cues), timing["total"])
        print(f"mixing {len(cues)} sound effects ({dens:.1f} per minute of narration)")
        if dwarn:
            print("WARN sfx:", dwarn)
    narration = renders / "narration.wav"
    build_narration(ep, timing, narration, cues)

    # 1b. optional intro / outro: picture re-encoded to the scenes' format, audio laid around the narration
    intro = outro = None
    pics_before, pics_after = [], []
    audio = [None, None]
    if a.intro:
        pic, d_in, audio[0] = prepare_clip(Path(a.intro), MAX_INTRO, renders, "intro")
        pics_before, intro = [pic], d_in
    if a.outro:
        pic, d_out, audio[1] = prepare_clip(Path(a.outro), MAX_OUTRO, renders, "outro")
        pics_after, outro = [pic], d_out
    off = intro or 0.0
    if intro or outro:
        full = renders / "narration-full.wav"
        nar = read_pcm(narration)
        parts = [x for x in (audio[0], nar, audio[1]) if x is not None]
        write_wav(full, np.concatenate(parts))
        narration = full

    # 2. picture: concat scenes (all same codec/size/fps -> stream copy)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as lst:
        for f in [*pics_before, *scene_files, *pics_after]:
            lst.write(f"file '{f}'\n")
    picture = renders / "picture.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst.name, "-c", "copy", picture])
    Path(lst.name).unlink()
    # 2b. true-peak safety limiter on the whole track (before it is encoded to AAC)
    aac_safe_limit(narration)
    save_json(ep / "work" / "assembly.json", {"intro": intro or 0.0, "outro": outro or 0.0, "sfx_cues": len(cues), "sfx_per_minute": round(len(cues) / (timing["total"] / 60), 2) if timing.get("total") else 0,
                                              "sfx_skipped": skipped, "outro_start": (off + timing["total"]) if outro else None})

    # 3. captions (shifted by the intro length)
    by_id = {p["id"]: p for p in script["paragraphs"]}
    n, lines = 1, []
    for seg in timing["segments"]:
        for s, e, txt in cues_for(by_id[seg["id"]]["text"], seg["speech_start"], seg["speech"]):
            lines += [str(n), f"{srt_ts(s + off)} --> {srt_ts(e + off)}", txt, ""]
            n += 1
    srt = final / "captions.srt"
    srt.write_text("\n".join(lines))

    # 4. clean version
    clean = final / "episode-no-subs.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", picture, "-i", narration, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", clean])

    tp = true_peak_db(clean)
    if tp is not None and tp > -1.0:
        print(f"WARN true peak after AAC encode is {tp:.1f} dBTP (above -1.0); final_check will fail it")

    # 5. burned-in subtitles
    if not a.skip_burn:
        style = ("FontName=Inter,FontSize=13,Bold=1,PrimaryColour=&H00222222,OutlineColour=&H00ECF4F7,"
                 "BorderStyle=1,Outline=2,Shadow=0,MarginV=22,Alignment=2")
        srt_esc = str(srt).replace("\\", "/").replace(":", "\\:").replace("'", "\\'")
        run(["ffmpeg", "-y", "-v", "error", "-i", clean, "-vf", f"subtitles='{srt_esc}':force_style='{style}'",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-threads", "4", "-c:a", "copy",
             "-movflags", "+faststart", final / "episode.mp4"])

    # 6. chapters
    ch = build_chapters(timing["chapters"], off, timing["total"], outro or 0.0)
    warn = []
    if len(ch) < 3:
        warn.append("YouTube needs at least 3 chapters for chapter markers")
    for (t1, n1), (t2, _) in zip(ch, ch[1:]):
        if t2 - t1 < 10:
            warn.append(f"chapter '{n1}' is shorter than 10 s (YouTube minimum)")
    (final / "chapters.txt").write_text("\n".join(f"{fmt_ts(t)} {title}" for t, title in ch) + "\n")
    shutil.copy(ep / "02-script.md", final / "script.md")
    for w in warn:
        print("WARN", w)
    log_event(ep, "assembled final deliverables")
    print("done:", *sorted(p.name for p in final.iterdir()))


if __name__ == "__main__":
    main()
