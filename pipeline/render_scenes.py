#!/usr/bin/env python3
"""Step 5: render every paragraph's scene from scenes.json, timed to the voice.

scenes.json (written by the visual-artist agent):

    {
      "p001": {"elements": [
          {"type": "stickman", "x": 700, "y": 850, "h": 360, "pose": "wave", "at": 0.2},
          {"type": "spark", "x": 1150, "y": 450, "r": 60, "at": "40%"},
          {"type": "label", "text": "battery", "x": 1150, "y": 300, "to": [1150, 400], "at": 1.5}
      ]},
      ...
    }

`at` = when the element appears: seconds after the paragraph's speech starts,
or a percentage of the spoken line ("40%"), or "word:N" (approx time of word N).
`until` (same formats) makes an element disappear. `dur` = draw-in time (0.5s).

Layout check: ISSUES (block the render) = overlaps, frame edges, the subtitle
area (below y 860), elements appearing after the scene ends. WARNINGS (do not
block; fix or justify) = empty screen at the start (> 1.0 s) or more than 5 s
with nothing new. The first --check run is also kept in
work/frames/layout-issues-first.json (evidence for fixing false alarms).

    python3 pipeline/render_scenes.py EP --check     # overlap check + sample frames only
    python3 pipeline/render_scenes.py EP             # render all missing scenes
    python3 pipeline/render_scenes.py EP --only p003 --force
"""
from __future__ import annotations

import argparse
import itertools
import subprocess
import sys

from PIL import Image

from common import VIDEO, episode_dir, load_json, load_script, log_event, now, save_json
from stickman import DRAW, H, W, Canvas, animated, flatten_for_check, same_slide_other_end, text_bbox

FPS = VIDEO["fps"]
EDGE = 40
# Two-line burned-in subtitles (FontSize 13, MarginV 22) reach up to ~y 875; Episode 3 shaft
# floors at y 900 were hidden behind them. Keep drawings at or above y 860.
SAFE_BOTTOM = H - 220
FIRST_BEAT_MAX = 1.0   # s - something must be on screen by then
BEAT_GAP_MAX = 5.0     # s - longest stretch with nothing new appearing / moving


def resolve_time(v, seg, words: int) -> float:
    """Return seconds from segment start."""
    off = seg["speech_start"] - seg["start"]
    if v is None:
        return 0.0
    if isinstance(v, (int, float)):
        return off + float(v)
    v = str(v).strip()
    if v.endswith("%"):
        return off + seg["speech"] * float(v[:-1]) / 100
    if v.startswith("word:"):
        n = int(v.split(":")[1])
        return off + seg["speech"] * min(n, words) / max(words, 1)
    return off + float(v)


def element_bbox(el):
    t = el["type"]
    if t in ("text", "label"):
        return text_bbox(el["text"], el["x"], el["y"], el.get("size", 64 if t == "text" else 44))
    if t == "box":
        return tuple(el["xy"])
    if t == "doors":
        return None  # drawn inside a door frame; the frame box is checked
    if t == "stickman":
        h = el.get("h", 320)
        return (el["x"] - h * 0.3, el["y"] - h, el["x"] + h * 0.3, el["y"])
    if t == "spark":
        r = el.get("r", 40)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r)
    if t in ("circle", "wheel", "cross"):
        r = el.get("r", 80)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r)
    if t == "gauge":
        r = el.get("r", 70)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"])
    return None


def line_bbox(el):
    """Bounding box of a line-like element (path / arrow); only used for the subtitle-area check."""
    if el["type"] == "path" and el.get("points"):
        pts = el["points"]
    elif el["type"] == "arrow" and "from" in el and "to" in el:
        pts = [el["from"], el["to"]]
    else:
        return None
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def clipped(bb, el):
    """Limit a bbox to the clip window of the group it is in (None if nothing is drawn)."""
    c = el.get("_clip")
    if bb is None or not c:
        return bb
    bb = (max(bb[0], c[0]), max(bb[1], c[1]), min(bb[2], c[2]), min(bb[3], c[3]))
    return bb if bb[0] <= bb[2] and bb[1] <= bb[3] else None


def overlap(a, b, pad=12):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check_scene(pid, els, seg, words):
    issues = []
    timed = []
    els = [f for el in els for f in flatten_for_check(el)]
    for el in els:
        bb = element_bbox(el)
        if bb is None:
            lb = clipped(line_bbox(el), el)  # lines: only the subtitle area matters (they may run off the sides)
            if lb and lb[3] > SAFE_BOTTOM:
                issues.append(f"{pid}: {el['type']} reaches into the subtitle area (below y {SAFE_BOTTOM}) "
                              f"{tuple(round(v) for v in lb)}")
            continue
        a0 = resolve_time(el.get("at"), seg, words)
        a1 = resolve_time(el["until"], seg, words) if "until" in el else seg["duration"]
        timed.append((el, bb, a0, a1))
        cb = clipped(bb, el)
        if cb and (cb[0] < EDGE or cb[1] < EDGE or cb[2] > W - EDGE):
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} touches the frame edge {tuple(round(v) for v in cb)}")
        elif cb and cb[3] > SAFE_BOTTOM:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} reaches into the subtitle area "
                          f"(below y {SAFE_BOTTOM}) {tuple(round(v) for v in cb)}")
        if a0 >= seg["duration"]:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} appears after the scene ends")
    for (e1, b1, s1, t1), (e2, b2, s2, t2) in itertools.combinations(timed, 2):
        if s1 >= t2 or s2 >= t1 or same_slide_other_end(e1, e2):
            continue  # never on screen together
        texty = {"text", "label", "box"}
        if (e1["type"] in texty or e2["type"] in texty) and overlap(b1, b2):
            if {e1["type"], e2["type"]} == {"box"} or e1.get("allow_overlap") or e2.get("allow_overlap"):
                continue
            if e1["type"] == "box" and e2["type"] != "box" and inside(b2, b1):
                continue
            if e2["type"] == "box" and e1["type"] != "box" and inside(b1, b2):
                continue
            issues.append(f"{pid}: overlap {e1['type']} {e1.get('text', e1.get('label', ''))!r} x "
                          f"{e2['type']} {e2.get('text', e2.get('label', ''))!r}")
    return list(dict.fromkeys(issues))  # sliding groups give identical start/end copies


def minor(el) -> bool:
    """A small grey note is not a new visual beat (Episode 3 p049: a card with only "older estimate" for ~6 s)."""
    if el["type"] not in ("text", "label"):
        return False
    return el.get("color") == "muted" and el.get("size", 64 if el["type"] == "text" else 44) < 40


def pacing_warnings(pid, els, seg, words):
    """Empty-screen check: something on screen within FIRST_BEAT_MAX s, and no stretch longer than
    BEAT_GAP_MAX s with nothing new appearing or moving (draw-ins and group slides count as activity)."""
    end = seg["duration"]
    spans = []
    for el in els:
        a0 = resolve_time(el.get("at"), seg, words)
        if a0 < end:
            spans.append((a0, a0 + el.get("dur", 0.5), minor(el)))
    if not spans:
        return [f"{pid}: empty screen - no element appears in this scene"]
    spans.sort()
    out = []
    if spans[0][0] > FIRST_BEAT_MAX:
        out.append(f"{pid}: empty screen for the first {spans[0][0]:.1f} s - put a first element at `at` <= 0.5")
    beats = [(s, e) for s, e, m in spans if not m] or [spans[0][:2]]
    busy = beats[0][1]
    for s, e in beats[1:] + [(end, end)]:
        if s - busy > BEAT_GAP_MAX:
            where = "the scene ends" if s >= end else f"{s:.1f} s"
            out.append(f"{pid}: nothing new on screen from {busy:.1f} s until {where} ({s - busy:.1f} s) - add a beat")
        busy = max(busy, e)
    return out


def issue_kind(msg: str) -> str:
    for key, kind in (("overlap", "overlap"), ("frame edge", "frame edge"), ("subtitle area", "subtitle area"),
                      ("after the scene ends", "after scene end"), ("no scene", "missing scene"),
                      ("empty screen", "empty start"), ("nothing new", "beat gap")):
        if key in msg:
            return kind
    return "other"


def inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


def frame_state(els, t, seg, words):
    state = []
    anim = False
    for el in els:
        a0 = resolve_time(el.get("at"), seg, words)
        if t < a0:
            continue
        if "until" in el and t >= resolve_time(el["until"], seg, words):
            continue
        p = min(1.0, (t - a0) / el.get("dur", 0.5))
        if p < 1 or animated(el):
            anim = True
        state.append((el, p))
    return state, anim


def draw_frame(state, t, ss) -> Image.Image:
    cv = Canvas(ss)
    for el, p in state:
        DRAW[el["type"]](cv, el, p, t)
    return cv.finish()


def render_scene(ep, pid, els, seg, words, ss, out):
    n = max(1, round(seg["duration"] * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    for f in range(n):
        t = f / FPS
        state, anim = frame_state(els, t, seg, words)
        key = None if anim else tuple(id(e) for e, _ in state)
        if key is not None and key == last_key:
            ff.stdin.write(last_bytes); continue
        b = draw_frame(state, t, ss).tobytes()
        ff.stdin.write(b)
        last_key, last_bytes = key, b
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit(f"ffmpeg failed on {pid}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--check", action="store_true", help="only check layout and write sample frames")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--ss", type=int, default=2, help="supersampling (1 = fast draft)")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing - build it from the FINAL voice first (build_timing.py)")
    scenes = load_json(ep / "scenes.json")
    if not scenes:
        sys.exit("scenes.json missing")
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}

    issues, warnings = [], []
    for seg in timing["segments"]:
        if seg["id"] not in scenes:
            issues.append(f"{seg['id']}: no scene in scenes.json")
            continue
        issues += check_scene(seg["id"], scenes[seg["id"]]["elements"], seg, words[seg["id"]])
        warnings += pacing_warnings(seg["id"], scenes[seg["id"]]["elements"], seg, words[seg["id"]])

    if a.check:
        frames = ep / "work" / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for seg in timing["segments"]:
            if seg["id"] not in scenes or (a.only and seg["id"] not in a.only):
                continue
            els = scenes[seg["id"]]["elements"]
            t = seg["duration"] - 0.05
            st, _ = frame_state(els, t, seg, words[seg["id"]])
            im = draw_frame(st, t, 1)
            im.save(frames / f"{seg['id']}-end.png")
            thumbs.append(im.resize((480, 270)))
        if thumbs:
            cols = 4
            rows = (len(thumbs) + cols - 1) // cols
            for page in range(0, rows, 6):
                sheet = Image.new("RGB", (cols * 480, min(6, rows - page) * 270), "white")
                for i, th in enumerate(thumbs[page * cols:(page + 6) * cols]):
                    sheet.paste(th, ((i % cols) * 480, (i // cols) * 270))
                sheet.save(frames / f"contact-sheet-{page // 6 + 1}.png")
        save_json(frames / "layout-issues.json", issues)
        save_json(frames / "layout-warnings.json", warnings)
        counts = {}
        for m in issues + warnings:
            counts[issue_kind(m)] = counts.get(issue_kind(m), 0) + 1
        first = frames / "layout-issues-first.json"
        if not first.exists():  # keep the first run's list: the evidence for fixing false-alarm types
            save_json(first, {"checked": now(), "counts": counts, "issues": issues, "warnings": warnings})
        for i in issues:
            print("ISSUE", i)
        for w in warnings:
            print("WARN", w)
        print("by type:", ", ".join(f"{k} {v}" for k, v in sorted(counts.items())) or "none")
        print(f"{len(issues)} layout issues, {len(warnings)} pacing warnings; sample frames in {frames}")
        sys.exit(1 if issues else 0)

    if issues:
        for i in issues:
            print("ISSUE", i)
        sys.exit("fix layout issues first (run with --check)")

    out_dir = ep / "work" / "renders" / "scenes"
    done = 0
    for seg in timing["segments"]:
        pid = seg["id"]
        if a.only and pid not in a.only:
            continue
        out = out_dir / f"{pid}.mp4"
        if out.exists() and not a.force:
            continue
        render_scene(ep, pid, scenes[pid]["elements"], seg, words[pid], a.ss, out)
        done += 1
        print(f"rendered {pid} ({seg['duration']:.1f}s)", flush=True)
    log_event(ep, f"render_scenes: {done} scenes rendered")


if __name__ == "__main__":
    main()
