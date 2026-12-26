"""Contact sheets with several moments of every scene (the pipeline check only draws the end).

    python3 preview.py p047 [-n 6]      -> work/frames/draft-p047.png (big)
    python3 preview.py --sheets [-n 4]  -> work/frames/contact-01.png ... (every scene)"""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

EP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EP.parent.parent / "pipeline"))
from render_scenes import draw_frame, frame_state, prepare  # noqa: E402
from stickman import font  # noqa: E402


def frame(job):
    pid, t, w = job
    seg = next(s for s in json.load(open(EP / "work/timing.json"))["segments"] if s["id"] == pid)
    sc = prepare(json.load(open(EP / "scenes.json"))[pid], seg, 1)
    im = draw_frame(sc, frame_state(sc, t)[0], t, 1).resize((w, w * 9 // 16), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    tag = f"{pid}  {t:.1f}s"
    d.rectangle([w - 150, 0, w, 24], fill="black")
    d.text((w - 144, 3), tag, font=font(16), fill="white")
    return im


def moments(pid, n):
    dur = next(s for s in json.load(open(EP / "work/timing.json"))["segments"] if s["id"] == pid)["duration"]
    return [round(dur * (i + 0.5) / n + (dur * 0.5 / n - 0.45) * (i == n - 1), 2) for i in range(n)]


def sheet(jobs, cols, w, out):
    with ProcessPoolExecutor(4) as ex:
        ims = list(ex.map(frame, jobs))
    h = w * 9 // 16
    im = Image.new("RGB", (cols * (w + 6), -(-len(ims) // cols) * (h + 6)), "#666")
    for i, x in enumerate(ims):
        im.paste(x, ((i % cols) * (w + 6), (i // cols) * (h + 6)))
    im.save(out)
    print(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("pids", nargs="*")
    ap.add_argument("-n", type=int, default=0)
    ap.add_argument("-t", type=float, nargs="*")
    ap.add_argument("--sheets", action="store_true")
    ap.add_argument("--out", default="draft")
    a = ap.parse_args()
    if a.sheets:
        ids = [s["id"] for s in json.load(open(EP / "work/timing.json"))["segments"]]
        for i in range(0, len(ids), 6):
            n = a.n or 4
            sheet([(p, t, 600) for p in ids[i:i + 6] for t in moments(p, n)], n, 600, EP / f"work/frames/contact-{i // 6 + 1:02d}.png")
    else:
        n = a.n or 6
        jobs = [(p, t, 480 if n == 5 else 640) for p in a.pids for t in (a.t or moments(p, n))]
        sheet(jobs, 3 if len(a.pids) == 1 else n if n <= 5 else 3, 480 if n == 5 else 640, EP / f"work/frames/{a.out}.png")
