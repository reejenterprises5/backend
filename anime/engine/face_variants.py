"""Paint lip-sync / blink variants locally when the Kaggle detector found no mouth or eyes.

faces.json: {portrait_id: {"mouth": [cx, cy, width], "eyes": [[cx, cy, hw, hh], ...]}} in base-image pixels.
Writes mouth.png (open mouth), blink.png (eyes closed) and boxes.json into each portrait folder.
"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def skin_at(a, x0, y0, x1, y1):
    reg = a[max(0, y0):y1, max(0, x0):x1].reshape(-1, 3)
    lum = reg.mean(1)
    reg = reg[(lum > np.percentile(lum, 40)) & (lum < np.percentile(lum, 95))]
    return tuple(int(v) for v in np.median(reg, 0))


def line_color(a, cx, cy, w):
    reg = a[cy - 12:cy + 12, cx - w // 2:cx + w // 2].reshape(-1, 3)
    return tuple(int(v) for v in reg[reg.sum(1).argmin()])


def mouth(img, cx, cy, w, smile=False):
    S = 4                                   # supersample
    a = np.asarray(img)
    lc = line_color(a, cx, cy, w)
    h = int(w * .62)
    lay = Image.new("RGBA", (w * 2 * S, h * 2 * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    W, H = w * S, h * S
    ox, oy = W - W // 2, H - H // 2
    top = oy + int(H * .05)
    poly = [(ox, top)]
    for k in range(0, 41):                  # D shape: flat-ish top, round bottom
        th = np.pi * k / 40
        poly.append((ox + W / 2 - W / 2 * np.cos(th), top + H * .9 * np.sin(th) ** (0.8 if smile else 1.0)))
    poly.append((ox + W, top))
    d.polygon(poly, fill=(92, 28, 38, 255), outline=lc + (255,))
    d.line([(ox, top), (ox + W, top)], fill=lc + (255,), width=int(S * 2.2))
    d.ellipse((ox + W * .22, top + H * .5, ox + W * .78, top + H * 1.05), fill=(205, 105, 112, 255))
    # clip tongue to mouth shape
    m = Image.new("L", lay.size, 0)
    ImageDraw.Draw(m).polygon(poly, fill=255)
    lay.putalpha(Image.fromarray(np.minimum(np.asarray(lay.getchannel("A")), np.asarray(m))))
    ImageDraw.Draw(lay).line(poly, fill=lc + (255,), width=int(S * 1.6))
    lay = lay.resize((w * 2, h * 2), Image.LANCZOS)
    out = img.copy().convert("RGBA")
    out.alpha_composite(lay, (cx - w, cy - int(h * .55) - h // 2 + h // 4))
    return out.convert("RGB"), [cx - w // 2 - 4, cy - h // 2, cx + w // 2 + 4, cy + h]


def blink(img, eyes):
    a = np.asarray(img)
    out = img.copy().convert("RGBA")
    box = [1e9, 1e9, -1, -1]
    for cx, cy, hw, hh in eyes:
        sk = skin_at(a, cx - hw, cy + hh + 4, cx + hw, cy + hh + 28)
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).ellipse((cx - hw, cy - hh, cx + hw, cy + hh * 1.1), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(5))
        fill = Image.new("RGBA", img.size, sk + (255,))
        out = Image.composite(fill, out, m)
        S = 4
        lay = Image.new("RGBA", (img.width, img.height), (0, 0, 0, 0))
        big = Image.new("RGBA", (hw * 2 * S + 40 * S, hh * 2 * S + 40 * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        ox, oy = 20 * S, 20 * S + hh * S
        pts = [(ox + (hw * 2 * S) * k / 30, oy + hh * .35 * S * np.sin(np.pi * k / 30)) for k in range(31)]
        d.line(pts, fill=(52, 34, 40, 255), width=int(S * 5), joint="curve")
        for k in (2, 5):                    # lashes at the outer corners
            d.line([pts[k], (pts[k][0] - 7 * S, pts[k][1] - 4 * S)], fill=(52, 34, 40, 255), width=int(S * 3))
            d.line([pts[-1 - k], (pts[-1 - k][0] + 7 * S, pts[-1 - k][1] - 4 * S)], fill=(52, 34, 40, 255), width=int(S * 3))
        big = big.resize((big.width // S, big.height // S), Image.LANCZOS)
        lay.alpha_composite(big, (cx - hw - 20, cy - hh - 20 + int(hh * .25)))
        out.alpha_composite(lay)
        box = [min(box[0], cx - hw), min(box[1], cy - hh), max(box[2], cx + hw), max(box[3], cy + hh)]
    return out.convert("RGB"), box


def main(root, spec):
    S = json.load(open(spec))
    for pid, f in S.items():
        d = os.path.join(root, pid)
        base = Image.open(os.path.join(d, "base.png")).convert("RGB")
        boxes = {"mouth": None, "eyes": None}
        if f.get("mouth"):
            cx, cy, w = f["mouth"]
            im, boxes["mouth"] = mouth(base, cx, cy, w, f.get("smile", False))
            im.save(os.path.join(d, "mouth.png"))
        if f.get("eyes"):
            im, boxes["eyes"] = blink(base, f["eyes"])
            im.save(os.path.join(d, "blink.png"))
        json.dump(boxes, open(os.path.join(d, "boxes.json"), "w"))
        print(pid, boxes)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
