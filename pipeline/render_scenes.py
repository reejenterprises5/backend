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
import itertools
import math
import os
import subprocess
import sys

if "--vertical" in sys.argv:  # 1080x1920 Short; must be set before common/stickman are imported
    os.environ["YT_VIDEO_SIZE"] = "1080x1920"

from PIL import Image

from common import VIDEO, episode_dir, load_json, load_script, log_event, save_json
from stickman import (SUB_BOX, H, W, Canvas, _el_text_bbox, accel_bbox, hand_bbox, phone_bbox, airfoil_params, airfoil_points, anchor, button_bbox,
                      cam_point, car_bbox, cartoon_person_bbox, clock_bbox, heat_bbox, thermometer_bbox, tree_bbox, counter_text, draw_element, ease_by, force_arrow_geom,
                      force_label_pos, icon_bbox, is_continuous, pin_bbox, shift_el, sun_bbox, text_bbox)

FPS = VIDEO["fps"]
TH = (480, 270) if W > H else (270, 480)  # contact-sheet thumbnail size
# SUB_BOX (subtitle area to keep clear) is defined in stickman.py.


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
        n = float(v.split(":")[1])
        return off + seg["speech"] * min(n, words) / max(words, 1)
    return off + float(v)


def element_bbox(el):
    t = el["type"]
    if t in ("text", "label"):
        return _el_text_bbox(el, el.get("size", 64 if t == "text" else 44))
    if t == "cartoon_person":
        return cartoon_person_bbox(el)
    if t == "sun":
        return sun_bbox(el)
    if t == "pin":
        return pin_bbox(el)
    if t == "icon":
        return icon_bbox(el)
    if t == "button":
        return button_bbox(el)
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
    if t == "counter":
        size = el.get("size", 96)
        bbs = [text_bbox(counter_text(el, k), el["x"], el["y"], size) for k in (0.0, 1.0)]
        return (min(b[0] for b in bbs), min(b[1] for b in bbs), max(b[2] for b in bbs), max(b[3] for b in bbs))
    if t == "airfoil":
        pts = airfoil_points(*airfoil_params(el))
        return (min(q[0] for q in pts), min(q[1] for q in pts), max(q[0] for q in pts), max(q[1] for q in pts))
    if t == "car":
        return car_bbox(el)
    if t == "phone":
        return phone_bbox(el)
    if t == "accel":
        return accel_bbox(el)
    if t == "hand":
        return hand_bbox(el)
    if t == "thermometer":
        return thermometer_bbox(el)
    if t == "clock":
        return clock_bbox(el)
    if t == "tree" and el.get("check"):  # (Ep 8) trees are scenery; opt in to the layout check
        return tree_bbox(el)
    if t == "heat" and el.get("check"):
        return heat_bbox(el)
    if t == "force_arrow":
        poly, tip, u = force_arrow_geom(dict(el, pulse=False))
        xs, ys = [q[0] for q in poly], [q[1] for q in poly]
        if el.get("label"):
            lb = text_bbox(el["label"], *force_label_pos(el, tip, u), el.get("size", 52))
            xs += [lb[0], lb[2]]; ys += [lb[1], lb[3]]
        return (min(xs), min(ys), max(xs), max(ys))
    return None  # image / flow / path / arrow / poly / snow: not checked (backgrounds, shapes and lines)


def move_end(el):
    """el as it sits after all its `move` steps (for the layout check)."""
    mv = el.get("move")
    if not mv:
        return el
    ax, ay = anchor(el)
    x, y = ax, ay
    for m in (mv if isinstance(mv, list) else [mv]):
        x, y = m["to"] if "to" in m else (x + m["by"][0], y + m["by"][1])
    return shift_el(el, x - ax, y - ay)


def scene_camera(scene, seg, words):
    """Sorted camera keyframes [(t, zoom, x, y, ease)] or None."""
    cam = scene.get("camera") if isinstance(scene, dict) else None
    if not cam:
        return None
    return sorted((resolve_time(k.get("t", k.get("at", 0)), seg, words), float(k.get("zoom", 1)),
                   float(k.get("x", W / 2)), float(k.get("y", H / 2)), k.get("ease")) for k in cam)


def overlap(a, b, pad=12):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check_scene(pid, els, seg, words, camera=None):
    issues = []
    timed = []
    for el in els:
        bb = element_bbox(el)
        if bb is None:
            continue
        if "move" in el:  # also check where it ends up
            eb = element_bbox(move_end(el))
            if eb[0] < 40 or eb[1] < 40 or eb[2] > W - 40 or eb[3] > H - (140 if H > W else 40) or overlap(eb, SUB_BOX, pad=0):
                if not el.get("offscreen_ok"):
                    issues.append(f"{pid}: {el['type']} {el.get('text', el.get('label', ''))!r} moves to the frame "
                                  f"edge or subtitle area {tuple(round(v) for v in eb)} (set offscreen_ok if meant)")
        if camera:  # zoomed/panned view must not push it into the subtitle area
            for _, z, cx, cy, _e in camera:
                x0, y0 = cam_point((z, cx, cy), bb[0], bb[1])
                x1, y1 = cam_point((z, cx, cy), bb[2], bb[3])
                if x1 > 0 and x0 < W and y1 > 0 and y0 < H and overlap((x0, y0, x1, y1), SUB_BOX, pad=0):
                    issues.append(f"{pid}: camera zoom {z:g} pushes {el['type']} {el.get('text', el.get('label', ''))!r}"
                                  f" into the subtitle area")
                    break
        a0 = resolve_time(el.get("at"), seg, words)
        a1 = resolve_time(el["until"], seg, words) if "until" in el else seg["duration"]
        timed.append((el, bb, a0, a1))
        if bb[0] < 40 or bb[1] < 40 or bb[2] > W - 40 or bb[3] > H - (140 if H > W else 40):  # Shorts: bottom 140 px
            issues.append(f"{pid}: {el['type']} {el.get('text', el.get('label', ''))!r} touches the frame edge {tuple(round(v) for v in bb)}")
        elif overlap(bb, SUB_BOX, pad=0):
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} reaches into the subtitle area {tuple(round(v) for v in bb)}")
        if a0 >= seg["duration"]:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} appears after the scene ends")
    for (e1, b1, s1, t1), (e2, b2, s2, t2) in itertools.combinations(timed, 2):
        if s1 >= t2 or s2 >= t1:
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
    return issues


def inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


def _steps(spec):
    return spec if isinstance(spec, list) else [spec]


def animate(el, t, seg, words):
    """Apply `move` / `rotate` / `kenburns` timing. Returns (element to draw, still moving?)."""
    if not any(k in el for k in ("move", "rotate", "kenburns", "press_at", "ring", "sag", "slide", "combs_at", "scale")):
        return el, False
    e, moving = dict(el), False
    t_el = resolve_time(el.get("at"), seg, words)

    def window(m):
        t0 = resolve_time(m["at"], seg, words) if "at" in m else t_el
        return t0, max(1e-6, float(m.get("dur", 1.0)))

    if el.get("move"):
        ax, ay = anchor(el)
        x, y = ax, ay
        for i, m in enumerate(_steps(el["move"])):
            t0, d = window(m)
            if t < t0 and i:
                break
            sx, sy = m.get("from", (x, y))
            ex, ey = m["to"] if "to" in m else (sx + m["by"][0], sy + m["by"][1])
            k = ease_by(m.get("ease"), (t - t0) / d)
            x, y = sx + (ex - sx) * k, sy + (ey - sy) * k
            moving |= t0 <= t < t0 + d
        e = shift_el(e, x - ax, y - ay)
    rot = el.get("rotate")
    if rot is not None:
        if isinstance(rot, (int, float)):
            e["_rot"] = float(rot)
        else:
            a = 0.0
            for i, m in enumerate(_steps(rot)):
                t0, d = window(m)
                if t < t0 and i:
                    break
                a0 = float(m.get("from", a))
                a = a0 + (float(m.get("to", a0)) - a0) * ease_by(m.get("ease"), (t - t0) / d)
                moving |= t0 <= t < t0 + d
            e["_rot"] = a
        e["_pivot"] = tuple(e["pivot"]) if "pivot" in e else anchor(e)
    for key in ("sag", "slide", "scale"):  # accel: animated weight offsets (px); (Ep 9) clock scale; same step format as rotate
        spec = el.get(key)
        if spec is None or isinstance(spec, (int, float)):
            continue
        v = 0.0
        for i, m in enumerate(_steps(spec)):
            t0, d = window(m)
            if t < t0 and i:
                break
            v0 = float(m.get("from", v))
            v = v0 + (float(m.get("to", v0)) - v0) * ease_by(m.get("ease"), (t - t0) / d)
            moving |= t0 <= t < t0 + d
        e["_" + key] = v
    if "combs_at" in el:  # accel: comb fingers slide in (0.6 s)
        e["_combs_t"] = resolve_time(el["combs_at"], seg, words)
        moving |= e["_combs_t"] <= t < e["_combs_t"] + 0.6
    if el.get("ring"):  # bell icon wobble starts when it appears
        e["_t0"] = t_el
    if "press_at" in el:  # button press (scales down and back over 0.35 s)
        e["_press"] = resolve_time(el["press_at"], seg, words)
        moving |= e["_press"] <= t < e["_press"] + 0.4
    if el.get("kenburns"):
        kb = el["kenburns"] if isinstance(el["kenburns"], dict) else {}
        e["_t0"], e["_sd"] = t_el, seg["duration"]
        moving |= t < t_el + kb.get("dur", seg["duration"])
    return e, moving


def frame_state(els, t, seg, words):
    state = []
    anim = False
    for el in els:
        a0 = resolve_time(el.get("at"), seg, words)
        if t < a0:
            continue
        p = min(1.0, (t - a0) / el.get("dur", 0.5))
        if "until" in el:
            tu = resolve_time(el["until"], seg, words)
            if t >= tu:
                continue
            if el.get("fade_out"):  # fade/undraw over the last fade_out seconds before `until`
                p = min(p, (tu - t) / float(el["fade_out"]))
        if p < 1 or is_continuous(el) or el.get("pose") == "walk":
            anim = True
        e, moving = animate(el, t, seg, words)
        anim |= moving
        if e is not el:
            e["_id"] = id(el)
        state.append((e, p))
    return state, anim


def camera_at(keys, t):
    """Camera (zoom, x, y) at time t, and whether it is moving. None = no camera."""
    if not keys:
        return None, False
    if t <= keys[0][0]:
        k = keys[0]
    elif t >= keys[-1][0]:
        k = keys[-1]
    else:
        i = next(i for i in range(1, len(keys)) if t < keys[i][0])
        (t0, z0, x0, y0, _), (t1, z1, x1, y1, e) = keys[i - 1], keys[i]
        f = ease_by(e, (t - t0) / max(1e-6, t1 - t0))
        return (z0 * (z1 / z0) ** f, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f), (z0, x0, y0) != (z1, x1, y1)
    return (None if (k[1], k[2], k[3]) == (1.0, W / 2, H / 2) else k[1:4]), False


def camera_ss(keys, ss):
    """Supersampling for a camera scene: zoomed-in frames get more pixels so lines stay sharp (max 3)."""
    if not keys:
        return ss
    return min(max(ss, 3), max(ss, math.ceil(ss * max(k[1] for k in keys) - 1e-6)))


def draw_frame(state, t, ss, cam=None) -> Image.Image:
    cv = Canvas(ss)
    for el, p in state:
        draw_element(cv, el, p, t)
    return cv.finish(cam)


def scene_frame(scene, t, seg, words, ss) -> Image.Image:
    """One frame of a scene (elements + camera) - used by --check and handy for previews."""
    keys = scene_camera(scene, seg, words)
    st, _ = frame_state(scene["elements"], t, seg, words)
    cam, _ = camera_at(keys, t)
    return draw_frame(st, t, camera_ss(keys, ss) if cam else ss, cam)


def render_scene(ep, pid, els, seg, words, ss, out, scene=None):
    n = max(1, round(seg["duration"] * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    keys = scene_camera(scene, seg, words)
    ss_cam = camera_ss(keys, ss)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
    last_key, last_bytes = None, None
    for f in range(n):
        t = f / FPS
        state, anim = frame_state(els, t, seg, words)
        cam, cam_moving = camera_at(keys, t)
        anim |= cam_moving
        key = None if anim else (cam, tuple(e.get("_id", id(e)) for e, _ in state))
        if key is not None and key == last_key:
            ff.stdin.write(last_bytes); continue
        b = draw_frame(state, t, ss_cam if cam else ss, cam).tobytes()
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
    ap.add_argument("--vertical", action="store_true", help="1080x1920 (9:16) Short; --check flags drawings in the subtitle band (SUB_BOX)")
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

    issues = []
    for seg in timing["segments"]:
        if seg["id"] not in scenes:
            issues.append(f"{seg['id']}: no scene in scenes.json")
            continue
        issues += check_scene(seg["id"], scenes[seg["id"]]["elements"], seg, words[seg["id"]],
                              scene_camera(scenes[seg["id"]], seg, words[seg["id"]]))

    if a.check:
        frames = ep / "work" / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for seg in timing["segments"]:
            if seg["id"] not in scenes or (a.only and seg["id"] not in a.only):
                continue
            t = seg["duration"] - 0.05
            im = scene_frame(scenes[seg["id"]], t, seg, words[seg["id"]], 1)
            im.save(frames / f"{seg['id']}-end.png")
            thumbs.append(im.resize(TH))
        if thumbs:
            cols = 4
            rows = (len(thumbs) + cols - 1) // cols
            for page in range(0, rows, 6):
                sheet = Image.new("RGB", (cols * TH[0], min(6, rows - page) * TH[1]), "white")
                for i, th in enumerate(thumbs[page * cols:(page + 6) * cols]):
                    sheet.paste(th, ((i % cols) * TH[0], (i // cols) * TH[1]))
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
        render_scene(ep, pid, scenes[pid]["elements"], seg, words[pid], a.ss, out, scenes[pid])
        done += 1
        print(f"rendered {pid} ({seg['duration']:.1f}s)", flush=True)
    log_event(ep, f"render_scenes: {done} scenes rendered")


if __name__ == "__main__":
    main()
