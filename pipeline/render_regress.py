#!/usr/bin/env python3
"""Renderer regression check: render the same frames with an older pipeline (a git ref) and with the
current working tree, and diff them pixel by pixel.

Sources (default: all):
  - every scene in channel/library/scene-templates/*.json (rendered 1080x1920)
  - every episode that still has scenes.json (episodes/*/scenes.json); timing from timing.json
    (episode root or work/) when present, else a synthetic plan (words / 2.8 per line + pause_after).
    Image files that no longer exist (deleted at cleanup) are replaced by the same placeholder on
    both sides, so photo frames/credits are still compared.
Frames per scene: 0.1 s, every element's "fully drawn" time (at + dur + 0.05), the middle and the end
(max --per-scene, default 10).

    pipeline/heavy.sh python3 pipeline/render_regress.py                    # HEAD vs working tree
    pipeline/heavy.sh python3 pipeline/render_regress.py --ref 1a2b3c4 --templates
    pipeline/heavy.sh python3 pipeline/render_regress.py --episodes ep08 ep09 --ss 1

Exit 0 = every frame identical; 1 = some frames differ (listed with the changed-pixel box; side-by-side
PNGs "old | new | diff" in --out). Read-only for episodes/ and channel/. HEAVY: run through heavy.sh.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
TEMPLATES = REPO / "channel" / "library" / "scene-templates"
EPISODES = REPO / "episodes"
WPS = 2.8


# ---------- job list (pure json, built once and given to both sides)
def _words(text):
    return len(str(text).split())


def _synthetic_timing(paras):
    segs, t = [], 0.5
    for i, p in enumerate(paras):
        speech = round(max(1.0, _words(p.get("tts_text", p.get("text", ""))) / WPS), 3)
        start = t if i else 0.0
        end = t + speech + float(p.get("pause_after", 0.35))
        segs.append({"id": p["id"], "start": round(start, 3), "speech_start": round(t, 3), "speech": speech,
                     "end": round(end, 3), "duration": round(end - start, 3)})
        t = end
    return segs


def _frame_times(scene, seg, per_scene):
    off = seg["speech_start"] - seg["start"]
    times = {0.1, seg["duration"] / 2, seg["duration"] - 0.05}
    for el in scene.get("elements", []):
        at = el.get("at", 0)
        if isinstance(at, (int, float)):
            times.add(off + at + float(el.get("dur", 0.5)) + 0.05)
        elif isinstance(at, str) and at.endswith("%"):
            times.add(off + seg["speech"] * float(at[:-1]) / 100 + float(el.get("dur", 0.5)) + 0.05)
    times = sorted(round(min(max(0.0, x), seg["duration"] - 0.05), 3) for x in times)
    if len(times) > per_scene:  # keep first, last and an even spread
        step = (len(times) - 1) / (per_scene - 1)
        times = [times[round(i * step)] for i in range(per_scene)]
    return sorted(set(times))


def build_jobs(a, placeholder):
    jobs, missing = [], set()

    def fix_paths(scene):
        scene = json.loads(json.dumps(scene))
        for el in scene.get("elements", []):
            if el.get("path") and not (REPO / el["path"]).exists():
                missing.add(el["path"]); el["path"] = str(placeholder)
        return scene

    if a.templates or not a.episodes:
        seg = {"id": "t", "start": 0.0, "speech_start": 0.0, "speech": 6.0, "end": 6.5, "duration": 6.5}
        for f in sorted(TEMPLATES.glob("*.json")):
            for name, scene in json.loads(f.read_text()).items():
                if not isinstance(scene, dict) or "elements" not in scene:
                    continue
                for t in _frame_times(scene, seg, a.per_scene):
                    jobs.append({"key": f"tpl/{f.stem}/{name}@{t:.2f}", "size": "1080x1920", "scene": fix_paths(scene),
                                 "seg": seg, "words": 20, "t": t})
    if a.episodes or not a.templates:
        for ep in sorted(EPISODES.glob("ep*")):
            if a.episodes and not any(ep.name.startswith(e) for e in a.episodes):
                continue
            if not (ep / "scenes.json").exists() or not (ep / "script.json").exists():
                continue
            scenes, script = json.loads((ep / "scenes.json").read_text()), json.loads((ep / "script.json").read_text())
            st = json.loads((ep / "state.json").read_text()) if (ep / "state.json").exists() else {}
            topic_v = any(w in st.get("topic", "").lower() for w in ("vertical", "short"))
            vertical = st.get("vertical", topic_v)
            tj = next((json.loads(p.read_text()) for p in (ep / "timing.json", ep / "work" / "timing.json") if p.exists()),
                      None)
            segs = tj["segments"] if tj else _synthetic_timing(script["paragraphs"])
            words = {p["id"]: _words(p["tts_text"]) for p in script["paragraphs"]}
            for seg in segs:
                scene = scenes.get(seg["id"])
                if not isinstance(scene, dict) or "elements" not in scene:
                    continue
                for t in _frame_times(scene, seg, a.per_scene):
                    jobs.append({"key": f"{ep.name[:4]}/{seg['id']}@{t:.2f}", "size": "1080x1920" if vertical else "1920x1080",
                                 "scene": fix_paths(scene), "seg": seg, "words": words.get(seg["id"], 20), "t": t})
    return jobs, sorted(missing)


# ---------- worker: runs inside one pipeline copy, one frame size per process
def worker(pipe_dir, jobs_file, out_dir, ss):
    jobs = json.loads(Path(jobs_file).read_text())
    sys.path.insert(0, pipe_dir)
    import render_scenes as rs  # noqa: E402 (YT_VIDEO_SIZE is set by the parent)
    res = {}
    for j in jobs:
        try:
            im = rs.scene_frame(j["scene"], j["t"], j["seg"], j["words"], ss).convert("RGB")
        except Exception as e:  # noqa: BLE001 - report, keep going
            res[j["key"]] = {"error": f"{type(e).__name__}: {e}"}
            continue
        png = Path(out_dir) / (hashlib.md5(j["key"].encode()).hexdigest() + ".png")
        im.save(png, compress_level=1)
        res[j["key"]] = {"md5": hashlib.md5(im.tobytes()).hexdigest(), "png": str(png)}
    print(json.dumps(res))


def run_side(pipe_dir, jobs, out_dir, ss):
    out_dir.mkdir(parents=True, exist_ok=True)
    res = {}
    for size in sorted({j["size"] for j in jobs}):
        jf = out_dir / f"jobs-{size}.json"
        jf.write_text(json.dumps([j for j in jobs if j["size"] == size]))
        env = dict(os.environ, YT_VIDEO_SIZE=size, PYTHONDONTWRITEBYTECODE="1")
        p = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--worker", str(pipe_dir), str(jf), str(out_dir),
                            "--ss", str(ss)], cwd=REPO, env=env, capture_output=True, text=True)
        if p.returncode != 0:
            sys.exit(f"worker failed ({pipe_dir}, {size}):\n{p.stderr[-2000:]}")
        res.update(json.loads(p.stdout.strip().splitlines()[-1]))
    return res


def export_ref(ref, dest):
    data = subprocess.run(["git", "-C", str(REPO), "archive", ref, "pipeline"], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tf:
        tf.extractall(dest, filter="data") if sys.version_info >= (3, 12) else tf.extractall(dest)
    return Path(dest) / "pipeline"


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--worker":
        ss = int(sys.argv[sys.argv.index("--ss") + 1]) if "--ss" in sys.argv else 2
        return worker(sys.argv[2], sys.argv[3], sys.argv[4], ss)
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--ref", default="HEAD", help="git ref of the OLD pipeline (default HEAD = last commit)")
    ap.add_argument("--templates", action="store_true", help="only channel/library/scene-templates")
    ap.add_argument("--episodes", nargs="*", help="only these episodes (prefixes, e.g. ep08 ep09)")
    ap.add_argument("--ss", type=int, default=2, help="supersampling (2 = as rendered; 1 = fast)")
    ap.add_argument("--per-scene", type=int, default=10)
    ap.add_argument("--out", help="folder for frames + report (default: a new temp folder)")
    ap.add_argument("--keep", action="store_true", help="keep identical frames too (default: only differing ones)")
    a = ap.parse_args()

    out = Path(a.out) if a.out else Path(tempfile.mkdtemp(prefix="render-regress-"))
    out.mkdir(parents=True, exist_ok=True)
    from PIL import Image, ImageChops, ImageDraw  # parent only
    placeholder = out / "placeholder.png"
    ph = Image.new("RGB", (1600, 1200), "#7A8FA6")
    d = ImageDraw.Draw(ph)
    for i in range(0, 1600, 100):
        d.line([(i, 0), (i, 1200)], fill="#56657A", width=6)
    for i in range(0, 1200, 100):
        d.line([(0, i), (1600, i)], fill="#56657A", width=6)
    d.ellipse([500, 300, 1100, 900], fill="#C9B27C")
    ph.save(placeholder)

    jobs, missing = build_jobs(a, placeholder)
    if not jobs:
        sys.exit("no frames to compare")
    print(f"[regress] {len(jobs)} frames; old = {a.ref}, new = working tree; ss {a.ss}; out {out}", flush=True)
    if missing:
        print(f"[regress] {len(missing)} missing image files replaced by a placeholder (both sides)", flush=True)
    with tempfile.TemporaryDirectory() as td:
        old_pipe = export_ref(a.ref, td)
        old = run_side(old_pipe, jobs, out / "old", a.ss)
    new = run_side(REPO / "pipeline", jobs, out / "new", a.ss)

    report, same = [], 0
    (out / "diff").mkdir(exist_ok=True)
    for j in jobs:
        k = j["key"]
        o, n = old.get(k, {}), new.get(k, {})
        if "error" in o or "error" in n:
            report.append({"key": k, "status": "error", "old": o.get("error"), "new": n.get("error")})
            continue
        if o["md5"] == n["md5"]:
            same += 1
            if not a.keep:
                Path(o["png"]).unlink(missing_ok=True); Path(n["png"]).unlink(missing_ok=True)
            continue
        io_, in_ = Image.open(o["png"]).convert("RGB"), Image.open(n["png"]).convert("RGB")
        dif = ImageChops.difference(io_, in_).convert("L").point(lambda v: 255 if v > 0 else 0)
        box, npx = dif.getbbox(), sum(dif.histogram()[255:])
        side = Image.new("RGB", (io_.width * 3, io_.height), "white")
        side.paste(io_, (0, 0)); side.paste(in_, (io_.width, 0)); side.paste(dif.convert("RGB"), (io_.width * 2, 0))
        png = out / "diff" / (k.replace("/", "_").replace("@", "_at_") + ".png")
        side.save(png, compress_level=1)
        report.append({"key": k, "status": "differs", "pixels": npx, "box": box, "png": str(png)})
    (out / "report.json").write_text(json.dumps({"ref": a.ref, "frames": len(jobs), "identical": same,
                                                 "missing_images": missing, "differences": report}, indent=1))
    for r in report:
        print(("DIFF  " if r["status"] == "differs" else "ERROR ") + r["key"],
              f"{r['pixels']} px in box {r['box']}" if r["status"] == "differs" else f"old={r['old']} new={r['new']}")
    print(f"[regress] {same}/{len(jobs)} frames identical; report {out / 'report.json'}")
    sys.exit(0 if same == len(jobs) else 1)


if __name__ == "__main__":
    main()
