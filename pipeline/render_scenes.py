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

Optional scene keys next to "elements" (dark, full-colour look): "background"
(colour, or [top, bottom] gradient), "ink", "camera", "fade_in", "fade_out".
All element types and keys: .claude/skills/stickman-visuals/SKILL.md.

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

from common import VIDEO, episode_dir, load_json, load_script, log_event, save_json
from stickman import H, W, Canvas, animating, draw_element, figure_box, moved, rgb, span, text_bbox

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


def prepare(scene, seg, words):
    """Copy of the scene with every time resolved to seconds from the segment start."""
    def at(v, default):
        return default if v is None else resolve_time(v, seg, words)

    els = []
    for src in scene["elements"]:
        el = {**src, "_on": resolve_time(src.get("at"), seg, words),
              "_off": at(src.get("until"), float("inf"))}
        if src.get("move"):
            pos = list(anchor(src))
            el["move"] = []
            for m in src["move"] if isinstance(src["move"], list) else [src["move"]]:
                by = m["by"] if "by" in m else [m["to"][0] - pos[0], m["to"][1] - pos[1]]
                pos = [pos[0] + by[0], pos[1] + by[1]]
                el["move"].append({**m, "by": by, "start": at(m.get("start"), el["_on"]),
                                   "end": at(m.get("end"), seg["duration"])})
        if src["type"] == "water":
            el["start"], el["end"] = at(src.get("start"), el["_on"]), at(src.get("end"), seg["duration"])
        if isinstance(src.get("mood"), list):  # [["smile", 0], ["worried", "40%"]]: one copy per face
            faces = [(m, max(at(when, 0.0), el["_on"])) for m, when in src["mood"]]
            ends = [when for _, when in faces[1:]] + [el["_off"]]
            els += [{**el, "mood": m, "_on": el["_on"] if i == 0 else when, "_off": min(end, el["_off"]), "_born": el["_on"]}
                    for i, ((m, when), end) in enumerate(zip(faces, ends))]
            continue
        els.append(el)
    out = {**scene, "elements": els, "duration": seg["duration"]}
    if scene.get("camera"):
        c = scene["camera"]
        out["camera"] = {"from": [W / 2, H / 2, 1], "to": [W / 2, H / 2, 1], **c,
                         "start": at(c.get("start"), 0.0), "end": at(c.get("end"), seg["duration"])}
    return out


def anchor(el):
    """The point that `move: {"to": ...}` brings to its target."""
    if "x" in el:
        return el["x"], el["y"]
    return tuple(el["xy"][:2]) if "xy" in el else tuple((el.get("points") or [el.get("from")])[0])


def camera_view(scene, t):
    """Visible part of the canvas (x0, y0, x1, y1), or None without a camera."""
    c = scene.get("camera")
    if not c:
        return None
    k = span(t, c["start"], c["end"])
    if c.get("ease"):
        k = k * k * (3 - 2 * k)
    cx, cy, z = (a + (b - a) * k for a, b in zip(c["from"], c["to"]))
    vw, vh = W / max(1, z), H / max(1, z)
    x0, y0 = min(max(cx - vw / 2, 0), W - vw), min(max(cy - vh / 2, 0), H - vh)
    return x0, y0, x0 + vw, y0 + vh


def screen_bbox(scene, el, t):
    """Where the element is in the frame at time t, after its own movement and the camera."""
    bb = element_bbox(moved(el, t))
    return bb if bb is None or el.get("hud") else through_camera(scene, bb, t)


def through_camera(scene, bb, t):
    view = camera_view(scene, t)
    if view is None:
        return bb
    z = W / (view[2] - view[0])
    return tuple((v - view[i % 2]) * z for i, v in enumerate(bb))


def element_bbox(el):
    t = el["type"]
    if t in ("text", "label"):
        return text_bbox(el["text"], el["x"], el["y"], el.get("size", 64 if t == "text" else 44))
    if t == "box":
        return tuple(el["xy"])
    if t == "stickman":
        h = el.get("h", 320)
        if el.get("pose") == "lie":
            if el.get("head", 1) > 1 or el.get("hood"):
                r = h * 0.1 * el.get("head", 1) * (1.35 if el.get("hood") else 1)
                return (el["x"] - h * 0.5 - r, el["y"] - max(2.1 * r, h * 0.25), el["x"] + h * 0.5 + r, el["y"])
            return (el["x"] - h * 0.5, el["y"] - h * 0.25, el["x"] + h * 0.5, el["y"])
        return figure_box(el)
    if t == "spark":
        r = el.get("r", 40)
        return (el["x"] - r, el["y"] - r, el["x"] + r, el["y"] + r)
    if t == "circle":
        return (el["x"] - el["r"], el["y"] - el["r"], el["x"] + el["r"], el["y"] + el["r"])
    if t == "steam":
        w, h = el.get("w", 60), el.get("h", 160)
        return (el["x"] - w / 2, el["y"] - h, el["x"] + w / 2, el["y"])
    return None  # polygons, glow, weather and water are scenery: text may sit on them


def flow_boxes(el):
    """One box per straight run of pipe (a single box would cover the whole loop)."""
    r = el.get("width", 16) / 2
    return [(min(a[0], b[0]) - r, min(a[1], b[1]) - r, max(a[0], b[0]) + r, max(a[1], b[1]) + r)
            for a, b in zip(el["points"], el["points"][1:])]


def overlap(a, b, pad=12):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])


def check_scene(pid, scene, seg, words):
    sc = prepare(scene, seg, words)
    dur = seg["duration"]
    issues, timed, flows = [], [], []
    # moving scenes are checked every half second, still ones once
    dynamic = bool(sc.get("camera")) or any(el.get("move") for el in sc["elements"])
    steps = [i * 0.5 for i in range(int(dur * 2) + 1)] + [dur] if dynamic else [0.0]
    for el in sc["elements"]:
        a0, a1 = el["_on"], min(el["_off"], dur) if "until" not in el else el["_off"]
        if el["type"] == "flow":
            flows.append((el, a0, a1))
            if any(overlap(through_camera(sc, b, t), SUB_BOX, pad=0) for t in steps for b in flow_boxes(moved(el, t))):
                issues.append(f"{pid}: flow line runs through the subtitle area")
            continue
        if element_bbox(el) is None:
            continue
        times = [t for t in steps if a0 <= t <= a1] or [a0] if dynamic else steps
        boxes = {t: screen_bbox(sc, el, t) for t in times}
        timed.append((el, boxes, a0, a1))
        name = f"{pid}: {el['type']} {el.get('text', '')!r}"
        scenery = el["type"] == "steam"
        for t, bb in boxes.items():
            when = f" at {t:.1f}s" if dynamic else ""
            if (bb[0] < 40 or bb[1] < 40 or bb[2] > W - 40 or bb[3] > H - 40) and not (scenery or el.get("allow_edge")):
                issues.append(f"{name} touches the frame edge {tuple(round(v) for v in bb)}{when}")
                break
            if overlap(bb, SUB_BOX, pad=0) and not scenery:
                issues.append(f"{name} reaches into the subtitle area {tuple(round(v) for v in bb)}{when}")
                break
        if a0 >= dur:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} appears after the scene ends")
    for (e1, bb1, s1, t1), (e2, bb2, s2, t2) in itertools.combinations(timed, 2):
        if s1 >= t2 or s2 >= t1:
            continue  # never on screen together
        if any(clash(e1, bb1[t], e2, bb2[t]) for t in bb1.keys() & bb2.keys()):
            issues.append(f"{pid}: overlap {e1['type']} {e1.get('text', e1.get('label', ''))!r} x "
                          f"{e2['type']} {e2.get('text', e2.get('label', ''))!r}")
    for flow, f0, f1 in flows:
        for el, boxes, a0, a1 in timed:
            if (el["type"] in ("text", "label") and a0 < f1 and f0 < a1
                    and not (el.get("allow_overlap") or flow.get("allow_overlap"))
                    and any(overlap(element_bbox(el), b) for b in flow_boxes(flow))):
                issues.append(f"{pid}: flow line crosses {el['type']} {el['text']!r}")
    if "background" in scene:
        issues += check_contrast(pid, sc)
    return issues


def clash(e1, b1, e2, b2):
    texty = {"text", "label", "box"}
    if not ((e1["type"] in texty or e2["type"] in texty) and overlap(b1, b2)):
        return False
    if {e1["type"], e2["type"]} == {"box"} or e1.get("allow_overlap") or e2.get("allow_overlap"):
        return False
    if e1["type"] == "box" and e2["type"] != "box" and inside(b2, b1):
        return False
    if e2["type"] == "box" and e1["type"] != "box" and inside(b1, b2):
        return False
    return True


def check_contrast(pid, sc):
    """Text and stickmen must stand out from whatever colour is drawn behind them."""
    def lum(c):
        r, g, b = ((v / 255 / 12.92 if v <= 10 else ((v / 255 + 0.055) / 1.055) ** 2.4) for v in c)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    issues = []
    for i, el in enumerate(sc["elements"]):
        if el["type"] not in ("text", "label", "stickman"):
            continue
        t = max(0.0, min(el["_on"] + 0.6, sc["duration"] - 0.05))
        x0, y0, x1, y1 = (int(v) for v in element_bbox(moved(el, t)))
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 <= x0 or y1 <= y0:
            continue
        behind = {**sc, "camera": None, "fade_in": 0, "fade_out": 0, "elements": sc["elements"][:i]}
        im = draw_frame(behind, frame_state(behind, t)[0], t, 1)
        back = im.crop((x0, y0, x1, y1)).resize((1, 1), Image.BOX).getpixel((0, 0))
        ink = Canvas(1, sc["background"], sc.get("ink"), img=im).color(el.get("color"))
        a, b = sorted((lum(rgb(ink)), lum(back)), reverse=True)
        ratio = (a + 0.05) / (b + 0.05)
        if ratio < 3:
            issues.append(f"{pid}: {el['type']} {el.get('text', '')!r} is hard to see: {ink} on about "
                          f"{'#%02x%02x%02x' % back} (contrast {ratio:.1f}, need 3)")
    return issues


def inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]


def frame_state(sc, t):
    """Visible elements with their draw-in progress, and whether the next frame differs."""
    state = []
    anim = bool(sc.get("camera")) and sc["camera"]["start"] <= t <= sc["camera"]["end"] + 0.1
    anim |= fade_level(sc, t) < 1
    for el in sc["elements"]:
        if t < el["_on"] or t >= el["_off"]:
            continue
        p = min(1.0, (t - el.get("_born", el["_on"])) / (el.get("dur", 0.5) or 1e-6))
        anim |= animating(el, p, t)
        state.append((el, p))
    return state, anim


def fade_level(sc, t):
    fi, fo = sc.get("fade_in", 0), sc.get("fade_out", 0)
    return min(1.0, t / fi if fi else 1.0, max(0.0, sc["duration"] - 1 / FPS - t) / fo if fo else 1.0)


def draw_frame(sc, state, t, ss, cache=None) -> Image.Image:
    """`cache` (a dict kept per scene) holds the finished picture of the still elements at the back."""
    world = [(el, p) for el, p in state if not el.get("hud")]
    n = 0
    while n < len(world) and not animating(world[n][0], world[n][1], t):
        n += 1
    key = tuple(id(el) for el, _ in world[:n]), tuple(bool(el.get("move")) and t > el["move"][0]["start"]
                                                      for el, _ in world[:n])
    bg, ink = sc.get("background"), sc.get("ink")
    if cache is not None and cache.get("key") == key:
        cv = Canvas(ss, bg, ink, img=cache["img"].copy())
    else:
        cv = Canvas(ss, bg, ink)
        for el, p in world[:n]:
            draw_element(cv, el, p, t)
        if cache is not None:
            cache.update(key=key, img=cv.img.copy())
    for el, p in world[n:]:
        draw_element(cv, el, p, t)
    hud = [(el, p) for el, p in state if el.get("hud")]
    view = camera_view(sc, t)
    if hud and not view:
        for el, p in hud:
            draw_element(cv, el, p, t)
    im = cv.finish(view)
    if hud and view:  # drawn after the camera, so it stays put
        top = Canvas(ss, bg, ink, img=im.resize((W * ss, H * ss), Image.NEAREST))
        for el, p in hud:
            draw_element(top, el, p, t)
        im = top.img.reduce(ss) if ss > 1 else top.img
    k = fade_level(sc, t)
    return im if k >= 1 else Image.blend(Image.new("RGB", im.size, "black"), im, k)


def render_scene(ep, pid, scene, seg, words, ss, out):
    sc = prepare(scene, seg, words)
    n = max(1, round(seg["duration"] * FPS))
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", str(out)], stdin=subprocess.PIPE)
    last_key, last_bytes, cache = None, None, {}
    for f in range(n):
        t = f / FPS
        state, anim = frame_state(sc, t)
        key = None if anim else tuple(id(e) for e, _ in state)
        if key is not None and key == last_key:
            ff.stdin.write(last_bytes); continue
        b = draw_frame(sc, state, t, ss, cache).tobytes()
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

    issues = []
    for seg in timing["segments"]:
        if seg["id"] not in scenes:
            issues.append(f"{seg['id']}: no scene in scenes.json")
            continue
        issues += check_scene(seg["id"], scenes[seg["id"]], seg, words[seg["id"]])

    if a.check:
        frames = ep / "work" / "frames"
        frames.mkdir(parents=True, exist_ok=True)
        thumbs = []
        for seg in timing["segments"]:
            if seg["id"] not in scenes or (a.only and seg["id"] not in a.only):
                continue
            sc = prepare(scenes[seg["id"]], seg, words[seg["id"]])
            t = seg["duration"] - 0.05 - sc.get("fade_out", 0)
            im = draw_frame(sc, frame_state(sc, t)[0], t, 1)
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
    done = 0
    for seg in timing["segments"]:
        pid = seg["id"]
        if a.only and pid not in a.only:
            continue
        out = out_dir / f"{pid}.mp4"
        if out.exists() and not a.force:
            continue
        render_scene(ep, pid, scenes[pid], seg, words[pid], a.ss, out)
        done += 1
        print(f"rendered {pid} ({seg['duration']:.1f}s)", flush=True)
    log_event(ep, f"render_scenes: {done} scenes rendered")


if __name__ == "__main__":
    main()
