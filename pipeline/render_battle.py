#!/usr/bin/env python3
"""Render the colour history-battle scenes of an episode from scenes.json.

    python3 pipeline/render_battle.py EP --check            # layout check + contact sheets, no video
    python3 pipeline/render_battle.py EP --check --only p002 p009
    python3 pipeline/render_battle.py EP --still p009 5.5 --out /tmp/x.png
    pipeline/heavy.sh python3 pipeline/render_battle.py EP  # all clips, resumable
    ... --only p002 --force                                 # redo some clips

Reads EP/scenes.json and EP/work/timing.json (build_timing.py, final voice).
Writes EP/work/renders/scenes/{id}.mp4 exactly as assemble.py expects
(1920x1080, 30 fps, H.264, yuv420p). Without timing.json only --check and
--still work, on estimated timing (voice files if present, else word counts).

SCENE FORMAT
============
{"p001": {"shots": [SHOT, SHOT, ...]}, "p002": {...}}      one entry per paragraph id

SHOT   {"type": "map|stage|closeup|split|wall", "at": TIME, "labels": [...], "cam": ..., "light": ..., ...}
       The first shot starts with the clip; each later shot starts at its "at" and
       ends where the next one starts. "enter": "slide" or "fade" for a soft cut.

TIME   5.2             seconds after the voice starts
       "40%"           share of the speech
       "word:12"       after the 12th word
       "say:phrase"    when the phrase starts being spoken ("end:phrase" = when it ends)
       "+1.5"          seconds after the shot starts
       Any of these may carry an offset: "say:relief army-0.3", "word:12+0.5".
       A missing "at" means "there from the start of the shot".

labels [{"text", "x", "y", "size": 46, "bar": "blue|green|crimson|accent", "at", "until"},
        {"kind": "stamp", "x", "y", "second": "80,000", "size": 62, "rot": -8, "at"},
        {"kind": "count", "to": 250000, "x", "y", "size": 150, "dur": 1.6, "at"}]      "text" shows fixed words instead
       bar "accent" gives the orange plate for the key idea.
cam    [[x, y, zoom], [x, y, zoom]]  slow move over the whole shot, or
       {"keys": [{"v": [x, y, zoom]}, {"at": TIME, "v": [...]}, ...]}  (it arrives at each time)
light  "day|noon|overcast|morning|golden|dusk|night" or [{"v": "night"}, {"at": TIME, "v": "noon", "dur": 1.4}]
"still": true    quiet shot: no quick motion, and no reminder about missing beats.

ACTOR  {"id", "kind": outfit, "x", "y": ground line, "h": height px, "face": 1|-1, "pose", "expr", "look": [x, y],
        "at", "until", "enter": "none", "weapon", "shield", "item": "scroll|scroll_open|bowl|flask|pen", "back": true,
        "slope": true (stand on the set's hill), "horse": {"deco", "col", "empty_at"}, "sweat", "wind", "idle", "still", "z", "keys": [KEY]}
KEY    {"at": TIME, "pose", "d": .5, "expr", "look", "face", "x", "y", "gait": "walk|run", "dur", "backward", "weapon", "item", "shield"}
CROWD  {"kinds": "gauls|romans|workers|villagers|families" or [outfits], "x": [x0, x1], "y": [back, front], "h": [back, front], "rows", "cols",
        "cycle": "idle|shake|bang|taunt|cheer|still|dig|hammer|alert|walk|run" or a list, "expr", "face", "back", "weapon", "shield", "slope", "z", "seed",
        "grow": {"at", "until"} (rows fill up), "vanish": {"at", "until", "keep": rows}, "at", "until",
        "keys": [{"at", "dx", "dy", "gait", "dur", "spread", "cycle", "face", "expr", "backward"}]}
Outfits, poses and expressions: OUTFITS, POSES and EXPR in battle_art.py.

type "stage"  {"set", "actors", "crowds", "props"}
   sets: camp, gaul_hills, gergovia, crest, hillside, hillfoot, town, dig, hilltop, rampart, rampart_town, field, plain,
         lookout, northcamp, mid, overshoulder, stakes, rome, tent, cutaway
   props {"prop": "grain|table|lamp|chair|palisade|stakes|sword|ladder|cover|lily|dust|flame|glowwin|tent", "x", "y", ..., "at", "until", "keys"}
type "closeup" {"who", "bg": "crowds" or a set, "expr", "look": "left|right|front|up|down", "sweat": TIME, "close_in": seconds, "crowds",
         "keys": [{"at", "expr", "look", "punch"}]}
type "split"  {"left": stage, "right": stage, "left_lit": TIME, "right_lit": TIME}     each half shows its stage's x 480-1440
type "wall"   {"light": "dusk|night", "caesar", "look_both", "horn", "skip": seconds, "speed"}
type "map"    Town on the right, relief army's hill at the west, weak hill to the north. All parts optional:
   "mode": "normal|diagram|old", "inner"/"outer": true or {"at", "dur"} (wall draws itself; inner may have "round": true = once round, clockwise), "gap": {"angle", "width", "closes"},
   "town": {"at", "mood": "idle|cheer|sad|worried|angry" or [{"at", "v"}], "leader"}, "romans": true or {"at"}, "clear": [strip angles kept free], "alert", "west": {"at", "leaves", "mood"},
   "caesar": an ACTOR with "a": angle on the strip (0 east, 90 south, 180 west, 270 north) or x/y; keys may have "a" to run along the strip,
   "figures": [ACTOR] ("bright": true keeps one lit at night), "crowds": [CROWD], "camp": bool,
   "arrows": [{"path": name in PATHS or "pts", "color", "w", "at", "dur", "u", "until", "behind", "keys": [{"at", "u"}]}],
   "glow": [{"part": "town|inner|outer|strip|west|north", "color", "at", "until"}], "flash": [{"a", "ring", "r", "at", "until"}],
   "tokens": [{"a", "s", "at", "until", "keys": [{"at", "a"}]}], "signs": [{"x", "y", "at", "until"}], "links": [{"from", "to", "at", "snap"}],
   "chevrons": [{"ring", "at", "until"}], "weak": {"at", "until"}, "gaps_at"/"found_at" (mode old)
"""
from __future__ import annotations

import argparse
import copy
import re
import subprocess
import sys
import time
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import cairo
from PIL import Image, ImageDraw

import battle_art as A
import battle_scenes as S
from common import VIDEO, episode_dir, ffprobe_duration, load_json, load_script, save_json, voice_path

W, H, FPS = VIDEO["width"], VIDEO["height"], VIDEO["fps"]
SUB_BOX = (420, 880, 1500, 1010)          # where assemble.py burns subtitles
EDGE, FLOOR = 40, H - 140                 # labels stay inside these
TIME_KEYS = {"at", "until", "closes", "snap", "leaves", "gaps_at", "found_at", "open_at", "left_lit", "right_lit", "empty_at", "sweat", "rise"}
WORDS_PER_S = 2.79                        # measured on the channel voice
SLIDE = .7


# ------------------------------------------------------------------ timing
def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


@lru_cache(maxsize=None)
def word_clock(text):
    """Share of the speech at which each word starts (longer words and punctuation pauses take longer)."""
    pos, t = [], 0.0
    for w in text.split():
        pos.append(t)
        e = w.rstrip('"”')[-1:]
        t += len(_norm(w)) + (4.2 if e in ".?!:" else .9 if e in ",;" else 0)      # fitted to 47 recorded paragraphs
    t -= 4.2
    return [p / t for p in pos] + [1.0]


def resolve_time(v, seg, para, shot_start=0.0):
    """TIME to seconds from the start of the clip."""
    off, speech = seg["speech_start"] - seg["start"], seg["speech"]
    if isinstance(v, (int, float)):
        return off + v
    base, extra = re.fullmatch(r"(.*?)([+-]\d+(?:\.\d+)?)?", v.strip()).groups()
    extra = float(extra or 0)
    if not base:
        return shot_start + extra
    if base.endswith("%"):
        return off + speech * float(base[:-1]) / 100 + extra
    if base.startswith("word:"):
        n = len(para["tts_text"].split())
        return off + speech * min(int(base[5:]), n) / n + extra
    if base.startswith(("say:", "end:")):
        ws = [_norm(w) for w in para["text"].split()]
        q = [_norm(w) for w in base[4:].split()]
        for i in range(len(ws) - len(q) + 1):
            if ws[i:i + len(q)] == q:
                return off + speech * word_clock(para["text"])[i + (len(q) if base[0] == "e" else 0)] + extra
        raise ValueError(f"{para['id']}: phrase not in text: {base!r}")
    raise ValueError(f"{para['id']}: cannot read time {v!r}")


def _resolve(o, seg, para, t0):
    """Copy of a shot with every time in seconds from the shot's start, keys in order."""
    if isinstance(o, dict):
        d = {k: (resolve_time(v, seg, para, t0) - t0 if k in TIME_KEYS and isinstance(v, (int, float, str)) and not isinstance(v, bool) else _resolve(v, seg, para, t0)) for k, v in o.items()}
        if isinstance(d.get("keys"), list):
            d["keys"].sort(key=lambda k: k.get("at", -99))
        return d
    if isinstance(o, list):
        return [_resolve(v, seg, para, t0) for v in o]
    return o


def build_shots(scene, seg, para):
    """[(start, duration, shot)] for one paragraph."""
    starts = [0.0] + [resolve_time(s["at"], seg, para) for s in scene["shots"][1:]]
    ends = starts[1:] + [seg["duration"]]
    res = []
    for s, a, b in zip(scene["shots"], starts, ends):
        if b <= a:
            raise ValueError(f"{para['id']}: shot at {a:.1f}s ends before it starts")
        res.append((a, b - a, _resolve({k: copy.deepcopy(v) for k, v in s.items() if k != "at"}, seg, para, a)))
    return res


def estimate_timing(ep, script):
    """Stand-in for timing.json while the voice is not approved yet."""
    t, segs, real = .5, [], 0
    for i, p in enumerate(script["paragraphs"]):
        f = voice_path(ep, p["id"])
        if f.exists():
            speech, real = ffprobe_duration(f), real + 1
        else:
            speech = len(p["tts_text"].split()) / WORDS_PER_S
        start = t if i else 0.0
        end = t + speech + p["pause_after"]
        segs.append({"id": p["id"], "start": start, "speech_start": t, "speech": speech, "end": end, "duration": end - start})
        t = end
    print(f"timing.json missing: estimated timing ({real} of {len(segs)} from voice files), total {t:.0f} s", file=sys.stderr)
    return {"total": t, "segments": segs}


# ------------------------------------------------------------------ frames
def draw_frame(cv, shots, t):
    c = cv.ctx
    i = max(j for j, s in enumerate(shots) if t >= s[0] or j == 0)
    a, dur, shot = shots[i]
    u = (t - a) / SLIDE
    if i and shot.get("enter") and u < 1:
        pa, pd, prev = shots[i - 1]
        if shot["enter"] == "slide":
            e = A.ease(u)
            for q, (sa, sd, sh) in ((-e, (pa, pd, prev)), (1 - e, (a, dur, shot))):
                c.save(); c.rectangle(q * W, 0, W, H); c.clip(); c.translate(q * W, 0); S.draw_shot(cv, sh, t - sa, sd); c.restore()
        else:
            S.draw_shot(cv, prev, t - pa, pd)
            c.push_group(); S.draw_shot(cv, shot, t - a, dur); c.pop_group_to_source(); c.paint_with_alpha(A.ease(u))
    else:
        S.draw_shot(cv, shot, t - a, dur)


def frame_image(shots, t):
    cv = A.Canvas(W, H, 1)
    draw_frame(cv, shots, t)
    return cv.image().convert("RGB")


_JOB = None


def _frame_bytes(f):
    return frame_image(_JOB, f / FPS).tobytes()


def render_clip(job, pool=None):
    """Render one clip to a temporary name, then move it in place (safe to interrupt)."""
    pid, shots, n, out = job
    t0 = time.time()
    tmp = Path(out).with_suffix(".part.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-threads", "4", str(tmp)], stdin=subprocess.PIPE)
    frames = pool.imap(_frame_bytes, range(n), chunksize=4) if pool else (frame_image(shots, f / FPS).tobytes() for f in range(n))
    for b in frames:
        ff.stdin.write(b)
    ff.stdin.close()
    if ff.wait() != 0:
        raise RuntimeError(f"ffmpeg failed on {pid}")
    tmp.replace(out)
    return pid, n / FPS, time.time() - t0


# ------------------------------------------------------------------ layout check
def _hit(a, b, pad=0):
    return a[0] < b[2] - pad and b[0] < a[2] - pad and a[1] < b[3] - pad and b[1] < a[3] - pad


def check_frame(shots, t):
    """Draw one frame with the box log on; return (image, problems)."""
    A.LOG = []
    im = frame_image(shots, t)
    log, A.LOG = A.LOG, None
    tags = [(n, b) for ty, n, *b in log if ty in ("label", "stamp")]
    faces = [(ty, n, b) for ty, n, *b in log if ty in ("face", "crowdface")]
    bad = []
    for i, (n, b) in enumerate(tags):
        if b[0] < EDGE or b[2] > W - EDGE or b[1] < 24:
            bad.append(f"'{n}' runs off the edge ({b[0]:.0f}-{b[2]:.0f}, top {b[1]:.0f})")
        if _hit(b, SUB_BOX) or b[3] > FLOOR:
            bad.append(f"'{n}' is in the subtitle area (bottom {b[3]:.0f})")
        for m, q in tags[i + 1:]:
            if _hit(b, q, 2):
                bad.append(f"'{n}' overlaps '{m}'")
        for ty, m, q in faces:
            if q[3] - q[1] >= (24 if m in ("caesar", "vercingetorix", "labienus", "antony") else 44) and _hit(b, q, 3):
                bad.append(f"'{n}' covers the face of {m}")
    for ty, m, q in faces:
        if m in ("caesar", "vercingetorix", "labienus") and q[3] - q[1] > 40:
            if 0 < q[2] < W and (q[0] < 0 or q[2] > W):
                bad.append(f"face of {m} is cut by the edge (ok while walking in or out)")
            if q[3] < 1200 and q[1] > SUB_BOX[1] - 20 and 0 < q[0] < W:
                bad.append(f"face of {m} is in the subtitle area")
    return im, bad


def event_times(shot):
    res = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k in TIME_KEYS and isinstance(v, (int, float)):
                    res.append(v)
                else:
                    walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(shot)
    return sorted(res)


def check_scene(job):
    pid, shots, n, para = job
    issues, notes, pics = [], [], []
    have = {l.get("text", "CAESAR SAYS" if l.get("kind") == "stamp" else "") for _, _, s in shots for l in s.get("labels", ())}
    have |= {f"CAESAR SAYS {l['second']}" for _, _, s in shots for l in s.get("labels", ()) if l.get("second")}
    have |= {f"{l['to']:,}" for _, _, s in shots for l in s.get("labels", ()) if "to" in l}
    for want in re.findall(r'"([^"]+)"', para["visual"]):
        if want == want.upper() and want not in have:
            issues.append(f"{pid}: label from the Visual note is missing: {want}")
    for i, (a, dur, s) in enumerate(shots):
        ev = [e for e in event_times(s) if -.01 < e < dur]
        last = a
        for e in ev + [dur]:
            if a + e - last > 8 and not s.get("still"):
                notes.append(f"{pid} shot {i + 1}: nothing new between {last:.1f}s and {a + e:.1f}s")
            last = max(last, a + e)
        grid = {round(a + .05, 2), round(a + dur - .07, 2)} | {round(a + e + .55, 2) for e in ev if e + .6 < dur} | {round(a + k * 1.1, 2) for k in range(int(dur / 1.1) + 1) if k * 1.1 < dur - .1}
        seen = set()
        for t in sorted(grid):
            _, bad = check_frame(shots, t)
            for b in bad:
                key = re.sub(r"\(.*\)", "", b)
                if key not in seen:
                    seen.add(key)
                    (notes if "ok while" in b else issues).append(f"{pid} at {t:.1f}s: {b}")
        k = max(2, min(4, round(dur / 3.2)))
        for j in range(k):
            t = a + dur * (j + .5) / k if j < k - 1 else a + dur - .1
            pics.append((t, i + 1, frame_image(shots, t).resize((640, 360), Image.LANCZOS)))
    return pid, issues, notes, pics


def contact_sheets(res, folder):
    """Rows of 3 thumbnails, about 12 per sheet, one paragraph after another."""
    cells = [(f"{pid}  shot {s}  {t:.1f}s", im) for pid, _, _, pics in res for t, s, im in pics]
    for f in folder.glob("contact-sheet-*.png"):
        f.unlink()
    paths = []
    for k in range(0, len(cells), 12):
        sub = cells[k:k + 12]
        sheet = Image.new("RGB", (3 * 650 + 10, ((len(sub) + 2) // 3) * 392 + 10), "#26222C")
        d = ImageDraw.Draw(sheet)
        for i, (cap, im) in enumerate(sub):
            x, y = 10 + i % 3 * 650, 10 + i // 3 * 392
            sheet.paste(im, (x, y)); d.text((x + 4, y + 363), cap, fill="white", font_size=17)
        p = folder / f"contact-sheet-{k // 12 + 1:02d}.png"
        sheet.save(p); paths.append(str(p))
    return paths


# ------------------------------------------------------------------ command line
def main():
    ap = argparse.ArgumentParser(description="Render colour battle scenes (format: see the top of this file).")
    ap.add_argument("episode")
    ap.add_argument("--check", action="store_true", help="only check layout and write contact sheets")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--still", nargs=2, metavar=("ID", "SECONDS"))
    ap.add_argument("--out", help="output file for --still")
    a = ap.parse_args()
    ep = episode_dir(a.episode)
    script = load_script(ep)
    timing = load_json(ep / "work" / "timing.json")
    if not timing:
        if not (a.check or a.still):
            sys.exit("work/timing.json missing - build it from the FINAL voice first (build_timing.py)")
        timing = estimate_timing(ep, script)
    scenes = load_json(ep / "scenes.json")
    if not scenes:
        sys.exit("scenes.json missing")
    segs = {s["id"]: s for s in timing["segments"]}
    jobs, missing = [], []
    for p in script["paragraphs"]:
        pid = p["id"]
        if a.only and pid not in a.only or a.still and pid != a.still[0]:
            continue
        if pid not in scenes:
            missing.append(pid); continue
        jobs.append((pid, build_shots(scenes[pid], segs[pid], p), round(segs[pid]["end"] * FPS) - round(segs[pid]["start"] * FPS), p))      # cumulative rounding: no drift against the voice
    if a.still:
        im = frame_image(jobs[0][1], float(a.still[1])); out = a.out or "still.png"; im.save(out); print(out)
        return
    if missing:
        print("no scene for:", " ".join(missing))

    if a.check:
        folder = ep / "work" / "frames"
        if a.only:
            folder = folder / "partial"
        folder.mkdir(parents=True, exist_ok=True)
        with Pool(a.workers) as pool:
            res = pool.map(check_scene, jobs, chunksize=1)
        issues = [i for r in res for i in r[1]] + [f"{m}: no scene" for m in missing]
        notes = [i for r in res for i in r[2]]
        paths = contact_sheets(res, folder)
        save_json(folder / "layout-issues.json", {"issues": issues, "notes": notes})
        for i in issues:
            print("ISSUE", i)
        for i in notes:
            print("note ", i)
        print(f"{len(jobs)} scenes, {len(issues)} issues, {len(notes)} notes; {len(paths)} contact sheets in {folder}")
        sys.exit(1 if issues else 0)
    if missing and not a.only:
        sys.exit("not rendering: scenes.json is incomplete")

    out = ep / "work" / "renders" / "scenes"
    out.mkdir(parents=True, exist_ok=True)
    todo = []
    for pid, shots, n, _ in jobs:
        f = out / f"{pid}.mp4"
        if not a.force and f.exists() and abs(ffprobe_duration(f) - n / FPS) < .02:
            print(f"{pid}: done already"); continue
        todo.append((pid, shots, n, str(f)))
    t0 = time.time()
    if len(todo) >= a.workers:               # one clip per core, longest first
        todo.sort(key=lambda j: -j[2])
        with Pool(a.workers) as pool:
            for i, (pid, sec, took) in enumerate(pool.imap_unordered(render_clip, todo), 1):
                print(f"[{i}/{len(todo)}] {pid}: {sec:.1f}s of video in {took:.0f}s", flush=True)
    else:                                    # few clips: share the frames between cores
        global _JOB
        for job in todo:
            _JOB = job[1]
            with Pool(a.workers) as pool:
                pid, sec, took = render_clip(job, pool)
            print(f"{pid}: {sec:.1f}s of video in {took:.0f}s", flush=True)
    print(f"rendered {len(todo)} clips in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
