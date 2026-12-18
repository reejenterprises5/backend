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


def voice_config(fmt: str | None = None) -> dict:
    """Voice settings. Default: Kokoro 'af_heart' at 0.85 (the Episode 1 voice).

    Pass the episode format: for 'short_vertical' the kokoro voice/speed come from
    kokoro.shorts (default 'am_adam' at 0.85 - owner's choice for Shorts, 2026-12-18).
    """
    cfg = json.loads(VOICE_CONFIG.read_text()) if VOICE_CONFIG.exists() else {}
    cfg.setdefault("engine", "kokoro")
    cfg.setdefault("kokoro", {}).update({k: v for k, v in {"voice": "af_heart", "speed": 0.85, "lang": "en-us",
                                                          "model_dir": "~/.cache/kokoro"}.items()
                                         if k not in cfg["kokoro"]})
    shorts = {"voice": "am_adam", "speed": 0.85, **cfg["kokoro"].pop("shorts", {})}
    if fmt == "short_vertical":
        cfg["kokoro"].update({k: v for k, v in shorts.items() if k in ("voice", "speed")})
    cfg.setdefault("chatterbox", {"exaggeration": 0.8, "cfg_weight": 0.5, "temperature": 0.8})
    return cfg
PAUSES = {"default": 0.35, "question": 0.8, "chapter_end": 1.4, "final": 1.5}
VIDEO = {"width": 1920, "height": 1080, "fps": 30}
# Per-episode frame format. Default = the long 16:9 stickman format. An episode
# opts into the vertical Shorts format with "format": "short_vertical" in
# state.json (preferred) or as a top-level key in scenes.json.
FORMATS = {
    "long_horizontal": {"width": 1920, "height": 1080},
    "short_vertical": {"width": 1080, "height": 1920},
}
DEFAULT_FORMAT = "long_horizontal"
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


def load_json(path: Path, default=None):
    if not path.exists():
        return default
    return json.loads(path.read_text())


def save_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    tmp.replace(path)


def episode_format(ep: Path) -> str:
    """'long_horizontal' (default, 1920x1080) or 'short_vertical' (1080x1920)."""
    fmt = load_json(ep / "state.json", {}).get("format")
    if not fmt:
        scenes = load_json(ep / "scenes.json", {}) or {}
        fmt = scenes.get("format") if isinstance(scenes.get("format"), str) else None
    fmt = fmt or DEFAULT_FORMAT
    if fmt not in FORMATS:
        sys.exit(f"unknown format {fmt!r} (use one of {', '.join(FORMATS)})")
    return fmt


def frame_size(ep: Path) -> tuple[int, int]:
    f = FORMATS[episode_format(ep)]
    return f["width"], f["height"]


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
