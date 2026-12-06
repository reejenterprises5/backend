"""Shared helpers for the YouTube episode pipeline.

Every episode lives in episodes/<slug>/ with this layout:

    state.json          pipeline status + approval gates
    01-outline.md       step 1 output (approved by the owner)
    02-script.md        step 2 output (approved by the owner)
    script.json         parsed script (paragraph ids, tts text, visual notes)
    scenes.json         step 5 scene specs, one entry per paragraph id
    work/               EVERYTHING intermediate (voice clips, scenes, frames,
                        renders). Deleted by the asset-cleaner after delivery.
    final/              the only things kept long-term
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EPISODES = REPO / "episodes"
CHANNEL = REPO / "channel"
VOICE_SAMPLE_DIR = CHANNEL / "voice"

STEPS = [
    "setup",
    "idea",
    "script",
    "voiceover",
    "voice_check",
    "visuals",
    "assembly",
    "final_check",
    "delivered",
    "cleaned",
]

# Gates the owner must approve. Nothing downstream may start until approved.
GATES = {
    "outline": "idea",
    "script": "script",
    "voice_preview": "voice_check",
    "final_watch": "final_check",
}

# Episode 1 lessons, encoded as defaults.
VOICE_CONFIG = REPO / "channel" / "voice" / "config.json"


def voice_config() -> dict:
    """Voice settings. Default: Kokoro 'af_heart' at 0.85 (the Episode 1 voice)."""
    cfg = json.loads(VOICE_CONFIG.read_text()) if VOICE_CONFIG.exists() else {}
    cfg.setdefault("engine", "kokoro")
    cfg.setdefault("kokoro", {}).update({k: v for k, v in {"voice": "af_heart", "speed": 0.85, "lang": "en-us",
                                                          "model_dir": "~/.cache/kokoro"}.items()
                                         if k not in cfg["kokoro"]})
    cfg.setdefault("chatterbox", {"exaggeration": 0.8, "cfg_weight": 0.5, "temperature": 0.8})
    return cfg


def episode_voice(ep: Path, voice: str | None = None, speed: float | None = None) -> dict:
    """Active Kokoro voice for an episode: channel default < episodes/EP/voice.json < explicit arguments.

    voice.json: {"voice": "am_adam", "speed": 0.9}  (written by generate_voice.py --save-voice)
    Returns {"voice", "speed", "source"} where source says where the choice came from."""
    k = voice_config()["kokoro"]
    out, source = {"voice": k["voice"], "speed": k["speed"]}, "channel default"
    ov = load_json(ep / "voice.json", {}) or {}
    if ov.get("voice") or ov.get("speed"):
        out["voice"], out["speed"] = ov.get("voice", out["voice"]), ov.get("speed", out["speed"])
        source = "episode voice.json"
    if voice or speed:
        out["voice"], out["speed"] = voice or out["voice"], speed or out["speed"]
        source = "command line"
    out["source"] = source
    return out


def voice_label(v: dict) -> str:
    return f"{v['voice']} @ {v['speed']} ({v['source']})"


def voices_in_folder(ep: Path) -> dict[str, str]:
    """{paragraph id: voice name} of the clips recorded in work/voice/settings.json (existing wav files only)."""
    meta = load_json(ep / "work" / "voice" / "settings.json", {}) or {}
    return {pid: (m.get("voice") or m.get("engine", "?")) for pid, m in meta.items() if voice_path(ep, pid).exists()}


WPM_FILE = CHANNEL / "voice" / "wpm.json"
DEFAULT_WPM = 150.0


def wpm_key(v: dict) -> str:
    return f"{v['voice']}@{v['speed']}"


def known_wpm(v: dict) -> tuple[float, bool]:
    """(spoken words per minute, measured?) for the voice+speed; falls back to 150 wpm (not measured)."""
    hit = (load_json(WPM_FILE, {}) or {}).get(wpm_key(v))
    return (float(hit["wpm"]), True) if hit else (DEFAULT_WPM, False)


WPM_WINDOW = 3     # "wpm" in wpm.json is the average of the last N episodes (Ep8: one episode swung 161 -> 168)


def update_wpm_entry(old: dict | None, new: dict) -> dict:
    """New wpm.json entry for a voice: keeps a per-episode history (same episode replaces its own line) and sets
    "wpm" to the rolling average of the last WPM_WINDOW episodes. words/speech_seconds/episode describe the latest."""
    hist = list((old or {}).get("history") or ([{k: old[k] for k in ("episode", "wpm", "measured") if k in old}] if old else []))
    hist = [h for h in hist if h.get("episode") != new["episode"]] + [
        {"episode": new["episode"], "wpm": new["wpm"], "measured": new["measured"]}]
    hist = hist[-WPM_WINDOW:]
    entry = dict(new)
    entry["last_wpm"] = new["wpm"]
    entry["wpm"] = round(sum(h["wpm"] for h in hist) / len(hist), 1)
    entry["history"] = hist
    return entry


def record_wpm(ep: Path, v: dict | None = None) -> float | None:
    """Measure words per minute of speech (no pauses) from script.json + timing.json and store it by voice."""
    if ep.name.startswith("scratch-"):    # test episodes use fake voices: never overwrite the measured rate
        return None
    script, timing = load_json(ep / "script.json"), load_json(ep / "work" / "timing.json")
    if not script or not timing:
        return None
    words = sum(len(p["tts_text"].split()) for p in script["paragraphs"])
    secs = sum(s["speech"] for s in timing["segments"])
    if not secs:
        return None
    wpm = round(words / secs * 60, 1)
    v = v or episode_voice(ep)
    data = load_json(WPM_FILE, {}) or {}
    data[wpm_key(v)] = update_wpm_entry(data.get(wpm_key(v)), {
        "wpm": wpm, "words": words, "speech_seconds": round(secs, 1), "episode": ep.name, "measured": now()[:10]})
    save_json(WPM_FILE, data)
    return wpm


PAUSES = {"default": 0.35, "question": 0.8, "chapter_end": 1.4, "final": 1.5}
VIDEO = {"width": 1920, "height": 1080, "fps": 30}
STYLE = {"bg": "#F7F4EC", "ink": "#222222", "accent": "#FF7A1A", "muted": "#8A8A8A"}


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def episode_dir(slug_or_path: str) -> Path:
    p = Path(slug_or_path)
    if p.is_dir():
        return p.resolve()
    p = EPISODES / slug_or_path
    if not p.is_dir():
        sys.exit(f"episode not found: {slug_or_path}")
    return p.resolve()


def true_peak_db(path) -> float | None:
    """Highest true peak (dBTP) of the audio in a file, measured with ffmpeg ebur128 (4x oversampled)."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vn", "-af", "ebur128=peak=true",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.findall(r"True peak:\s*Peak:\s*(-?[\d.]+|-?inf) dBFS", err)
    try:
        return float(m[-1]) if m else None
    except ValueError:
        return None


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text())


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(path)


def load_state(ep: Path) -> dict:
    return load_json(ep / "state.json", {})


def save_state(ep: Path, state: dict) -> None:
    state["updated"] = now()
    save_json(ep / "state.json", state)


def log_event(ep: Path, msg: str) -> None:
    state = load_state(ep)
    state.setdefault("log", []).append({"t": now(), "msg": msg})
    save_state(ep, state)


def load_script(ep: Path) -> dict:
    data = load_json(ep / "script.json")
    if data is None:
        sys.exit("script.json missing: run pipeline/prep_script.py first")
    return data


def voice_path(ep: Path, pid: str) -> Path:
    return ep / "work" / "voice" / f"{pid}.wav"


def ffprobe_duration(path: Path) -> float:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(out)


def stream_duration(path: Path, kind: str) -> float | None:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", f"{kind}:0", "-show_entries",
         "stream=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    ).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return None


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def fmt_ts(sec: float) -> str:
    """YouTube chapter timestamp (m:ss or h:mm:ss)."""
    sec = int(round(sec))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def srt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def find_voice_sample() -> Path | None:
    for ext in ("wav", "mp3", "m4a", "flac"):
        hits = sorted(VOICE_SAMPLE_DIR.glob(f"*.{ext}"))
        if hits:
            return hits[0]
    return None
