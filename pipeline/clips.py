#!/usr/bin/env python3
"""Video clip inserts: real/stock clips shown over (or instead of) part of the picture.

Per-episode file EP/clips.json - a list of entries:
    {"id": "c1", "file": "work/clips/x.webm",       # relative to EP
     "para": "p012", "at": 2.0,                      # seconds after the paragraph's speech start; also "word:N" / "N%"
     (or "time": 61.5,)                              # absolute seconds in the video
     "duration": 4.0, "trim_start": 0.0,             # seconds shown / seconds skipped inside the clip
     "mode": "inset" | "full", "position": "top-right",
     "credit": "Video: Name / CC BY 4.0"}            # "" for public domain
position (inset only): top-right (default), top-left, top-center, centre, left, right.
The inset never overlaps the subtitle box (x 420-1500, y 880-1010).
The clip's own audio is always dropped.

CLI:  python3 pipeline/clips.py resolve EP     (print resolved entries + problems)
"""
from __future__ import annotations

import sys
from pathlib import Path

import sfx
from common import VIDEO, load_json

W, H = VIDEO["width"], VIDEO["height"]
FPS = VIDEO["fps"]
FADE = 0.25
INSET_FRAC = 0.55
BORDER, MARGIN = 3, 10          # thin black border inside a small off-white margin
EDGE = 40                       # distance of the inset from the frame edge
SUB_BOX = (420, 880, 1500, 1010)
POSITIONS = ("top-right", "top-left", "top-center", "centre", "left", "right")


def load(ep: Path) -> list[dict]:
    data = load_json(ep / "clips.json", None)
    if data is None:
        return []
    if isinstance(data, dict):
        data = data.get("clips", [])
    return data


def inset_geometry(position: str):
    """-> (x, y, w, h) of the whole framed inset (clip + border + margin) on the 1920x1080 frame."""
    pad = 2 * (BORDER + MARGIN)
    cw = int(W * INSET_FRAC) // 2 * 2
    ch = int(cw * 9 / 16) // 2 * 2
    tw, th = cw + pad, ch + pad
    mid_y = (SUB_BOX[1] - th) // 2          # vertically centred above the subtitle box
    pos = {"top-right": (W - tw - EDGE, EDGE), "top-left": (EDGE, EDGE), "top-center": ((W - tw) // 2, EDGE),
           "centre": ((W - tw) // 2, mid_y), "left": (EDGE, mid_y), "right": (W - tw - EDGE, mid_y)}
    if position not in pos:
        raise ValueError(f"unknown position {position!r} (use {', '.join(POSITIONS)})")
    x, y = pos[position]
    return x, y, cw, ch


def resolve(ep: Path, script: dict, timing: dict) -> list[dict]:
    """Entries with absolute start/end ('t', 'end'), absolute file path, defaults filled. Raises ValueError."""
    segs = {s["id"]: s for s in timing["segments"]}
    paras = {p["id"]: p for p in script["paragraphs"]}
    out = []
    for i, c in enumerate(load(ep)):
        src = f"clips.json[{i}]" + (f" ({c['id']})" if c.get("id") else "")
        for k in ("file", "duration"):
            if k not in c:
                raise ValueError(f"{src}: missing {k!r}")
        if "time" in c:
            t = float(c["time"])
        else:
            pid = c.get("para")
            if pid not in segs:
                raise ValueError(f"{src}: unknown paragraph {pid!r} (give para+at or time)")
            t = segs[pid]["speech_start"] + sfx._offset(c.get("at", 0), segs[pid], paras[pid]["text"])
        mode = c.get("mode", "inset")
        if mode not in ("inset", "full"):
            raise ValueError(f"{src}: mode must be inset or full")
        if mode == "inset":
            inset_geometry(c.get("position", "top-right"))
        d = float(c["duration"])
        if d < 2 * FADE + 0.1:
            raise ValueError(f"{src}: duration {d}s too short (min {2 * FADE + 0.1:.1f}s)")
        out.append({"id": c.get("id") or f"clip{i + 1}", "src": src, "path": ep / c["file"], "file": c["file"],
                    "t": round(max(t, 0.0), 3), "duration": d, "end": round(max(t, 0.0) + d, 3),
                    "trim_start": float(c.get("trim_start", 0)), "mode": mode,
                    "position": c.get("position", "top-right"), "credit": (c.get("credit") or "").strip()})
    return sorted(out, key=lambda c: c["t"])


def load_sources(ep: Path) -> dict:
    """work/clips/sources.json (written by the clip-sourcing step), tolerant of shape: a list of records,
    {"clips": [...]} or {id: record}. Returns {key: record} with keys = id, file path and file name."""
    data = load_json(ep / "work" / "clips" / "sources.json", None)
    if data is None:
        return {}
    if isinstance(data, dict) and isinstance(data.get("clips", data.get("sources")), list):
        data = data.get("clips", data.get("sources"))
    if isinstance(data, dict):
        data = [{"id": k, **v} for k, v in data.items() if isinstance(v, dict)]
    idx = {}
    for r in data:
        for k in (r.get("id"), r.get("file"), Path(str(r.get("file") or r.get("path") or "")).name or None):
            if k:
                idx.setdefault(str(k), r)
    return idx


def source_for(entry: dict, sources: dict):
    return sources.get(entry["id"]) or sources.get(entry["file"]) or sources.get(Path(entry["file"]).name)


def needs_attribution(rec: dict | None) -> bool:
    """CC0 / public domain / 'none' -> False; anything else (CC BY, CC BY-SA, unknown licence) -> True."""
    if not rec:
        return False
    for k in ("attribution_required", "requires_attribution", "needs_attribution"):
        if k in rec:
            return bool(rec[k])
    lic = str(rec.get("licence") or rec.get("license") or "").lower().replace("-", " ").replace("_", " ")
    if not lic:
        return bool(rec.get("attribution_text"))
    if any(w in lic for w in ("public domain", "cc0", "pdm", "pexels", "pixabay", "no attribution")):
        return False
    return True


def credit_png(text: str, out: Path) -> tuple[int, int]:
    """Small credit label (bottom-left, left of the subtitle box). Returns (w, h)."""
    from PIL import Image, ImageDraw
    from stickman import font
    f = font(22)
    max_w = SUB_BOX[0] - 24 - 20
    words, lines, cur = text.split(), [], ""
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for w in words:
        trial = (cur + " " + w).strip()
        if cur and probe.textlength(trial, font=f) > max_w - 20:
            lines.append(cur); cur = w
        else:
            cur = trial
    lines.append(cur)
    lh = 28
    tw = int(max(probe.textlength(l, font=f) for l in lines)) + 20
    im = Image.new("RGBA", (tw, lh * len(lines) + 10), (247, 244, 236, 215))
    d = ImageDraw.Draw(im)
    for n, l in enumerate(lines):
        d.text((10, 5 + n * lh), l, fill=(34, 34, 34, 255), font=f)
    im.save(out)
    return im.size


def build_filter(entries: list[dict], tmp: Path, first_input: int = 1):
    """-> (extra ffmpeg input args, filter_complex, out label). Input 0 is the picture, clips follow."""
    inputs, parts = [], []
    cur = "0:v"
    idx = first_input
    credits = []
    for n, e in enumerate(entries):
        d, t = e["duration"], e["t"]
        inputs += ["-ss", f"{e['trim_start']}", "-t", f"{d + 1}", "-i", str(e["path"])]
        if e["mode"] == "inset":
            x, y, cw, ch = inset_geometry(e["position"])
        else:
            x, y, cw, ch = 0, 0, W, H
        chain = [f"fps={FPS}", f"scale={cw}:{ch}:force_original_aspect_ratio=increase", f"crop={cw}:{ch}", "setsar=1",
                 f"tpad=stop_mode=clone:stop_duration={d}", f"trim=duration={d}", "setpts=PTS-STARTPTS"]
        if e["mode"] == "inset":
            chain += [f"pad={cw + 2 * BORDER}:{ch + 2 * BORDER}:{BORDER}:{BORDER}:color=black",
                      f"pad={cw + 2 * (BORDER + MARGIN)}:{ch + 2 * (BORDER + MARGIN)}:{MARGIN}:{MARGIN}:color=0xF7F4EC"]
        chain += ["format=yuva420p", f"fade=t=in:st=0:d={FADE}:alpha=1", f"fade=t=out:st={d - FADE:.3f}:d={FADE}:alpha=1",
                  f"setpts=PTS+{t}/TB"]
        parts.append(f"[{idx}:v]" + ",".join(chain) + f"[c{n}]")
        nxt = f"v{n}"
        parts.append(f"[{cur}][c{n}]overlay={x}:{y}:eof_action=pass:enable='between(t,{t},{e['end']})'[{nxt}]")
        cur = nxt
        idx += 1
        if e["credit"]:
            png = tmp / f"credit-{n}.png"
            credit_png(e["credit"], png)
            credits.append((n, png, e))
    for n, png, e in credits:
        inputs += ["-loop", "1", "-t", f"{e['end'] + 1}", "-i", str(png)]
        nxt = f"k{n}"
        from PIL import Image
        h = Image.open(png).height
        parts.append(f"[{cur}][{idx}:v]overlay=24:{H - 24 - h}:eof_action=pass:enable='between(t,{e['t']},{e['end']})'[{nxt}]")
        cur = nxt
        idx += 1
    return inputs, ";".join(parts), cur


def main():
    from common import episode_dir, load_script
    if len(sys.argv) < 3 or sys.argv[1] != "resolve":
        sys.exit(__doc__)
    ep = episode_dir(sys.argv[2])
    for e in resolve(ep, load_script(ep), load_json(ep / "work" / "timing.json")):
        print(f"{e['t']:8.2f}-{e['end']:8.2f}s {e['id']:10s} {e['mode']:5s} {e['file']}  credit={e['credit']!r}")


if __name__ == "__main__":
    main()
