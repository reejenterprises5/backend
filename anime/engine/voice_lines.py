#!/usr/bin/env python3
"""Parse the anime screenplay and generate one WAV per dialogue line (Kokoro).

  pipeline/heavy.sh python3 anime/engine/voice_lines.py [EP_DIR] [--only 5.8] [--force]
"""
import argparse, json, re, sys
from pathlib import Path
import numpy as np, soundfile as sf

VOICES = {  # speaker: (voice, speed, lang)  - owner-approved
    "AKARI": ("af_heart", 0.85, "en-us"),
    "MIO": ("af_bella", 0.95, "en-us"),
    "REN": ("am_adam", 0.9, "en-us"),
    "LANTERN": ("am_onyx", 0.75, "en-us"),
    "TEACHER": ("bm_george", 0.9, "en-gb"),
}
HEAD = re.compile(r"^###\s+(\d+)\.(\d+)\s*\|\s*([\d.]+)s\b")
LINE = re.compile(r"^(AKARI|MIO|REN|LANTERN|TEACHER)(\s*\(V\.O\.\))?:\s*(.+?)\s*$")
PAD = 0.05
DEF_EP = Path(__file__).resolve().parents[1] / "episodes" / "ep01-the-city-that-forgets"

def parse(path):
    shots, cur = [], None
    for raw in Path(path).read_text().splitlines():
        if raw.startswith("## "):
            cur = None
            if raw.startswith("## Appendix"):
                break
            continue
        m = HEAD.match(raw)
        if m:
            cur = {"shot": f"{m[1]}.{m[2]}", "shot_seconds": float(m[3]), "reuse": False, "lines": []}
            shots.append(cur)
            continue
        if cur is None:
            continue
        if raw.startswith("REUSE:") or "REUSE:" in raw and raw.startswith("###"):
            cur["reuse"] = True
        m = LINE.match(raw)
        if m:
            cur["lines"].append((m[1], bool(m[2]), m[3]))
    # reuse flag also from header
    return shots

def trim(x, sr):
    a = np.abs(x)
    idx = np.where(a > 0.01 * max(a.max(), 1e-9))[0]
    if len(idx) == 0:
        return x
    pad = int(PAD * sr)
    return x[max(0, idx[0] - pad): idx[-1] + 1 + pad]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ep", nargs="?", default=str(DEF_EP))
    ap.add_argument("--only")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    ep = Path(a.ep)
    out = ep / "work" / "voice"
    out.mkdir(parents=True, exist_ok=True)
    shots = parse(ep / "02-script.md")
    text = (ep / "02-script.md").read_text()
    for s in shots:  # header-based reuse detection
        if re.search(rf"^### {re.escape(s['shot'])} \|.*REUSE:", text, re.M):
            s["reuse"] = True
    from kokoro_onnx import Kokoro
    k = Kokoro(str(Path.home() / ".cache/kokoro/kokoro-v1.0.onnx"), str(Path.home() / ".cache/kokoro/voices-v1.0.bin"))
    manifest = []
    for s in shots:
        for i, (spk, vo, txt) in enumerate(s["lines"], 1):
            name = f"{s['shot']}-{i}-{spk.lower()}{'-vo' if vo else ''}.wav"
            f = out / name
            entry = {"shot": s["shot"], "k": i, "speaker": spk, "vo": vo, "text": txt,
                     "file": None if s["reuse"] else name, "seconds": None,
                     "shot_seconds": s["shot_seconds"], "reuse": s["reuse"]}
            if not s["reuse"]:
                if a.force or not f.exists() or (a.only and s["shot"] == a.only):
                    voice, speed, lang = VOICES[spk]
                    x, sr = k.create(txt, voice=voice, speed=speed, lang=lang)
                    x = trim(np.asarray(x, dtype=np.float32), sr)
                    sf.write(f, x, sr)
                    print(f"[voice] {name}  {len(x)/sr:.2f}s", flush=True)
                info = sf.info(f)
                entry["seconds"] = round(info.frames / info.samplerate, 3)
            manifest.append(entry)
    (out / "manifest.json").write_text(json.dumps(manifest, indent=1))
    print(f"[voice] {len(manifest)} entries -> {out/'manifest.json'}")

if __name__ == "__main__":
    main()
