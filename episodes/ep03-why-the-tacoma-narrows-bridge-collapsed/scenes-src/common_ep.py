"""Shared layouts reused across chapters (recurring narrator, Gertie's bridge, map 1, cross-sections)."""
from lib import *  # noqa

NX, NY, NH = 200, 900, 300          # recurring narrator (the guide) - always at bottom-left
GB = Bridge(560, 1360, 560, 280, 280)  # Gertie, side view (towers at 560/1360, deck y 560)


def guide(pose="stand", mood="smile", **kw):
    return man(NX, NY, NH, pose, mood, **kw)


# ---------- map 1: Puget Sound (schematic, north up)
K_COAST = [(760, 60), (800, 160), (840, 250), (820, 330), (870, 420), (900, 520), (905, 600), (860, 660), (780, 690),
           (680, 700), (560, 720), (480, 770)]
M_COAST = [(1180, 60), (1150, 170), (1100, 280), (1060, 390), (1020, 500), (985, 590), (1010, 640), (1060, 670),
           (1080, 720), (1040, 790), (900, 826), (700, 836), (560, 826), (480, 790)]
SEATTLE, TACOMA, GIG, BREM = (1145, 190), (1062, 680), (893, 612), (760, 392)


def map1(dur=1.2):
    return [path(K_COAST, "ink", 7, dur=dur), path(M_COAST, "ink", 7, dur=dur),
            text("N", 1640, 110, 40), arrow((1640, 230), (1640, 140), width=6, head=22)]


def town(xy, name, side="right", r=11):
    x, y = xy
    l, t, rr, b = text_bbox(name, 0, 0, 44)
    tw = rr - l
    lx = x + 24 + tw / 2 if side == "right" else x - 24 - tw / 2
    return [dot(x, y, r, "ink"), label(name, lx, y)]


# ---------- cross-sections to scale: 18 px per foot
FT = 18
SEC_TOP = 360
TRX, GRX, MX = 330, 1130, 860   # ch3 cross-section layout (reused ch8)


def sec_truss(x0, ft=25, w=270):
    return truss_block(x0, SEC_TOP, w, ft * FT, wl=8, panels=3)


def sec_girder(x0, ft=8, w=270):
    return girder_block(x0, SEC_TOP, w, ft * FT)


def road(x0, x1):
    return path([(x0, SEC_TOP - 6), (x1, SEC_TOP - 6)], "ink", 12, dur=0.4)


def scale_man(x, **kw):
    return man(x, SEC_TOP - 12, 6 * FT, kw.pop("pose", "wave"), "none", **kw)


def scale(cx, beam_y=520, half=260, tilt=0, base_y=860, pan_drop=200, pan_w=100):
    """balance scale; tilt = px the left end goes down. returns (els, left pan, right pan)."""
    els = [path([(cx - 90, base_y), (cx + 90, base_y)], "ink", 8),
           path([(cx - 60, base_y), (cx, base_y - 70), (cx + 60, base_y)], "ink", 8),
           path([(cx, base_y - 70), (cx, beam_y)], "ink", 8),
           path([(cx - half, beam_y + tilt), (cx + half, beam_y - tilt)], "ink", 8),
           circ(cx, beam_y, 12, width=12)]
    pans = []
    for sx, dy in ((-1, tilt), (1, -tilt)):
        ex, ey = cx + sx * half, beam_y + dy
        py = ey + pan_drop
        els += [path([(ex, ey), (ex - pan_w, py)], "ink", 4), path([(ex, ey), (ex + pan_w, py)], "ink", 4),
                path([(ex - pan_w - 20, py), (ex - pan_w + 10, py + 22), (ex + pan_w - 10, py + 22), (ex + pan_w + 20, py)],
                     "ink", 8)]
        pans.append((ex, py))
    return els, pans[0], pans[1]


ELDRIDGE = dict()                   # plain
MOISSEIFF = dict(wear="bowtie")
FARQ = dict(wear="glasses")
OFFICIAL = dict(wear="hat")
COATS = dict(wear="hat")


def crawler(x, y, s=1.0, col="ink"):
    """person on hands and knees, facing right; (x, y) = ground under the hips."""
    P = lambda l: [(x + a * s, y + b * s) for a, b in l]
    w = max(5, 7 * s)
    return [path(P([(0, -70), (90, -80)]), col, w, dur=0.2),               # back
            circ(x + 125 * s, y - 95 * s, 24 * s, width=w),                 # head
            path(P([(80, -80), (95, -40), (110, 0)]), col, w, dur=0.2),     # arm
            path(P([(70, -78), (70, -40), (88, 0)]), col, w, dur=0.2),      # other arm
            path(P([(0, -70), (-10, -30), (-60, 0)]), col, w, dur=0.2),     # leg (knee down)
            path(P([(0, -70), (20, -30), (-30, 0)]), col, w, dur=0.2)]


def film_strip(x0, y0, n=3, fw=200, fh=150, angles=(-14, 10, -18)):
    out = [box(x0, y0, x0 + n * (fw + 20) + 20, y0 + fh + 60, width=7)]
    for i in range(n):
        fx = x0 + 20 + i * (fw + 20)
        out.append(box(fx, y0 + 30, fx + fw, y0 + 30 + fh, width=5))
        a = math.radians(angles[i % len(angles)])
        cx, cy = fx + fw / 2, y0 + 30 + fh / 2
        dx, dy = math.cos(a) * fw * 0.38, math.sin(a) * fw * 0.38
        out.append(path([(cx - dx, cy - dy), (cx + dx, cy + dy)], "ink", 7, dur=0.2))
        for hx in range(int(fx + 12), int(fx + fw), 36):
            out += [path([(hx, y0 + 12), (hx + 12, y0 + 12)], "ink", 6, dur=0.1),
                    path([(hx, y0 + fh + 48), (hx + 12, y0 + fh + 48)], "ink", 6, dur=0.1)]
    return out


def camera_tripod(x, y, h=260):
    """film camera on a tripod, feet at y."""
    top = y - h
    return [path([(x, top), (x - 60, y)], "ink", 6), path([(x, top), (x + 60, y)], "ink", 6), path([(x, top), (x, y)], "ink", 6),
            box(x - 55, top - 70, x + 55, top, width=7),
            circ(x - 30, top - 100, 30, width=6, allow_overlap=True), circ(x + 30, top - 100, 30, width=6, allow_overlap=True),
            path([(x + 55, top - 45), (x + 95, top - 60), (x + 95, top - 10), (x + 55, top - 25)], "ink", 6)]


def twist_edges(b, amp=34, period=4.5, gap=14, **kw):
    """side view of a twisting deck: near and far edges moving in opposite directions (node at mid-span)."""
    return [ribbon(b.tx0, b.tx1, b.y - gap, amp, mode="stand", waves=2, period=period, width=8, **kw),
            ribbon(b.tx0, b.tx1, b.y + gap, amp, mode="stand", waves=2, period=period, phase=180, width=8, **kw)]


def lamp_row(x0, x1, y, n=6, h=180, amp=16, period=4.5):
    return [metronome(x0 + (x1 - x0) * i / (n - 1), y, h, kind="post", amp=amp, period=period, phase=0) for i in range(n)]


def rear_car(cx, by, s=1.0):
    return [box(cx - 60 * s, by - 52 * s, cx + 60 * s, by, width=6), box(cx - 40 * s, by - 86 * s, cx + 40 * s, by - 52 * s, width=5),
            circ(cx - 40 * s, by + 4, 8 * s, width=8, allow_overlap=True), circ(cx + 40 * s, by + 4, 8 * s, width=8, allow_overlap=True)]


# ---------- energy bucket (ch7, recap ch8/ch9)
BK = dict(cx=1000, top=360, w=340, h=380)


def bucket_scene(cx=None, top=None, w=None, h=None, level=0.2, tap_flow=0.5, leak=1.0, labels=True, stream=True):
    cx = cx or BK["cx"]; top = top or BK["top"]; w = w or BK["w"]; h = h or BK["h"]
    els = bucket(cx, top, w, h)
    tx = cx - 40
    els += tap(tx, top - 90, tap_flow, length=(h * (1 - level) + 60) if stream else None)
    hx, hy = cx + w * 0.4 * 0.95, top + h - 50   # leak hole on the right wall, near the bottom
    els.append(circ(hx, hy, 9, width=8))
    for i in range(int(2 + 2 * leak)):
        els.append(path([(hx + 18 + i * 22, hy + 6 + i * i * 7), (hx + 26 + i * 22, hy + 14 + i * i * 7)], "muted", 5 + 3 * leak, dur=0.2))
    return els, (tx, hx, hy)


def bucket_fill(f, cx=None, top=None, w=None, h=None, **kw):
    cx = cx or BK["cx"]; top = top or BK["top"]; w = w or BK["w"]; h = h or BK["h"]
    return bucket_level(cx, top, w, h, f, **kw)


def swirl(cx, cy, r=26, turns=1.3, flip=False, col="muted", w=5):
    n = 24
    pts_ = []
    for i in range(n + 1):
        a = i / n * turns * 2 * math.pi
        rr = r * (1 - 0.7 * i / n)
        pts_.append((cx + rr * math.cos(a), cy + (-1 if flip else 1) * rr * math.sin(a)))
    return path(pts_, col, w, dur=0.4)


def report_cover(cx, cy, w=420, h=560):
    return [box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, width=9),
            path([(cx - w / 2 + 30, cy - h / 2 + 40), (cx + w / 2 - 30, cy - h / 2 + 40)], "ink", 5),
            text("The Failure\nof the Tacoma\nNarrows Bridge", cx, cy - 80 * w / 420, int(40 * w / 420)),
            path([(cx - w / 2 + 30, cy + 40 * w / 420), (cx + w / 2 - 30, cy + 40 * w / 420)], "ink", 5),
            text("report to the\nFederal Works Agency", cx, cy + 110 * w / 420, int(28 * w / 420), "muted")]
