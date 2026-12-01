"""python3 preview.py p001 [p002 ...] [--t 1.2,3.4]   -> sheet per scene in scratchpad/pv"""
import sys, json
sys.path.insert(0, "/home/user/backend/pipeline")
from PIL import Image, ImageDraw
import render_scenes as rs
from common import load_script
import lib
EP = lib.EP
OUT = "/tmp/claude-0/-home-user-backend/14281193-5a79-5b48-83a6-54d5b18ac858/scratchpad/pv"
sc = json.load(open(EP + "/scenes.json"))
tim = {s["id"]: s for s in json.load(open(EP + "/work/timing.json"))["segments"]}
args = sys.argv[1:]
ts = None
if "--t" in args:
    i = args.index("--t"); ts = [float(x) for x in args[i + 1].split(",")]; args = args[:i] + args[i + 2:]
n = int(next((a[2:] for a in args if a.startswith("-n")), 9)) if any(a.startswith("-n") for a in args) else 9
args = [a for a in args if not a.startswith("-n")]
for pid in args:
    seg = tim[pid]; els = sc[pid]["elements"]
    words = len(lib.TXT[pid].split())
    times = ts or [seg["speech_start"] - seg["start"] + (seg["duration"] - 0.1 - (seg["speech_start"] - seg["start"])) * (k + 0.5) / n for k in range(n)]
    cols = 3
    rows = (len(times) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 640, rows * 360), "white")
    for k, t in enumerate(times):
        st, _ = rs.frame_state(els, t, seg, words)
        im = rs.draw_frame(st, t, 1).resize((640, 360))
        d = ImageDraw.Draw(im); d.text((6, 4), f"{pid} t={t:.2f}", fill="red")
        # subtitle box
        d.rectangle([420/3, 880/3, 1500/3, 1010/3], outline="#9bd")
        sheet.paste(im, ((k % cols) * 640, (k // cols) * 360))
    sheet.save(f"{OUT}/{pid}.png")
    print(f"{OUT}/{pid}.png")
