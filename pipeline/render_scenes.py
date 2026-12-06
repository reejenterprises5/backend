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

    python3 pipeline/render_scenes.py EP --check     # overlap check + sample frames only
    python3 pipeline/render_scenes.py EP             # render all missing scenes
    python3 pipeline/render_scenes.py EP --only p003 --force
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import subprocess
import sys
import time

from PIL import Image

from common import VIDEO, episode_dir, load_json, load_script, log_event, save_json
from stickman import (ANIMATED_POSES, CONTINUOUS, DRAW, H, W, Canvas, ImageError, anchor, image_file, image_layout, image_path, move_waypoints,
                      moved, set_image_root, shifted, text_bbox)
from stickman_rich import CONT_KINDS, bbox_of as rich_bbox, is_texty

FPS = VIDEO["fps"]
# Burned subtitles (2 lines, centred) measured on ep02: x 536-1382, y 902-996.
# Keep drawings out of this box (with margin); outside it, drawings may go to y 1040.
SUB_BOX = (420, 880, 1500, 1010)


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


def move_times(el, seg, words):
    """(start, end) seconds from segment start of an element's move tween."""
    m = el["move"]
    a0 = resolve_time(el.get("at"), seg, words)
    start = resolve_time(m["at"], seg, words) if m.get("at") is not None else a0 + el.get("dur", 0.5)
    return start, start + m.get("dur", 1.0)


def element_bbox(el):
    """Bounding box; for a moving element the union of the boxes along its waypoints."""
    if "move" in el:
        ax, ay = anchor(el)
        boxes = []
        for wx, wy in move_waypoints(el):
            e = shifted(el, wx - ax, wy - ay)
            e["r"] = max(el.get("r", 40), el["move"].get("r_to") or 0) if e["type"] in ("spark", "circle", "pip") else e.get("r")
            if e.get("r") is None:
                e.pop("r", None)
            boxes.append(_bbox(e))
        boxes = [b for b in boxes if b]
        if not boxes:
            return None
        u = _union(boxes)
        return _grow(u, 30) if el["move"].get("smooth") else u  # a spline can overshoot its waypoints
    return _bbox(el)


def _union(bs):
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))


def _grow(b, g):
    return (b[0] - g, b[1] - g, b[2] + g, b[3] + g)


def _bbox(el):
    t = el["type"]
    if t in ("text", "label"):
        return text_bbox(el["text"], el["x"], el["y"], el.get("size", 64 if t == "text" else 44))
    if t == "box":
        return tuple(el["xy"])
    if t == "image":   # frame + picture + caption + credit
        return image_layout(el)["bbox"]
    if t == "stickman":
        h = el.get("h", 320)
        return (el["x"] - h * 0.3, el["y"] - h, el["x"] + h * 0.3, el["y"])
    if t == "path":
        pts = el["points"]
        g = el.get("width", 8) / 2
        return (min(x for x, _ in pts) - g, min(y for _, y in pts) - g, max(x for x, _ in pts) + g, max(y for _, y in pts) + g)
    if t in ("scene_bg", "title_card", "caption_word", "smoke", "prop", "bar", "orbit"):
        return rich_bbox(el) if t != "scene_bg" else None   # Ep8 elements
    if t in ("spark", "pip"):
        r = el.get("r", 40)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r)
    if t == "circle":
        return (el["x"] - el["r"], el["y"] - el["r"], el["x"] + el["r"], el["y"] + el["r"])
    return None


def overlap(a, b, pad=12):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def _seg_hits_box(p, q, box):
    """Does the segment p-q touch the rectangle box (x0, y0, x1, y1)? (Liang-Barsky clipping)"""
    (x0, y0), (x1, y1) = p, q
    t0, t1 = 0.0, 1.0
    for d, lo, hi, a in ((x1 - x0, box[0], box[2], x0), (y1 - y0, box[1], box[3], y0)):
        if abs(d) < 1e-9:
            if a < lo or a > hi:
                return False
            continue
        ta, tb = (lo - a) / d, (hi - a) / d
        t0, t1 = max(t0, min(ta, tb)), min(t1, max(ta, tb))
        if t0 > t1:
            return False
    return True


def path_hits_box(el, box, pad=12, samples=9):
    """Does a drawn path (anywhere along its move, if it has one) cross the text box? Tests the real line segments,
    not the path's bounding box, so a text inside a shape or beside an L-shaped line is not a false alarm."""
    grown = _grow(box, pad + el.get("width", 8) / 2)
    variants = [moved(el, i / (samples - 1)) for i in range(samples)] if "move" in el else [el]
    for v in variants:
        pts = [tuple(pt) for pt in v["points"]]
        if v.get("closed") and pts[0] != pts[-1]:
            pts.append(pts[0])
        if any(_seg_hits_box(a, b, grown) for a, b in zip(pts, pts[1:])):
            return True
    return False


def _nm(el):
    return el.get("text") or el.get("label") or el.get("path") or el.get("kind") or ""


def check_scene(pid, els, seg, words):
    issues = []
    timed = []
    for el in els:
        if el["type"] == "image":
            try:
                image_file(el)
                image_layout(el)
                hl = el.get("highlight")
                if hl and not (len(hl) == 4 and all(0 <= v <= 1 for v in hl) and hl[0] < hl[2] and hl[1] < hl[3]):
                    issues.append(f"{pid}: image {el['path']!r} highlight must be [x0,y0,x1,y1] fractions 0-1, got {hl}")
            except ImageError as e:
                issues.append(f"{pid}: {e}")
                continue
        bb = element_bbox(el)
        a0 = resolve_time(el.get("at"), seg, words)
        a1 = resolve_time(el["until"], seg, words) if "until" in el else seg["duration"]
        if el["type"] == "path":   # only judged against text/labels below (paths often run off the frame on purpose)
            timed.append((el, None, a0, a1))
            continue
        if bb is None:
            continue
        timed.append((el, bb, a0, a1))
        if bb[0] < 40 or bb[1] < 40 or bb[2] > W - 40 or bb[3] > H - 40:
            issues.append(f"{pid}: {el['type']} {_nm(el)!r} touches the frame edge {tuple(round(v) for v in bb)}")
        elif overlap(bb, SUB_BOX, pad=0):
            issues.append(f"{pid}: {el['type']} {_nm(el)!r} reaches into the subtitle area {tuple(round(v) for v in bb)}")
        if a0 >= seg["duration"]:
            issues.append(f"{pid}: {el['type']} {_nm(el)!r} appears after the scene ends")
        if "move" in el:
            try:
                ms, me = move_times(el, seg, words)
                if me > seg["duration"] + 0.05:
                    issues.append(f"{pid}: move of {el['type']} {el.get('text', '')!r} ends after the scene ends "
                                  f"({me:.1f}s > {seg['duration']:.1f}s)")
            except (KeyError, ValueError, TypeError) as e:
                issues.append(f"{pid}: bad move on {el['type']}: {e!r}")
    for (e1, b1, s1, t1), (e2, b2, s2, t2) in itertools.combinations(timed, 2):
        if s1 >= t2 or s2 >= t1:
            continue  # never on screen together
        words_ = {"text", "label"}
        # a path is judged by its real line segments against every text/label (any element, also while moving)
        for pa, pb, bb_ in ((e1, e2, b2), (e2, e1, b1)):
            if pa["type"] == "path" and pb["type"] in words_ and bb_ is not None and not (pa.get("allow_overlap") or pb.get("allow_overlap")) \
                    and path_hits_box(pa, bb_):
                issues.append(f"{pid}: path crosses {pb['type']} {pb.get('text', '')!r}"
                              f"{' (moving)' if 'move' in pa else ''} at {tuple(round(v) for v in bb_)}"
                              f" - move the text or add allow_overlap if intended")
        if "path" in (e1["type"], e2["type"]):
            continue
        if (is_texty(e1) or is_texty(e2)) and overlap(b1, b2):
            if {e1["type"], e2["type"]} == {"box"} or e1.get("allow_overlap") or e2.get("allow_overlap"):
                continue
            if e1["type"] == "box" and e2["type"] != "box" and inside(b2, b1):
                continue
            if e2["type"] == "box" and e1["type"] != "box" and inside(b1, b2):
                continue
            issues.append(f"{pid}: overlap {e1['type']} {_nm(e1)!r} x "
                          f"{e2['type']} {_nm(e2)!r}")
    return list(dict.fromkeys(issues))   # many strokes of one drawing hit the same label: report it once


def inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


_FINISHED = {}  # id(original element) -> (original, element at end of its move); keeps the original alive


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
        if p < 1 or el["type"] in CONTINUOUS or el.get("pose") in ANIMATED_POSES \
                or (el["type"] == "prop" and el.get("kind") in CONT_KINDS) or el.get("shiver"):
            anim = True
        if "move" in el:
            ms, me = move_times(el, seg, words)
            if t <= ms:
                pass                       # not started: the element itself (stable identity -> frame cache)
            elif t >= me:
                el = _FINISHED.setdefault(id(el), (el, moved(el, 1.0)))[1]
            else:
                anim = True
                el = moved(el, (t - ms) / (me - ms))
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


def _file_digest(p) -> str:
    try:
        st = p.stat()
        return f"{st.st_size}:{st.st_mtime_ns}:" + hashlib.sha256(p.read_bytes()).hexdigest()[:16]
    except OSError:
        return "missing"


def scene_hash(els, seg, words, ss) -> str:
    """Cache key of one rendered scene: its elements + timing + quality. Any change re-renders just that scene."""
    d = {"els": els, "seg": seg, "words": words, "ss": ss, "fps": FPS, "v": 1}
    imgs = {}
    for el in els:   # a replaced picture (same path, new bytes) must re-render the scene
        if el.get("type") == "image" and "path" in el:
            imgs[el["path"]] = _file_digest(image_path(el))
    if imgs:         # only when pictures are used, so caches of picture-less scenes stay valid
        d["images"] = imgs
    blob = json.dumps(d, sort_keys=True)
    return hashlib.sha256(blob.encode()).hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode")
    ap.add_argument("--check", action="store_true", help="only check layout and write sample frames")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--ss", type=int, default=2, help="supersampling (1 = fast draft)")
    a = ap.parse_args()

    ep = episode_dir(a.episode)
    set_image_root(ep)   # relative picture paths (work/images/x.jpg) are relative to the episode folder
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
        issues += check_scene(seg["id"], scenes[seg["id"]]["elements"], seg, words[seg["id"]])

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
            try:
                im = draw_frame(st, t, 1)
            except ImageError:
                continue   # already reported as an ISSUE above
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
    cache_path = ep / "work" / "renders" / "scene-cache.json"   # {pid: {"hash", "seconds", "ss"}}
    cache = load_json(cache_path, {}) or {}
    done, kept, t_all = 0, 0, time.time()
    for seg in timing["segments"]:
        pid = seg["id"]
        if a.only and pid not in a.only:
            continue
        out = out_dir / f"{pid}.mp4"
        h = scene_hash(scenes[pid]["elements"], seg, words[pid], a.ss)
        if out.exists() and not a.force:
            known = cache.get(pid)
            if known is None:        # render from before the cache existed: keep it (use --force to redo)
                kept += 1
                continue
            if known["hash"] == h:
                kept += 1
                continue
            print(f"{pid}: scene changed since last render -> re-rendering", flush=True)
        t0 = time.time()
        render_scene(ep, pid, scenes[pid]["elements"], seg, words[pid], a.ss, out)
        sec = time.time() - t0
        cache[pid] = {"hash": h, "seconds": round(sec, 1), "ss": a.ss}
        save_json(cache_path, cache)
        done += 1
        print(f"rendered {pid} ({seg['duration']:.1f}s of video) in {sec:.1f}s render time", flush=True)
    slow = sorted(((v["seconds"], k) for k, v in cache.items()), reverse=True)[:3]
    print(f"{done} rendered, {kept} up to date (cache), {time.time() - t_all:.0f}s total; slowest: "
          + ", ".join(f"{k} {s:.0f}s" for s, k in slow))
    log_event(ep, f"render_scenes: {done} scenes rendered, {kept} cached, {time.time() - t_all:.0f}s")


if __name__ == "__main__":
    main()
