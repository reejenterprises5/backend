"""Drawn clip-style inserts for ep04 (generator + renderer; does NOT touch scenes.json).

python3 clips_drawn.py check [id ...]     -> contact sheets in $SHEETS (default work/clips/drawn/sheets)
python3 clips_drawn.py render [id ...] [--ss 2]  -> work/clips/drawn/<id>.mp4
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib  # noqa: E402  (helpers only; nothing here writes scenes.json)
from lib import man, path, text, circ, spark, star, burst, mlines, zigzag, car, smooth, R  # noqa: E402
import render_scenes as rs  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

OUT = lib.EP + "/work/clips/drawn"
FPS = 30
DT = 1 / FPS
GY = 800  # ground line


class Clip:
    def __init__(self, cid, dur, tag):
        self.id, self.dur, self.els = cid, dur, []
        self.add(frame_look(tag))

    def add(self, els, at=0.0, until=None, dur=0.0001):
        for e in lib.flat([els]):
            e = dict(e)
            e["at"] = at
            if until is not None:
                e["until"] = until
            e["dur"] = dur if "dur" not in e or e.get("dur") in (0.25, 0.2, 0.3, 0.4, 0.5) else e["dur"]
            e["dur"] = 0.0001
            self.els.append(e)

    def frames(self, fn, t0=0.0, t1=None):
        t1 = self.dur if t1 is None else t1
        n = int(round((t1 - t0) * FPS))
        for k in range(n):
            t = t0 + k * DT
            self.add(fn(t), at=round(t - 0.004, 4), until=round(t + DT - 0.004, 4))


def frame_look(tag):
    """viewfinder: corner brackets + tag + REC dot (ink only)"""
    out = []
    a, b, L = 48, 1032, 100
    for sx, sy in ((a, a), (1872, a), (a, b), (1872, b)):
        dx = L if sx == a else -L
        dy = L if sy == a else -L
        out.append(path([(sx + dx, sy), (sx, sy), (sx, sy + dy)], "ink", 8))
    out.append(text(tag, 200 + 17 * len(tag), 110, 52, "ink"))
    out.append(circ(1780, 110, 12, width=24, color="ink", allow_overlap=True))
    out.append(text("REC", 1700, 110, 40, "ink"))
    return out


def ground(y=GY, x0=120, x1=1800):
    return path([(x0, y), (x1, y)], "muted", 5)


def sparkc(x, y, h, k=1.0, **kw):
    cx, cy = lib.chest(x, y, h)
    return spark(cx, cy, 0.11 * h * k, **kw)


def hatch(x, y0, y1, side=1, n=9):
    out = [path([(x, y0), (x, y1)], "ink", 12)]
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + 0.5) / n
        out.append(path([(x, yy), (x + side * 50, yy + 38)], "muted", 5))
    return out


def ellipse(cx, cy, rx, ry, n=28, rot=0.0):
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        px, py = rx * math.cos(a), ry * math.sin(a)
        pts.append((cx + px * math.cos(rot) - py * math.sin(rot), cy + px * math.sin(rot) + py * math.cos(rot)))
    return pts


# ------------------------------------------------------------ c1 car lift, slow motion (full)
def make_carlift():
    c = Clip("c1-carlift", 4.0, "SLOW-MO  0.25x")
    # A: side view, Sam grips the rear of the car and strains (0 - 1.3 s)
    def A(t):
        els = [ground(), car(1160, GY, 340), man(900, GY, 420, "grab", "surprised", tilt=6 + 2 * math.sin(t * 14))]
        els.append(sparkc(900, GY, 420, 1.0 + 0.2 * math.sin(t * 9)))
        for i in range(3):
            els.append(path([(930 - 70 * i - 20, GY + 14 + 4 * i), (860 - 70 * i, GY + 14 + 4 * i)], "muted", 5)) if False else None
        # strain ticks above his head
        for i, dx in enumerate((-60, 0, 60)):
            els.append(path([(900 + dx, 330 - 20 * abs(i - 1) - 20), (900 + dx * 1.35, 300 - 20 * abs(i - 1) - 25)], "ink", 6))
        return [e for e in els if e]
    c.frames(A, 0, 1.3)
    # B: cut to front view - car goes up over his head in slow motion, dust falls
    def B(t):
        u = smooth((t - 1.3) / 1.6)
        h = 300 + 120 * u                       # Sam straightens up, pushing the car overhead
        gy = GY - 1.1 * h + 0.14 * 340 + 4 * math.sin(t * 5) * u
        els = [ground(), car(960, gy, 340), man(960, GY, h, "lift", "smile")]
        els.append(sparkc(960, GY, h, 1.2 + 0.5 * u + 0.12 * math.sin(t * 8)))
        for i in range(4):  # dust specks falling off the car
            ph = (t * 0.9 + i * 0.27) % 1
            els.append(path([(760 + i * 140 + 10 * math.sin(i), gy + 20 + ph * 280), (760 + i * 140 + 10 * math.sin(i), gy + 34 + ph * 280)],
                            "muted", 6))
        if u > 0.5:  # effort stars
            els += lib.stars(960, 520, 250, 4, 16, "ink", t * 1.3)
        return els
    c.frames(B, 1.3, 4.0)
    return c


# ------------------------------------------------------------ c2 sprint with speed lines (inset)
def make_sprint():
    c = Clip("c2-sprint", 4.0, "TRACKING SHOT")

    def S(t):
        x = 880 + 40 * math.sin(t * 2)
        els = [path([(120, GY), (1800, GY)], "muted", 5)]
        # ground dashes and lamp posts scroll left (camera follows Sam)
        for i in range(9):
            gx = (1900 - (t * 1500 + i * 230) % 2070)
            if 130 < gx < 1790:
                els.append(path([(gx, GY + 40), (gx + 80, GY + 40)], "muted", 5))
        for i in range(3):
            gx = 1950 - (t * 900 + i * 780) % 2340
            if 160 < gx < 1760:
                els += [path([(gx, GY), (gx, 380)], "muted", 8), path([(gx, 380), (gx + 60, 380)], "muted", 8)]
        # speed lines streaming left from Sam
        for i in range(6):
            ph = (t * 5 + i * 0.37) % 1
            yy = 470 + i * 52
            x1 = x - 140 - ph * 400
            els.append(path([(x1, yy), (x1 - 160 - 40 * (i % 3), yy)], "ink" if i % 2 else "muted", 7))
        pose = "run_a" if int(t / 0.1) % 2 == 0 else "run_b"
        els.append(man(x, GY - 6 * abs(math.sin(t * 31)), 380, pose, "none", tilt=14))
        els.append(sparkc(x + 40, GY, 380, 1.1 + 0.15 * math.sin(t * 20)))
        # dust puffs
        for i in range(3):
            ph = (t * 4 + i * 0.33) % 1
            els.append(circ(x - 120 - ph * 260, GY - 10 - 20 * ph, 10 + 22 * ph, width=5, color="muted", allow_overlap=True))
        return els
    c.frames(S, 0, 4.0)
    return c


# ------------------------------------------------------------ c3 crash-test dummy impact (inset)
def make_dummy():
    c = Clip("c3-dummy", 4.5, "CRASH TEST  0.1x")
    WALL = 1480
    c.add(hatch(WALL, 200, 840, 1))
    c.add(ground(840, 120, 1480))

    def D(t):
        hit = 1.0
        if t < hit:
            xs = 330 + (1330 - 330) * (t / hit) ** 0.8
            tilt, pose, off = 0, "stand", 0
        else:
            xs = 1330 + 5 * math.sin((t - hit) * 40) * max(0, 1 - (t - hit) * 2)
            u = (t - hit) / 3.2
            tilt = 38 * math.sin(min(1, u * 1.2) * math.pi) * (1 - 0.15 * u) if u < 0.83 else 0
            off = 0
            pose = "point_right" if 0.05 < u < 0.7 else "stand"
        els = []
        els += [path([(xs - 170, 826), (xs + 150, 826)], "ink", 14), circ(xs - 110, 836, 20, width=8, allow_overlap=True),
                circ(xs + 90, 836, 20, width=8, allow_overlap=True)]
        dx = xs - 70
        els.append(man(dx, 818, 340, pose, "none", face=False, tilt=tilt, lw=1.6))
        # dummy head marks (quartered circle)
        a = math.radians(tilt)
        h = 340
        hx, hy = dx, 818 - h * 0.9
        ddx, ddy = hx - dx, hy - 818
        cx = dx + ddx * math.cos(a) - ddy * math.sin(a)
        cy = 818 + ddx * math.sin(a) + ddy * math.cos(a)
        r = h * 0.1 * 0.9
        els += [path([(cx - r, cy), (cx + r, cy)], "ink", 5), path([(cx, cy - r), (cx, cy + r)], "ink", 5)]
        if t < hit:  # speed lines behind the sled
            els += [path([(xs - 200 - 60 * i, 780 + 22 * i), (xs - 330 - 60 * i, 780 + 22 * i)], "muted", 6) for i in range(3)]
        else:
            k = (t - hit)
            if k < 1.8:
                els += burst(WALL - 40, 760, 40 + 90 * k, 90 + 140 * k, 10, "ink", 7, rot=0.3)
                els += lib.stars(xs + 60, 430, 130, 4, 16, "ink", k * 2)
            if k < 2.6:
                els.append(zigzag(WALL - 12, 300, WALL - 12 - 70 * min(1, k * 3), 820, 7, 14, "ink", width=6))
        return els
    c.frames(D, 0, 4.5)
    return c


# ------------------------------------------------------------ c4 mini finish-line race (inset)
def make_race():
    c = Clip("c4-race", 4.8, "PHOTO FINISH")
    FIN = 1560
    # finish line: chequered post
    for i in range(10):
        c.add(path([(FIN, 180 + i * 72), (FIN, 180 + i * 72 + 36)], "ink", 16))
    for ly in (440, 650, 860):
        c.add(path([(150, ly + 12), (1800, ly + 12)], "muted", 4))
    lanes = [(440, 3.7, False), (650, 3.2, True), (860, 3.45, False)]

    def Rr(t):
        els = []
        for ly, T, win in lanes:
            u = min(1.0, t / T)
            x = 260 + (FIN - 260 + 120) * (u ** 0.85) if t < T else FIN + 120
            if x > FIN + 120:
                x = FIN + 120
            pose = "run_a" if int(t / 0.1) % 2 == 0 else "run_b"
            if t >= T + 0.3:
                pose = "cheer" if win else "stand"
            els.append(man(x, ly, 200, pose, "none", tilt=10 if t < T + 0.3 else 0, **({} if win else {})))
            if win:
                els.append(sparkc(x + 12, ly, 200, 1.0 + 0.15 * math.sin(t * 14)))
            if t < T:
                els += [path([(x - 90 - 30 * i, ly - 80 + 30 * i), (x - 190 - 30 * i, ly - 80 + 30 * i)], "muted", 5) for i in range(3)]
        tw = 3.2
        if t < tw:  # finish tape
            els.append(path([(FIN - 6, 210), (FIN - 6, 880)], "accent", 6))
        elif t < tw + 1.2:
            k = (t - tw)
            els.append(path([(FIN - 6, 210), (FIN - 6 - 40 * k, 470 - 40 * k)], "accent", 6))
            els.append(path([(FIN - 6, 880), (FIN - 6 - 40 * k, 840 + 40 * k)], "accent", 6))
            els += burst(FIN - 20, 650, 60 + 60 * k, 100 + 100 * k, 10, "accent", 6)
        return els
    c.frames(Rr, 0, 4.8)
    return c


# ------------------------------------------------------------ c5 wound closing, time-lapse (inset)
def make_wound():
    c = Clip("c5-wound", 4.5, "TIME-LAPSE  x500")
    X0, X1, Y0, Y1 = 420, 1280, 360, 680
    c.add([path([(X0, Y0), (X1, Y0)], "ink", 10), path([(X0, Y1), (X1, Y1)], "ink", 10),
           path(ellipse(1390, 520, 120, 150), "ink", 10)]
          + [path([(1405, y), (1500, y)], "ink", 7) for y in (440, 520, 600)])
    c.add(path([(X0, Y0), (X0 - 24, Y0 + 50), (X0, Y0 + 100), (X0 - 24, Y0 + 150), (X0, Y0 + 200), (X0 - 24, Y0 + 250), (X0, Y1)], "muted", 6))
    c.add(circ(1650, 270, 80, width=8, color="ink"))
    WX = 860

    def W(t):
        g = 60 * (1 - smooth((t - 0.4) / 2.6))
        els = [path([(1650, 270), (1650 + 58 * math.sin(t * 9), 270 - 58 * math.cos(t * 9))], "ink", 8),
               path([(1650, 270), (1650 + 34 * math.sin(t * 0.75), 270 - 34 * math.cos(t * 0.75))], "ink", 8)]
        ys = [Y0 + (Y1 - Y0) * i / 5 for i in range(6)]
        sg = [14, -14, 14, -14, 14, -14]
        if g > 1.5:
            els.append(path([(WX - g / 2 + s, y) for y, s in zip(ys, sg)], "ink", 7))
            els.append(path([(WX + g / 2 + s, y) for y, s in zip(ys, sg)], "ink", 7))
            n = int(8 * (1 - g / 60) + 1)
            for i in range(n):
                els.append(circ(WX + 14 * math.sin(i * 2.3) * (-1) ** i, Y0 + 18 + (Y1 - Y0 - 36) * (i + 0.5) / max(n, 1), 8, width=16,
                                color="accent", allow_overlap=True))
        else:
            fade = "muted"
            els.append(path([(WX + s * (0.6 if t > 3.6 else 1), y) for y, s in zip(ys, sg)], fade, 5 if t < 3.6 else 4))
            if t < 3.9:
                for i in range(6):
                    els.append(circ(WX + 14 * math.sin(i * 2.3) * (-1) ** i, Y0 + 18 + (Y1 - Y0 - 36) * (i + 0.5) / 6, 8, width=16,
                                    color="accent", allow_overlap=True))
        return els
    c.frames(W, 0, 4.5)
    return c


# ------------------------------------------------------------ c6 lizard tail regrows, time-lapse (inset)
def make_lizard():
    c = Clip("c6-regrow", 4.0, "TIME-LAPSE  REGROW")
    BY, BX = 600, 800
    c.add(ground(720, 120, 1800))
    c.add([path(ellipse(BX, BY, 190, 62), "ink", 10),
           path(ellipse(BX - 250, BY - 6, 80, 50), "ink", 10),
           circ(BX - 285, BY - 22, 7, width=14, color="ink", allow_overlap=True)])
    for lx in (BX - 130, BX + 110):
        c.add([path([(lx, BY + 50), (lx - 30, BY + 90), (lx - 55, BY + 118)], "ink", 9),
               path([(lx + 40, BY + 54), (lx + 70, BY + 92), (lx + 100, BY + 118)], "ink", 9)])

    def Tl(t):
        L = 70 + 640 * smooth((t - 0.9) / 2.7)
        n = max(2, int(L / 25))
        pts = [(BX + 185 + s, BY + 6 + 26 * math.sin(s / 70.0) * min(1, s / 150)) for s in [L * i / n for i in range(n + 1)]]
        els = [path(pts, "ink", 12 if t < 0.9 else 10)]
        tipx, tipy = pts[-1]
        if t >= 0.9 and t < 3.9:  # orange glow dots at the growing tip
            for i in range(5):
                a = t * 4 + i * 1.26
                els.append(circ(tipx + 22 * math.cos(a), tipy + 22 * math.sin(a), 7, width=14, color="accent", allow_overlap=True))
        # detached old tail piece wriggling on the ground at the start
        if t < 0.9:
            sx = 1450
            ptsd = [(sx + s, 690 + 10 * math.sin(s / 40.0 + t * 25)) for s in range(0, 260, 20)]
            els.append(path(ptsd, "muted", 9))
        return els
    c.frames(Tl, 0, 4.0)
    return c


def fit(e, cx, cy, K, OY):
    """scale a face element about (cx, cy) by K and move it down OY (line widths stay)"""
    e = dict(e)
    if e["type"] == "path":
        e["points"] = [(cx + (x - cx) * K, cy + OY + (y - cy) * K) for x, y in e["points"]]
    elif e["type"] == "circle":
        e["x"], e["y"], e["r"] = cx + (e["x"] - cx) * K, cy + OY + (e["y"] - cy) * K, e["r"] * (K if e.get("width", 8) < 2 * e["r"] else 1)
    return e


# ------------------------------------------------------------ c7 ageing time-lapse, young -> old -> young (full)
def face(a, t, rewind):
    cx, cy, r = 960, 450, 240
    K, OY = 0.8, 40
    els = [path(ellipse(cx, cy, r, r * 1.08), "ink", 10)]
    # hair tufts
    for i in range(11):
        if i < 11 * (1 - a / 0.85):
            ang = math.radians(205 + i * 13)
            els.append(path([(cx + (r - 6) * math.cos(ang), cy + (r - 6) * 1.08 * math.sin(ang)),
                             (cx + (r + 62) * math.cos(ang + 0.1), cy + (r + 62) * 1.08 * math.sin(ang + 0.1))], "ink", 9))
    # eyes
    for s in (-1, 1):
        ex = cx + 88 * s
        els.append(circ(ex, cy - 30, 9, width=18, color="ink", allow_overlap=True))
        if a > 0.35:  # eye bags
            els.append(path([(ex - 30, cy + 6), (ex, cy + 22), (ex + 30, cy + 6)], "muted", 5))
        if a > 0.6:  # crow's feet
            els += [path([(ex + 48 * s, cy - 36 + 14 * k), (ex + (48 + 36) * s, cy - 36 + 24 * k - 6)], "muted", 4) for k in (-1, 0, 1)]
    if a > 0.5:  # glasses
        for s in (-1, 1):
            els.append(circ(cx + 88 * s, cy - 30, 52, width=6, color="ink", allow_overlap=True))
        els.append(path([(cx - 36, cy - 30), (cx + 36, cy - 30)], "ink", 6))
    # forehead wrinkles
    for k, th in enumerate((0.25, 0.45, 0.65)):
        if a > th:
            wl = 150 * min(1, (a - th) / 0.2)
            els.append(path([(cx - wl, cy - 130 + 26 * k + 4 * ((j % 2) * 2 - 1)) for j in range(0)] or
                            [(cx - wl + wl * 2 * j / 6, cy - 120 + 26 * k + 5 * math.sin(j * 1.7)) for j in range(7)], "muted", 5))
    # nose
    els.append(path([(cx, cy - 10), (cx - 14, cy + 50), (cx + 10, cy + 54)], "ink", 6))
    # nasolabial lines
    if a > 0.4:
        for s in (-1, 1):
            els.append(path([(cx + 60 * s, cy + 50), (cx + 90 * s, cy + 110 + 20 * a)], "muted", 5))
    # mouth: smile -> flat
    cur = 55 * (1 - 1.5 * a)
    els.append(path([(cx - 90 + 180 * j / 8, cy + 120 + cur * (1 - ((j - 4) / 4) ** 2) - 20) for j in range(9)], "ink", 8))
    # beard (outline) hanging from the jaw
    if a > 0.55:
        k = min(1, (a - 0.55) / 0.35)
        pts = []
        for j in range(15):
            ang = math.radians(25 + 130 * j / 14)
            rr = (r * 1.0) + (50 + 90 * k) * (0.5 + 0.5 * math.sin(math.pi * j / 14)) + 10 * math.sin(j * 2.4)
            pts.append((cx + rr * math.cos(ang), cy + rr * 1.08 * math.sin(ang)))
        els.append(path(pts, "muted", 7))
    # age counter (the one orange thing)
    age = int(20 + 80 * a)
    els.append(text(f"age {age}", 1500, 330, 100, "accent"))
    if rewind:  # orange sparkle ring while the clock runs backwards
        for i in range(9):
            ang = t * 3.2 + i * 2 * math.pi / 9
            els.append(circ(cx + (r + 110) * math.cos(ang), cy + (r + 110) * 1.0 * math.sin(ang), 9, width=18, color="accent", allow_overlap=True))
    return [fit(e, cx, cy, K, OY) for e in els]


def make_ageing():
    c = Clip("c7-ageing", 5.0, "TIME-LAPSE  100 YEARS")

    def F(t):
        if t < 2.0:
            a, rw = smooth(t / 2.0), False
        elif t < 2.5:
            a, rw = 1.0, False
        else:
            a, rw = 1 - smooth((t - 2.5) / 2.3), True
        return face(a, t, rw)
    c.frames(F, 0, 5.0)
    return c


CLIPS = {"c1-carlift": make_carlift, "c2-sprint": make_sprint, "c3-dummy": make_dummy, "c4-race": make_race,
         "c5-wound": make_wound, "c6-regrow": make_lizard, "c7-ageing": make_ageing}


def seg_for(c):
    return {"id": c.id, "start": 0, "speech_start": 0, "speech": c.dur, "duration": c.dur}


def main():
    a = sys.argv[1:]
    if not a or a[0] not in ("check", "render"):
        sys.exit(__doc__)
    mode, ids = a[0], [x for x in a[1:] if not x.startswith("--")]
    ss = int(a[a.index("--ss") + 1]) if "--ss" in a else 2
    if "--ss" in a:
        ids = [i for i in ids if i != a[a.index("--ss") + 1]]
    ids = ids or list(CLIPS)
    os.makedirs(OUT, exist_ok=True)
    for cid in ids:
        c = CLIPS[cid]()
        seg = seg_for(c)
        if mode == "check":
            sheets = os.environ.get("SHEETS", OUT + "/sheets")
            os.makedirs(sheets, exist_ok=True)
            n = 9
            ts = [min(c.dur - 0.05, c.dur * (k + 0.5) / n) for k in range(n)]
            sheet = Image.new("RGB", (3 * 640, 3 * 360), "white")
            for k, t in enumerate(ts):
                st, _ = rs.frame_state(c.els, t, seg, 1)
                im = rs.draw_frame(st, t, 1).resize((640, 360))
                ImageDraw.Draw(im).text((6, 20), f"{cid} t={t:.2f}", fill="red")
                sheet.paste(im, ((k % 3) * 640, (k // 3) * 360))
            sheet.save(f"{sheets}/{cid}.png")
            print(f"{sheets}/{cid}.png ({len(c.els)} elements)")
        else:
            rs.render_scene(lib.EP, cid, c.els, seg, 1, ss, __import__("pathlib").Path(f"{OUT}/{cid}.mp4"))
            print("rendered", cid, flush=True)


if __name__ == "__main__":
    main()
