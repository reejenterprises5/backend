#!/usr/bin/env python3
"""Background sound effects (owner rule 2026-11-30: sound effects YES, music NEVER).

Builds, from scenes.json + work/timing.json (the FINAL voice timing):
    work/renders/sfx.wav          event-synced spot effects (not yet ducked)
    work/renders/ambience.wav     very quiet room/paper tone (filtered noise only)
    work/renders/sfx-events.json  every effect placed (time, sound, source element)

assemble.py then ducks sfx.wav under the narration (sidechain compression: the
effects drop while the voice is speaking) and mixes everything (`mix()` below).
Levels/switches live in channel/sfx/config.json; sounds in channel/sfx/*.wav
(synthesised by pipeline/sfx_library.py - noise only, no tones).

    python3 pipeline/sfx.py EP                    # build sfx.wav + ambience.wav, print stats
    python3 pipeline/sfx.py EP --no-ambience
    pipeline/heavy.sh python3 pipeline/sfx.py EP --preview final/episode.mp4 --ss 0 --t 60 \
        --out work/sfx-preview-start.mp4          # mix onto an existing picture (owner preview)

Element type -> sound (see map_element):
    scene change -> whoosh   chapter change -> chapter swish
    circle/dot, image, small text, labelled box -> pop      label -> tick
    path / arrow / unlabelled box (ink, muted) -> pencil scribble (length = draw time)
    path / arrow / box in orange accent -> marker stroke
    spark, big or orange text, CAPS stamp box (MYTH), big orange circle, orange burst -> reveal
    stickman (appear / pose change) -> nothing (too frequent; the scene whoosh covers it)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import CHANNEL, episode_dir, load_json, load_script, log_event, run, save_json  # noqa: E402
import sfx_library  # noqa: E402

SR = sfx_library.SR
CONFIG = CHANNEL / "sfx" / "config.json"
DEFAULTS = {
    "enabled": True,
    "effects_db": -20.0,          # library gain; measured ~-25 dB under the voice in pauses, ~-31 while speaking
    "ambience": True,
    "ambience_db": -33.0,         # room tone, measured ~35 dB under the voice (not ducked)
    "min_gap": 0.25,              # seconds between two effects
    "max_per_second": 2,          # effects in any rolling 1 s window
    "dedupe_window": 0.1,         # elements within this time = one effect
    "max_scribble": 1.2, "min_scribble": 0.12,
    "scene_whoosh_lead": 0.12,    # whoosh starts this much before the cut
    "pitch_var": 0.04, "gain_var_db": 1.5, "seed": 7,
    "sound_db": {"pop": 0, "tick": -2, "pencil": -3, "marker": -2, "whoosh": 0, "chapter": 2, "reveal": 2},
    "color_db": {"muted": -3},
    "ducking": {"threshold": 0.06, "ratio": 2, "attack_ms": 15, "release_ms": 350},
}
PRIORITY = {"tick": 1, "pop": 2, "pencil": 2, "marker": 2, "whoosh": 3, "reveal": 4, "chapter": 5}
SCRIBBLES = {"pencil", "marker"}


def config() -> dict:
    cfg = json.loads(json.dumps(DEFAULTS))
    if CONFIG.exists():
        user = json.loads(CONFIG.read_text())
        for k, v in user.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            elif not k.startswith("_"):
                cfg[k] = v
    return cfg


# ---------------------------------------------------------------- mapping
def map_element(el: dict):
    """Return (sound, length_s or None) for one scenes.json element, or None to stay silent."""
    t, col = el["type"], el.get("color")
    dur = float(el.get("dur", 0.5))
    if t == "stickman":
        return None
    if t == "spark":
        return "reveal", None
    if t == "text":
        big = el.get("size", 64) >= 80 or el.get("underline") or col == "accent"
        return ("reveal" if big else "pop"), None
    if t == "label":
        return "tick", None
    if t == "circle":
        if col == "accent" and el.get("r", 0) >= 40:
            return "reveal", None
        return "pop", None
    if t == "box":
        lab = str(el.get("label") or "")
        if lab and lab.isupper() and len(lab) >= 3:   # stamp: MYTH, FALSE, ...
            return "reveal", None
        if lab:
            return "pop", None
        return ("marker" if col == "accent" else "pencil"), dur
    if t in ("path", "arrow"):
        return ("marker" if col == "accent" else "pencil"), dur
    if t == "image":
        return "pop", None
    return None


def episode_events(ep: Path, cfg: dict) -> tuple[list[dict], float]:
    """All candidate effects in the final timeline, before rate limiting."""
    from render_scenes import resolve_time   # same time rules as the renderer
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing - run build_timing.py after voice approval")
    scenes = load_json(ep / "scenes.json") or {}
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}
    chapter_starts = {round(c["start"], 3) for c in timing["chapters"][1:]}
    ev = []
    for i, seg in enumerate(timing["segments"]):
        if i:
            kind = "chapter" if round(seg["start"], 3) in chapter_starts else "whoosh"
            ev.append({"t": seg["start"] - cfg["scene_whoosh_lead"], "sound": kind, "src": f"{seg['id']}:cut"})
        els = (scenes.get(seg["id"]) or {}).get("elements", [])
        cands = []
        for j, el in enumerate(els):
            m = map_element(el)
            if not m:
                continue
            rel = resolve_time(el.get("at"), seg, words.get(seg["id"], 1))
            if rel >= seg["duration"] - 0.05:
                continue
            cands.append({"t": seg["start"] + rel, "sound": m[0], "len": m[1], "src": f"{seg['id']}:{j}:{el['type']}",
                          "color": el.get("color")})
        # orange burst: >= 4 accent strokes at the same moment -> one reveal
        by_t: dict = {}
        for c in cands:
            if c["sound"] == "marker":
                by_t.setdefault(round(c["t"], 1), []).append(c)
        for group in by_t.values():
            if len(group) >= 4:
                group[0].update(sound="reveal", len=None, src=group[0]["src"] + "(burst)")
        ev += cands
    ev.sort(key=lambda e: e["t"])
    return ev, timing["total"]


def rate_limit(ev: list[dict], cfg: dict) -> list[dict]:
    """Dedupe simultaneous elements, enforce min gap and per-second density, keep priority."""
    # 1. same moment (within dedupe_window) -> keep the strongest (longest scribble on ties)
    groups, cur = [], []
    for e in ev:
        if cur and e["t"] - cur[0]["t"] > cfg["dedupe_window"]:
            groups.append(cur); cur = []
        cur.append(e)
    if cur:
        groups.append(cur)
    merged = [max(g, key=lambda e: (PRIORITY[e["sound"]], e.get("len") or 0)) for g in groups]
    merged = [dict(m, n=len(g)) for m, g in zip(merged, groups)]

    # 2. min gap + density, greedy in time order; stronger events can replace weaker
    kept: list[dict] = []
    for e in merged:
        if kept and e["t"] - kept[-1]["t"] < cfg["min_gap"]:
            if PRIORITY[e["sound"]] > PRIORITY[kept[-1]["sound"]]:
                kept[-1] = e
            continue
        window = [k for k in kept if e["t"] - k["t"] < 1.0]
        if len(window) >= cfg["max_per_second"] and PRIORITY[e["sound"]] < 3:
            continue
        kept.append(e)
    # 3. a scribble stops when the next effect starts (no layered scratching)
    for a, b in zip(kept, kept[1:]):
        if a["sound"] in SCRIBBLES:
            a["len"] = min(a["len"] or 0.5, b["t"] - a["t"])
    return kept


# ---------------------------------------------------------------- rendering
def load_library() -> dict:
    import soundfile as sf
    sfx_library.ensure()
    lib = {}
    for name in sfx_library.SOUNDS:
        lib[name] = [sf.read(str(sfx_library.LIB / f"{name}-{v + 1}.wav"), dtype="float32")[0]
                     for v in range(sfx_library.VARIANTS)]
    return lib


def render(events: list[dict], total: float, cfg: dict) -> np.ndarray:
    lib = load_library()
    rng = np.random.default_rng(cfg["seed"])
    n = int(round(total * SR))
    out = np.zeros(n + SR * 2, dtype=np.float64)
    for e in events:
        name = e["sound"]
        x = lib[name][rng.integers(len(lib[name]))].astype(np.float64)
        pitch = 1 + rng.uniform(-cfg["pitch_var"], cfg["pitch_var"])
        gain_db = (cfg["effects_db"] + cfg["sound_db"].get(name, 0) + cfg["color_db"].get(e.get("color") or "", 0)
                   + rng.uniform(-cfg["gain_var_db"], cfg["gain_var_db"]))
        if name in SCRIBBLES:
            ln = float(np.clip(e.get("len") or 0.5, cfg["min_scribble"], cfg["max_scribble"]))
            m = int(ln * SR / pitch)
            off = rng.integers(0, max(1, len(x) - m))
            x = x[off:off + m].copy()
            a, b = min(len(x) // 4, int(0.01 * SR)), min(len(x) // 3, int(0.06 * SR))
            x[:a] *= np.linspace(0, 1, a)
            x[-b:] *= np.linspace(1, 0, b)
        # pitch variation by resampling (also changes length slightly - fine for noise)
        idx = np.arange(0, len(x) - 1, pitch)
        x = np.interp(idx, np.arange(len(x)), x) * 10 ** (gain_db / 20)
        s = int(round(max(0.0, e["t"]) * SR))
        if s >= n:
            continue
        out[s:s + len(x)] += x[: len(out) - s]
    return out[:n]


def render_ambience(total: float, cfg: dict) -> np.ndarray:
    import soundfile as sf
    sfx_library.ensure()
    loop = sf.read(str(sfx_library.LIB / "ambience-room.wav"), dtype="float32")[0].astype(np.float64)
    n = int(round(total * SR))
    reps = n // len(loop) + 1
    y = np.tile(loop, reps)[:n] * 10 ** (cfg["ambience_db"] / 20)
    f = min(n // 2, SR)  # 1 s fade in/out
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def write(path: Path, x: np.ndarray):
    import soundfile as sf
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(path), np.clip(x, -1, 1).astype(np.float32), SR, subtype="PCM_16")


def build(ep: Path, ambience: bool | None = None, quiet=False) -> dict:
    """Build work/renders/sfx.wav (+ ambience.wav). Returns stats."""
    cfg = config()
    if ambience is not None:
        cfg["ambience"] = ambience
    cand, total = episode_events(ep, cfg)
    events = rate_limit(cand, cfg)
    renders = ep / "work" / "renders"
    write(renders / "sfx.wav", render(events, total, cfg))
    amb = renders / "ambience.wav"
    if cfg["ambience"]:
        write(amb, render_ambience(total, cfg))
    elif amb.exists():
        amb.unlink()
    counts: dict = {}
    for e in events:
        counts[e["sound"]] = counts.get(e["sound"], 0) + 1
    gaps = np.diff([e["t"] for e in events]) if len(events) > 1 else np.array([0.0])
    dens = max((sum(1 for k in events if 0 <= k["t"] - e["t"] < 1.0) for e in events), default=0)
    stats = {"candidates": len(cand), "events": len(events), "per_minute": round(len(events) / total * 60, 1),
             "by_sound": counts, "min_gap_s": round(float(gaps.min()), 3), "max_in_1s": dens,
             "total_s": total, "ambience": cfg["ambience"]}
    save_json(renders / "sfx-events.json", {"stats": stats, "config": cfg,
                                            "events": [{k: (round(v, 3) if isinstance(v, float) else v)
                                                        for k, v in e.items()} for e in events]})
    if not quiet:
        print("sfx:", json.dumps(stats))
    return stats


# ---------------------------------------------------------------- mixing
def read_wav(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def _db(x):
    return float(20 * np.log10(max(x, 1e-9)))


def measure(narr, sfx_ducked, sfx_dry, amb, events) -> dict:
    """Objective level report (Claude cannot hear audio). Effects are short and
    sparse, so they are measured PER EVENT: loudest 50 ms window in the first
    0.3 s of each effect, split by whether the narration is speaking then. All
    "*_under_voice_db" numbers are relative to the narration's speech RMS."""
    w = int(0.05 * SR)
    nk = len(narr) // w
    vr = np.sqrt(np.mean(narr[: nk * w].reshape(nk, w) ** 2, axis=1))
    voice = _db(np.sqrt(np.mean(vr[vr > 0.01] ** 2))) if (vr > 0.01).any() else -99.0
    lv = {"speaking": ([], []), "pause": ([], [])}
    for e in events:
        s = int(max(0.0, e["t"]) * SR)
        d, x = sfx_dry[s:s + int(0.3 * SR)], sfx_ducked[s:s + int(0.3 * SR)]
        k = min(len(d), len(x)) // w
        if k < 1:
            continue
        top = lambda y: _db(np.sqrt(np.mean(y[: k * w].reshape(k, w) ** 2, axis=1)).max())  # noqa: E731
        v = narr[s:s + int(0.3 * SR)]
        key = "speaking" if len(v) and np.sqrt(np.mean(v ** 2)) > 10 ** (-35 / 20) else "pause"
        lv[key][0].append(top(d))
        lv[key][1].append(top(x))
    st = {"narration_speech_rms_db": round(voice, 1), "events_speaking": len(lv["speaking"][0]),
          "events_in_pauses": len(lv["pause"][0])}
    for key in ("speaking", "pause"):
        dry, duck = lv[key]
        if dry:
            st[f"sfx_under_voice_db_{key}"] = round(voice - float(np.median(duck)), 1)
            st[f"ducking_db_{key}"] = round(float(np.median(np.array(duck) - np.array(dry))), 1)
    st["sfx_peak_db"] = round(_db(np.abs(sfx_ducked).max() if len(sfx_ducked) else 0), 1)
    st["narration_peak_db"] = round(_db(np.abs(narr).max()), 1)
    if amb is not None and len(amb):
        st["ambience_under_voice_db"] = round(voice - _db(np.sqrt(np.mean(amb ** 2))), 1)
    return st


def mix(narration: Path, sfx_wav: Path, ambience_wav: Path | None, out: Path, cfg: dict | None = None) -> dict:
    """narration + (sfx ducked by narration via sidechaincompress) + ambience -> out (48 kHz mono WAV)."""
    cfg = cfg or config()
    d = cfg["ducking"]
    ducked = out.with_name(out.stem + "-sfx-ducked.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", sfx_wav, "-i", narration, "-filter_complex",
         f"[0:a]aresample={SR}[s];[1:a]aresample={SR}[k];"
         f"[s][k]sidechaincompress=threshold={d['threshold']}:ratio={d['ratio']}:attack={d['attack_ms']}:"
         f"release={d['release_ms']}:makeup=1[o]", "-map", "[o]", "-ac", "1", "-c:a", "pcm_f32le", ducked])
    narr, sd, dry = read_wav(narration), read_wav(ducked), read_wav(sfx_wav)
    amb = read_wav(ambience_wav) if ambience_wav and Path(ambience_wav).exists() else None
    n = len(narr)
    fit = lambda x: np.pad(x, (0, max(0, n - len(x))))[:n]  # noqa: E731
    sd, dry = fit(sd), fit(dry)
    y = narr + sd + (fit(amb) if amb is not None else 0)
    peak = np.abs(y).max()
    if peak > 0.97:  # never clip; narration loudness is unchanged in practice (peak headroom is ample)
        y *= 0.97 / peak
    import soundfile as sf
    sf.write(str(out), y.astype(np.float32), SR, subtype="PCM_16")
    ev = load_json(Path(sfx_wav).with_name("sfx-events.json"), {}).get("events", [])
    st = measure(narr, sd, dry, fit(amb) if amb is not None else None, ev)
    st["mix_peak_db"] = round(_db(np.abs(y).max()), 1)
    st["safety_gain_db"] = round(_db(min(1.0, 0.97 / peak)) if peak > 0 else 0.0, 2)
    ducked.unlink()
    return st


# ---------------------------------------------------------------- preview on an existing picture
def preview(ep: Path, video: Path, ss: float, t: float, out: Path, ambience: bool | None):
    """Rebuild narration + sfx from work/, mix, and put [ss, ss+t] onto `video`'s picture."""
    from assemble import build_narration
    cfg = config()
    if ambience is not None:
        cfg["ambience"] = ambience
    timing = load_json(ep / "work" / "timing.json")
    renders = ep / "work" / "renders"
    renders.mkdir(parents=True, exist_ok=True)
    narration = renders / "narration.wav"
    if not narration.exists():
        build_narration(ep, timing, narration)
    build(ep, ambience=cfg["ambience"])
    mixed = renders / "mix-preview.wav"
    st = mix(narration, renders / "sfx.wav", renders / "ambience.wav" if cfg["ambience"] else None, mixed, cfg)
    run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-t", f"{t:.3f}", "-i", video,
         "-ss", f"{ss:.3f}", "-t", f"{t:.3f}", "-i", mixed, "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-threads", "4", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out])
    mixed.unlink()
    print("mix:", json.dumps(st))
    print("preview:", out)


def main():
    ap = argparse.ArgumentParser(description="Build the sound-effects track (no music, ever).")
    ap.add_argument("episode")
    ap.add_argument("--no-ambience", action="store_true", help="skip the quiet room-tone bed")
    ap.add_argument("--preview", metavar="VIDEO", help="mix onto this video's picture (e.g. final/episode.mp4)")
    ap.add_argument("--ss", type=float, default=0.0, help="preview start (s)")
    ap.add_argument("--t", type=float, default=60.0, help="preview length (s)")
    ap.add_argument("--out", help="preview output path (default work/sfx-preview.mp4)")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    amb = False if a.no_ambience else None
    if a.preview:
        v = Path(a.preview)
        v = v if v.is_absolute() else ep / v
        o = Path(a.out) if a.out else ep / "work" / "sfx-preview.mp4"
        o = o if o.is_absolute() else ep / o
        preview(ep, v, a.ss, a.t, o, amb)
        return
    build(ep, ambience=amb)
    log_event(ep, "sfx: built sound-effects track")


if __name__ == "__main__":
    main()
