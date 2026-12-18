#!/usr/bin/env python3
"""Step 5: render every paragraph's scene from scenes.json, timed to the voice.

scenes.json (written by the visual-artist agent):

    {
      "p001": {"elements": [
          {"type": "stickman", "x": 700, "y": 900, "h": 360, "pose": "wave", "at": 0.2},
          {"type": "spark", "x": 1150, "y": 450, "r": 60, "at": "40%"},
          {"type": "label", "text": "battery", "x": 1150, "y": 300, "to": [1150, 400], "at": 1.5}
      ]},
      ...
    }

`at` = when the element appears: seconds after the paragraph's speech starts,
or a percentage of the spoken line ("40%"), or "word:N" (approx time of word N).
`until` (same formats) makes an element disappear. `dur` = draw-in time (0.5s).
`out: true` (or out: <seconds>) plays the entrance backwards just before `until`.

Frame format comes from the episode (state.json "format", see common.episode_format):
long_horizontal 1920x1080 (default) or short_vertical 1080x1920 (Shorts + cartoon
elements from pipeline/cartoon.py).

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

import cartoon
import stickman as sm
from common import REPO, VIDEO, episode_dir, episode_format, load_json, load_script, log_event, save_json
from stickman import CONTINUOUS, Canvas, text_bbox

FPS = VIDEO["fps"]
# Burned subtitles (2 lines, centred) measured on ep02: x 536-1382, y 902-996.
# Keep drawings out of this box (with margin); outside it, drawings may go to y 1040.
SUB_BOX = (420, 880, 1500, 1010)
# Vertical Shorts (1080x1920) safe areas: burned subtitles sit at y ~1400-1560;
# the Shorts UI covers the top strip, the action buttons (right side, lower half)
# and the title/channel overlay at the bottom.
V_SUB_BOX = (60, 1395, 1020, 1565)
V_TOP = 140                         # only the credit pill may sit above this
V_RIGHT_BUTTONS = (940, 960, 1080, 1920)
V_BOTTOM = 1700                     # keep foreground drawings above this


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
    if t == "stickman":
        h = el.get("h", 320)
        return (el["x"] - h * 0.3, el["y"] - h, el["x"] + h * 0.3, el["y"])
    if t == "spark":
        r = el.get("r", 40)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r)
    if t == "circle":
        return (el["x"] - el["r"], el["y"] - el["r"], el["x"] + el["r"], el["y"] + el["r"])
    if t in cartoon.SPECS and t not in cartoon.BACKDROP:
        return cartoon.bbox(el)
    return None


def overlap(a, b, pad=12):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check_vertical(pid, el, bb):
    name = f"{pid}: {el['type']} {el.get('text', '')!r}"
    box = tuple(round(v) for v in bb)
    if el["type"] == "credit":
        return [f"{name} touches the frame edge {box}"] if bb[0] < 10 or bb[2] > sm.W - 10 or bb[1] < 10 else []
    if bb[0] < 40 or bb[2] > sm.W - 40 or bb[3] > sm.H - 40:
        return [f"{name} touches the frame edge {box}"]
    if bb[1] < V_TOP:
        return [f"{name} is in the top {V_TOP} px (Shorts UI) {box}"]
    if overlap(bb, V_SUB_BOX, pad=0):
        return [f"{name} reaches into the subtitle band y {V_SUB_BOX[1]}-{V_SUB_BOX[3]} {box}"]
    if overlap(bb, V_RIGHT_BUTTONS, pad=0):
        return [f"{name} is under the Shorts buttons (right {sm.W - V_RIGHT_BUTTONS[0]} px of the lower half) {box}"]
    if bb[3] > V_BOTTOM:
        return [f"{name} is below y {V_BOTTOM} (Shorts title overlay) {box}"]
    return []


def check_scene(pid, els, seg, words, fmt="long_horizontal"):
    issues = []
    timed = []
    vertical = fmt == "short_vertical"
    for el in els:
        if el["type"] not in sm.DRAW:
            issues.append(f"{pid}: unknown element type {el['type']!r}")
            continue
        for key in ("path", "photo"):
            if el.get(key) and el["type"] in ("photo", "panel") and not (REPO / el[key]).exists():
                issues.append(f"{pid}: {el['type']} file not found: {el[key]}")
        bb = element_bbox(el)
        if bb is None:
            continue
        a0 = resolve_time(el.get("at"), seg, words)
        a1 = resolve_time(el["until"], seg, words) if "until" in el else seg["duration"]
        timed.append((el, bb, a0, a1))
        if vertical:
            issues += check_vertical(pid, el, bb)
        elif bb[0] < 40 or bb[1] < 40 or bb[2] > sm.W - 40 or bb[3] > sm.H - 40:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} touches the frame edge {tuple(round(v) for v in bb)}")
        elif overlap(bb, SUB_BOX, pad=0):
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} reaches into the subtitle area {tuple(round(v) for v in bb)}")
        if a0 >= seg["duration"]:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} appears after the scene ends")
    for (e1, b1, s1, t1), (e2, b2, s2, t2) in itertools.combinations(timed, 2):
        if s1 >= t2 or s2 >= t1:
            continue  # never on screen together
        texty = {"text", "label", "box"} | cartoon.TEXTY
        if (e1["type"] in texty or e2["type"] in texty) and overlap(b1, b2):
            if {e1["type"], e2["type"]} == {"box"} or e1.get("allow_overlap") or e2.get("allow_overlap"):
                continue
            if e1["type"] == "box" and e2["type"] != "box" and inside(b2, b1):
                continue
            if e2["type"] == "box" and e1["type"] != "box" and inside(b1, b2):
                continue
            issues.append(f"{pid}: overlap {e1['type']} {e1.get('text', e1.get('label', ''))!r} x "
                          f"{e2['type']} {e2.get('text', e2.get('label', ''))!r}")
    photos = [e for e in els if e["type"] == "photo" or (e["type"] == "panel" and e.get("photo"))]
    if photos and not any(e["type"] == "credit" for e in els):
        issues.append(f"{pid}: photo used without a credit pill (add a 'credit' element)")
    return issues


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
        if el.get("out") and "until" in el:
            od = el["out"] if isinstance(el["out"], (int, float)) and not isinstance(el["out"], bool) else 0.35
            p = min(p, max(0.0, (resolve_time(el["until"], seg, words) - t) / od))
        if p < 1 or el["type"] in CONTINUOUS or el.get("pose") == "walk" or cartoon.is_live(el):
            anim = True
        state.append((el, p))
    return state, anim


def draw_frame(state, t, ss, seg=None, total=None) -> Image.Image:
    cv = Canvas(ss)
    cv.seg, cv.total = seg, total
    for el, p in state:
        sm.DRAW[el["type"]](cv, el, p, t)
    return cv.finish()


def render_scene(ep, pid, els, seg, words, ss, out, total=None):
    n = max(1, round(seg["duration"] * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{sm.W}x{sm.H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    for f in range(n):
        t = f / FPS
        state, anim = frame_state(els, t, seg, words)
        key = None if anim else tuple(id(e) for e, _ in state)
        if key is not None and key == last_key:
            ff.stdin.write(last_bytes); continue
        b = draw_frame(state, t, ss, seg, total).tobytes()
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
    fmt = episode_format(ep)
    sm.set_format(fmt)
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        sys.exit("work/timing.json missing - build it from the FINAL voice first (build_timing.py)")
    scenes = load_json(ep / "scenes.json")
    if not scenes:
        sys.exit("scenes.json missing")
    words = {p["id"]: len(p["tts_text"].split()) for p in script["paragraphs"]}

    issues = []
    for seg in timing["segments"]:
        if seg["id"] not in scenes:
            issues.append(f"{seg['id']}: no scene in scenes.json")
            continue
        issues += check_scene(seg["id"], scenes[seg["id"]]["elements"], seg, words[seg["id"]], fmt)

    if a.check:
        frames = ep / "work" / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        thumbs = []
        tw, th, cols = (480, 270, 4) if fmt != "short_vertical" else (270, 480, 6)
        for seg in timing["segments"]:
            if seg["id"] not in scenes or (a.only and seg["id"] not in a.only):
                continue
            els = scenes[seg["id"]]["elements"]
            t = seg["duration"] - 0.05
            st, _ = frame_state(els, t, seg, words[seg["id"]])
            im = draw_frame(st, t, 1, seg, timing["total"])
            im.save(frames / f"{seg['id']}-end.png")
            thumbs.append(im.resize((tw, th)))
        if thumbs:
            cols = min(cols, len(thumbs)) if fmt == "short_vertical" else cols
            rows = (len(thumbs) + cols - 1) // cols
            for page in range(0, rows, 6):
                sheet = Image.new("RGB", (cols * tw, min(6, rows - page) * th), "white")
                for i, tb in enumerate(thumbs[page * cols:(page + 6) * cols]):
                    sheet.paste(tb, ((i % cols) * tw, (i // cols) * th))
                sheet.save(frames / f"contact-sheet-{page // 6 + 1}.png")
        save_json(ep / "work" / "frames" / "layout-issues.json", issues)
        for i in issues:
            print("ISSUE", i)
        print(f"{len(issues)} layout issues; sample frames in {frames}")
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
        render_scene(ep, pid, scenes[pid]["elements"], seg, words[pid], a.ss, out, timing["total"])
        done += 1
        print(f"rendered {pid} ({seg['duration']:.1f}s)", flush=True)
    log_event(ep, f"render_scenes: {done} scenes rendered")


if __name__ == "__main__":
    main()
