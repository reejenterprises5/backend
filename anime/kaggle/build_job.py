"""Build a Kaggle 'asset factory' notebook from a manifest, and push / poll / download it.

manifest.json:
{
 "slug": "hoshino-ep01-batch1",
 "refs": {"akari": "path/to/ref.png", ...},                 # IP-Adapter face/outfit references (embedded)
 "tags": {"akari": "1girl, solo, silver hair, ...", ...},   # identity tags per character
 "backgrounds": [{"id": "rooftop_night", "prompt": "...", "seeds": [7, 8]}],
 "poses": [{"id": "akari_run03", "char": "akari", "skeleton": [[x,y] or null x18], "words": "running", "seeds": [11,22]}],
 "portraits": [{"id": "akari_cu_sad", "char": "akari", "words": "sad, looking down", "seeds": [11,22]}]
}
Outputs on Kaggle: bg_<id>_s<seed>.png + bg_<id>_s<seed>_depth.png, pose_<id>_s<seed>.png,
portrait_<id>_s<seed>_{base,mouth,blink}.png + _boxes.json

  python3 build_job.py manifest.json push|status|fetch OUTDIR
"""
import base64, io, json, os, subprocess, sys, time
from PIL import Image

API = "https://www.kaggle.com/api/v1"
USER = "LordShadow12"

CELL_SETUP = r'''
import os, io, json, time, base64, traceback
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"
import torch, numpy as np
from PIL import Image, ImageDraw, ImageFilter
assert torch.cuda.is_available(), "NO GPU"
from diffusers import (StableDiffusionXLControlNetPipeline, StableDiffusionXLPipeline, StableDiffusionXLInpaintPipeline,
                       ControlNetModel, EulerAncestralDiscreteScheduler)
from transformers import CLIPVisionModelWithProjection, pipeline as hf_pipeline
from poses import draw
M = json.loads(open("manifest.json").read())
OUT = "/kaggle/working"
REFS = {k: Image.open(io.BytesIO(base64.b64decode(v))).convert("RGB") for k, v in M.get("refs", {}).items()}
Q = "anime screencap, masterpiece, high score, absurdres"
NEG = ("nsfw, upskirt, panties, from below, chibi, child, multiple views, lowres, bad anatomy, bad hands, extra limbs, "
       "missing limbs, cropped, worst quality, low quality, blurry, text, watermark, signature")
cn = ControlNetModel.from_pretrained("xinsir/controlnet-openpose-sdxl-1.0", torch_dtype=torch.float16)
enc = CLIPVisionModelWithProjection.from_pretrained("h94/IP-Adapter", subfolder="models/image_encoder", torch_dtype=torch.float16)
pipe = StableDiffusionXLControlNetPipeline.from_pretrained("cagliostrolab/animagine-xl-4.0", controlnet=cn, image_encoder=enc,
                                                            torch_dtype=torch.float16)
pipe.scheduler = EulerAncestralDiscreteScheduler.from_config(pipe.scheduler.config)
pipe.load_ip_adapter("h94/IP-Adapter", subfolder="sdxl_models", weight_name="ip-adapter-plus_sdxl_vit-h.safetensors")
pipe.enable_model_cpu_offload()
comp = {k: v for k, v in pipe.components.items() if k != "controlnet"}
t2i = StableDiffusionXLPipeline(**comp)
inp = StableDiffusionXLInpaintPipeline(**comp)
blank = Image.new("RGB", (224, 224), (255, 255, 255))
def ip(char, scale):
    pipe.set_ip_adapter_scale(scale if char in REFS else 0.0)
    return REFS.get(char, blank)
def tags(char, cu=False):
    if cu and char in M.get("cu_tags", {}):
        return M["cu_tags"][char]
    return M["tags"].get(char, "")
t0 = time.time()
def log(*a):
    print(*a, f"{(time.time()-t0)/60:.1f} min", flush=True)
print("ready")
'''

CELL_BG = r'''
depth = hf_pipeline("depth-estimation", model="depth-anything/Depth-Anything-V2-Small-hf", device=0)
for b in M.get("backgrounds", []):
    if b.get("image"):
        im = Image.open(io.BytesIO(base64.b64decode(b["image"]))).convert("RGB")
        d = depth(im)["predicted_depth"].squeeze().float().cpu().numpy()
        d = (d - d.min()) / max(1e-6, d.max() - d.min())
        Image.fromarray((d * 65535).astype(np.uint16)).resize(im.size).save(f"{OUT}/bg_{b['id']}_given_depth.png")
        log("depth", b["id"])
        continue
    for seed in b.get("seeds", [7]):
        try:
            ref = ip("none", 0)
            im = t2i(prompt=f"{b['prompt']}, no humans, scenery, background art, {Q}",
                     negative_prompt="1girl, 1boy, person, people, character, text, watermark, lowres, worst quality, low quality, blurry",
                     ip_adapter_image=ref, width=1536, height=864, num_inference_steps=30, guidance_scale=6.0,
                     generator=torch.Generator("cpu").manual_seed(seed)).images[0]
            im.save(f"{OUT}/bg_{b['id']}_s{seed}.png")
            d = depth(im)["predicted_depth"]
            d = d.squeeze().float().cpu().numpy()
            d = (d - d.min()) / max(1e-6, d.max() - d.min())
            Image.fromarray((d * 65535).astype(np.uint16)).resize(im.size).save(f"{OUT}/bg_{b['id']}_s{seed}_depth.png")
            log("bg", b["id"], seed)
        except Exception:
            traceback.print_exc()
del depth; torch.cuda.empty_cache()
'''

CELL_POSES = r'''
for p in M.get("poses", []):
    view = p.get("view", "full body, from side")
    if p.get("skeleton") is None:                 # no pose control (e.g. the faceless spirit)
        for seed in p.get("seeds", [11]):
            try:
                ref = ip(p["char"], p.get("ip", 0.3))
                im = t2i(prompt=f"{p['words']}, {tags(p['char'])}, {view}, white background, {Q}", negative_prompt=NEG,
                         ip_adapter_image=ref, width=832, height=1216, num_inference_steps=28, guidance_scale=5.5,
                         generator=torch.Generator("cpu").manual_seed(seed)).images[0]
                im.save(f"{OUT}/pose_{p['id']}_s{seed}.png")
                log("pose", p["id"], seed)
            except Exception:
                traceback.print_exc()
        continue
    sk = [None if q is None else tuple(q) for q in p["skeleton"]]
    ctrl = draw(sk, 1024)
    for seed in p.get("seeds", [11]):
        try:
            ref = ip(p["char"], p.get("ip", 0.3))
            im = pipe(prompt=f"{p['words']}, {tags(p['char'])}, {view}, white background, {Q}",
                      negative_prompt=NEG, image=ctrl, ip_adapter_image=ref, controlnet_conditioning_scale=p.get("cn", 1.0),
                      width=1024, height=1024, num_inference_steps=28, guidance_scale=5.5,
                      generator=torch.Generator("cpu").manual_seed(seed)).images[0]
            im.save(f"{OUT}/pose_{p['id']}_s{seed}.png")
            log("pose", p["id"], seed)
        except Exception:
            traceback.print_exc()
'''

CELL_PORTRAITS = r'''
det = hf_pipeline("zero-shot-object-detection", model="IDEA-Research/grounding-dino-tiny", device=0)
def box(im, label):
    r = [x for x in det(im, candidate_labels=[label]) if x["score"] > 0.2]
    if not r:
        return None
    b = max(r, key=lambda x: x["score"])["box"]
    return [b["xmin"], b["ymin"], b["xmax"], b["ymax"]]
def variant(im, bx, words, seed, grow=0.35):
    x0, y0, x1, y1 = bx
    gx, gy = (x1 - x0) * grow, (y1 - y0) * grow
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).ellipse((x0 - gx, y0 - gy, x1 + gx, y1 + gy), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(6))
    return inp(prompt=words, negative_prompt=NEG, image=im, mask_image=m, ip_adapter_image=blank, strength=0.75,
               width=im.width, height=im.height, num_inference_steps=30, guidance_scale=6.0,
               generator=torch.Generator("cpu").manual_seed(seed)).images[0]
for p in M.get("portraits", []):
    for seed in p.get("seeds", [11]):
        try:
            ref = ip(p["char"], p.get("ip", 0.3))
            base_words = f"{p['words']}, closed mouth, {tags(p['char'], True)}, close-up, portrait"
            im = t2i(prompt=f"{base_words}, {p.get('bg', 'night, city lights, bokeh')}, {Q}", negative_prompt=NEG,
                     ip_adapter_image=ref, width=1344, height=768, num_inference_steps=28, guidance_scale=5.5,
                     generator=torch.Generator("cpu").manual_seed(seed)).images[0]
            stem = f"{OUT}/portrait_{p['id']}_s{seed}"
            im.save(stem + "_base.png")
            boxes = {"mouth": box(im, "mouth"), "eyes": box(im, "eyes")}
            pipe.set_ip_adapter_scale(0.0)
            if not p.get("talk", True):
                json.dump(boxes, open(stem + "_boxes.json", "w")); log("portrait", p["id"], seed); continue
            if boxes["mouth"]:
                variant(im, boxes["mouth"], f"open mouth, talking, {tags(p['char'], True)}, {Q}", seed).save(stem + "_mouth.png")
            if boxes["eyes"]:
                variant(im, boxes["eyes"], f"closed eyes, {tags(p['char'], True)}, {Q}", seed, grow=0.2).save(stem + "_blink.png")
            json.dump(boxes, open(stem + "_boxes.json", "w"))
            log("portrait", p["id"], seed, boxes)
        except Exception:
            traceback.print_exc()
print(sorted(os.listdir(OUT)))
'''


def b64(path, size=768):
    im = Image.open(path).convert("RGB")
    im.thumbnail((size, size))
    bio = io.BytesIO()
    im.save(bio, "JPEG", quality=90)
    return base64.b64encode(bio.getvalue()).decode()


def build(manifest_path):
    m = json.load(open(manifest_path))
    here = os.path.dirname(os.path.abspath(manifest_path))
    m2 = dict(m)
    m2["refs"] = {k: b64(v if os.path.isabs(v) else os.path.join(here, v)) for k, v in m.get("refs", {}).items()}
    m2["backgrounds"] = [dict(b, image=b64(b["image"] if os.path.isabs(b["image"]) else os.path.join(here, b["image"]), 1536))
                         if b.get("image") else b for b in m.get("backgrounds", [])]
    poses_src = open(os.path.join(os.path.dirname(__file__), "..", "engine", "poses.py")).read()
    code = lambda s: {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": s}
    cells = [{"cell_type": "markdown", "metadata": {}, "source": f"# {m['slug']} - asset factory (free Kaggle T4)"},
             code("!pip install -q -U diffusers transformers accelerate safetensors"),
             code("%%writefile poses.py\n" + poses_src),
             code("%%writefile manifest.json\n" + json.dumps(m2)),
             code(CELL_SETUP)]
    if m.get("backgrounds"):
        cells.append(code(CELL_BG))
    if m.get("poses"):
        cells.append(code(CELL_POSES))
    if m.get("portraits"):
        cells.append(code(CELL_PORTRAITS))
    return m, {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                             "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


def curl(*args):
    return subprocess.run(["curl", "-s", *args], capture_output=True, text=True).stdout


def main():
    mp, cmd = sys.argv[1], sys.argv[2]
    m, nb = build(mp)
    slug = m["slug"]
    if cmd == "build":
        out = sys.argv[3]
        json.dump(nb, open(out, "w"), indent=1)
        print("wrote", out)
    elif cmd == "push":
        body = {"slug": f"{USER}/{slug}", "newTitle": slug, "text": json.dumps(nb), "language": "python",
                "kernelType": "notebook", "isPrivate": True, "enableGpu": True, "enableTpu": False, "enableInternet": True,
                "datasetDataSources": [], "competitionDataSources": [], "kernelDataSources": [], "modelDataSources": [],
                "categoryIds": [], "machineShape": "NvidiaTeslaT4"}
        tmp = "/tmp/kaggle_push_body.json"
        json.dump(body, open(tmp, "w"))
        print(curl("-X", "POST", "-H", "Content-Type: application/json", "--data", "@" + tmp, f"{API}/kernels/push")[:300])
    elif cmd == "status":
        print(curl(f"{API}/kernels/status?userName={USER}&kernelSlug={slug}"))
    elif cmd == "wait":
        while True:
            s = curl(f"{API}/kernels/status?userName={USER}&kernelSlug={slug}")
            if any(k in s.lower() for k in ('"complete"', '"error"', '"cancel')):
                print(s)
                break
            time.sleep(60)
    elif cmd == "fetch":
        out = sys.argv[3]
        os.makedirs(out, exist_ok=True)
        d = json.loads(curl(f"{API}/kernels/output?userName={USER}&kernelSlug={slug}"))
        open(os.path.join(out, "_log.txt"), "w").write(d.get("log", "")[-20000:])
        for f in d.get("files", []):
            n = f["fileName"]
            if n.endswith((".png", ".json")) and not n.startswith(("__", "manifest")):
                dst = os.path.join(out, n)
                for _ in range(3):
                    subprocess.run(["curl", "-s", "-o", dst, f["url"]])
                    try:
                        if n.endswith(".png"):
                            Image.open(dst).verify()
                        else:
                            json.load(open(dst))
                        break
                    except Exception:
                        pass
        print("fetched", len(os.listdir(out)), "files to", out)


if __name__ == "__main__":
    main()
