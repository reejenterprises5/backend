from lib import *  # noqa
from scenes_a import SX, SY, SH
from scenes_c import ORDER2, lid

ORDER3 = ["regeneration", "durability", "strength", "speed"]


def q_icons(cx, ys):
    f = [lambda y: fist(cx, y, 1.2), lambda y: bodyicon(cx, y, 110),
         lambda y: [box(cx - 45, y - 32, cx + 45, y + 38, width=6), padlock(cx, y + 4, 0.8)],
         lambda y: calendar(cx, y, 100, 90, "1", size=40, width=5), lambda y: thermo(cx, y - 10, 0.9)]
    return [fn(y) for fn, y in zip(f, ys)]


# ============================================================ p031 regeneration hops to the front
s = S("p031")
tq, tfirst = s.w("run through"), s.w("First, what")
s.add(podium_cols(), at=0.1, until=tq - 0.4)
for r, n in enumerate(ORDER2):
    if n != "regeneration":
        s.add(pbox(n, *ppos(r)), at=0.2, until=tq - 0.4)
rx, ry = ppos(3)
s.add(pbox("regeneration", rx, ry), at=0.2, until=0.8)
def hop(v):
    x = rx + (960 - rx) * v
    y = ry + (330 - ry) * v - abs(math.sin(v * math.pi * 4)) * 70
    k = 1 + 0.6 * v
    w, h = 214 * k, 66 * k
    legs = []
    ph = int(v * 16) % 2
    for dx in (-w * 0.25, w * 0.25):
        legs.append(path([(x + dx, y), (x + dx + (10 if ph else -10), y + 34)], "muted", 6, dur=0.0001))
    return [box(x - w / 2, y - h, x + w / 2, y, "regeneration", int(30 * k), color="muted", width=7)] + legs
s.tween(hop, 0.0, 1.0, 0.8, tq - 0.5, 0.08, ease=False, hold_until=tq - 0.4)
bx = 440
s.add(box(bx - 175, 440, bx + 175, 560, "regeneration", 40, color="muted", width=8), at=tq - 0.4)
clip, ys, (cx0, cx1) = clipboard(1200, 60, 860, 620, 5)
s.add(clip, at=tq)
for i, y in enumerate(ys):
    s.add(box(1020 - 30, y - 30, 1020 + 30, y + 30, width=6), at=tq + 0.15 * i)
s.add(q_icons(1340, ys), at=tq + 0.4)
s.add(arrow((640, 500), (780, 500), "ink", 7, 28), at=tq + 0.8)
s.add([box(1020 - 30, ys[0] - 30, 1020 + 30, ys[0] + 30, width=9, color="accent"), tick(1020, ys[0], 24)], at=tfirst)

# ============================================================ p032 the bone mends
s = S("p032")
tb, tm, tsp = s.c("word:5"), s.c("word:12"), s.c("word:21")
sx, sh = 560, 440
s.add(sam(sx, 850, sh, [("stand", "smile"), ("stand", "surprised"), ("stand", "smile")], [0.2, tb, tsp]))
s.add(sspark(sx, 850, sh, [(0.4, 0.8), (tb, 0.5), (tsp, 1.7)]))
arm = (sx + 0.111 * sh, 850 - 0.75 * sh + 0.275 * sh)
s.add(circ(1280, 470, 250, width=7, color="muted"), at=0.5, dur=0.7)
s.add(path([(arm[0] + 14, arm[1] - 10), (1030, 500)], "muted", 4), at=0.5)
s.add([path([(1100, 410), (1460, 410)], "ink", 7), path([(1100, 530), (1460, 530)], "ink", 7)], at=0.9)
def bone(a, nd=0):
    cx, cy = 1280, 470
    dy = 16 * a
    pts_ = [(cx - 170, cy - dy), (cx - 40, cy - dy), (cx - 12, cy - 46 * a), (cx + 12, cy + 46 * a), (cx + 40, cy + dy), (cx + 170, cy + dy)]
    out = [path(pts_, "ink", 14, dur=0.0001)]
    for i in range(nd):
        out.append(circ(cx - 40 + 80 * (i / 7), cy + (i - 3.5) * 3 * a, 8, width=16, color="accent", allow_overlap=True, dur=0.0001))
    return out
s.add(bone(0.0), at=0.9, until=tb)
s.add(bone(1.0), at=tb, until=tm)
s.add(burst(1280, 470, 60, 120, 7, "ink", 7, 0.2), at=tb, until=tb + 0.6)
s.tween(lambda v: bone(1 - v, int(8 * v + 0.3)), 0.0, 1.0, tm, tsp, 0.2, ease=False, hold_until=None)
s.add(burst(sx, 850 - 0.62 * sh, 70, 120, 10, "accent", 6, 0.1), at=tsp, until=tsp + 1.0)

# ============================================================ p033 stuck in the box, still going
s = S("p033")
tl_, tscuff, twait, tnote = s.c("word:5"), s.w("It cannot"), s.w("wait there whole"), s.w("so long as")
bx0, bx1, by0 = 660, 1260, 300
s.add(box(bx0, by0, bx1, 850, width=9), at=0.2)
s.add(man(960, 850, 330, "stand", "smile"), at=0.3, until=tl_ + 0.5)
s.add(spark(960, 850 - 0.62 * 330, 0.11 * 330 * 0.8), at=0.4, until=tl_ + 0.5)
s.snap([(tl_ - 0.45, lid(bx0, bx1, 110)), (tl_ - 0.3, lid(bx0, bx1, 190)), (tl_ - 0.15, lid(bx0, bx1, 260)), (tl_, lid(bx0, bx1, by0 - 6))])
s.add(man(960, 850, 330, "sit", "none"), at=tl_ + 0.5)
s.add(sspark(960, 850, 330, [(tl_ + 0.5, 0.8)]))
hx, hy = 960 - 0.197 * 330, 850 - 0.75 * 330 + 0.341 * 330
s.add([path([(hx - 10, hy - 10), (hx + 10, hy + 10)], "ink", 4), path([(hx + 10, hy - 10), (hx - 10, hy + 10)], "ink", 4)], at=tscuff, until=twait + 1.0)
s.add(dot(hx, hy, 10), at=twait, until=twait + 1.4)
s.add(text("stuck, but\nstill going", 1560, 520, 48), at=tnote)

# ============================================================ p034 the cold is repaired
s = S("p034")
tsn, tm, tstr = s.c("word:6"), s.c("word:14"), s.pct(80)
tcall = s.w("The cold is")
bed_scene(s, [("think", "none"), ("cheer", "smile")], [0.3, tstr], [(0.5, 0.5), (tm, 0.8), (tm + 3.0, 1.0), (tstr, 1.4)])
s.add(box(842, 565, 884, 607, width=5, allow_overlap=True), at=0.4, until=tstr)
s.add(burst(850, 520, 50, 100, 5, "ink", 6, -0.5), at=tsn, until=tsn + 0.7)
s.add(text("achoo!", 1000, 450, 52, "muted"), at=tsn + 0.1, until=tsn + 1.8)
s.add(circ(1400, 470, 210, width=7, color="muted"), at=tcall - 0.5, dur=0.7)
s.add(path([(800, 647), (1190, 480)], "muted", 4), at=tcall - 0.5)
GP = [(1300, 400), (1500, 380), (1440, 570)]
for i, (gx, gy) in enumerate(GP):
    s.add(germ(gx, gy, 30), at=tcall - 0.3, until=tm + 1.0 + 1.2 * i)
s.add(spark(1400, 470, 30), at=tcall - 0.3)
def drift(v):
    out = []
    for k in range(6):
        px = 1260 + 280 * v + 30 * math.sin(k * 2.0 + v * 6)
        py = 400 + 30 * k + 20 * math.sin(k + v * 8)
        out.append(dot(px, py, 7))
    return out
s.tween(drift, 0.0, 1.0, tm, tm + 3.8, 0.12, ease=False, hold_until=tm + 3.9)

# ============================================================ p035 a hundred years, Sam stays the same
s = S("p035")
tf0, tm2, tsl = s.c("word:7"), s.c("word:17"), s.w("so he is")
sx, sh = 640, 420
s.add(sam(sx, 850, sh, [("stand", "smile")], at=0.2))
s.add(sspark(sx, 850, sh, [(0.4, 1.0)]))
ccx, ccy = 1300, 400
s.add(calendar(ccx, ccy, 280, 320, "1"), at=0.5, until=tf0)
nums = ["1", "15", "30", "45", "60", "75", "90", "100"]
tflips = [tf0 + 0.9 * i for i in range(7)]
for i, t in enumerate(tflips):
    n0, n1 = nums[i], nums[i + 1]
    nxt = tflips[i + 1] if i + 1 < len(tflips) else None
    s.snap([(t + 0.06 * k, calendar_flip(ccx, ccy, 280, 320, n0, n1, k / 4)) for k in range(5)] + [(t + 0.35, calendar(ccx, ccy, 280, 320, n1, "ink", thick=min(i + 1, 4)))], until=nxt)
def sweep(v):
    x = sx - 150 + 300 * v
    return [dot(x, 850 - 0.12 * sh - k * 0.1 * sh, 7) for k in range(8)]
for i, t in enumerate([tm2 - 4.0, tm2 - 2.5, tm2 - 0.8, tm2 + 0.9, tm2 + 2.5]):
    if t > 1.0:
        s.tween(sweep, 0.0, 1.0, t, t + 0.9, 0.09, hold_until=t + 0.95, ease=False)
s.add(text("still going", sx, 340, 58, "accent"), at=tsl)

# ============================================================ p036 the pattern
s = S("p036")
ta = [s.w("Add regeneration"), s.w("Add it to speed"), s.w("Add it to durability")]
tb2 = s.w("But add strength")
s.add(box(160, 170, 500, 830, "regeneration", 44, width=9), at=0.2)
ROWS = [250, 500, 750]
for ry_, nm in zip(ROWS, ("strength", "speed", "durability")):
    s.add(box(1380, ry_ - 60, 1720, ry_ + 60, nm, 44, width=8), at=0.4)
for ry_, t in zip(ROWS, ta):
    s.add(arrow((520, ry_ - 24), (1360, ry_ - 24), "ink", 8, 30), at=t, dur=0.7)
    s.add(tick(940, ry_ - 70, 28), at=t + 0.7)
for ry_, t in zip(ROWS, (tb2, tb2 + 1.0, tb2 + 2.0)):
    s.add(arrow((1360, ry_ + 24), (520, ry_ + 24), "muted", 8, 30), at=t, dur=0.6)
    s.add(xmark(940, ry_ + 24, 20, "ink", 9), at=t + 0.6)

# ============================================================ p037 training wears the body
s = S("p037")
t3, tr_, tw = s.w("The other three"), s.w("but regeneration"), s.w("repairs the wear")
s.add(text("the other three", 420, 100, 46), at=t3)
s.add(man(420, 850, 220, "stand", "smile", face=True), at=0.2)
s.add(text("regeneration", 1400, 100, 46), at=tr_)
s.add(man(1400, 850, 220, "stand", "smile"), at=0.2)
def bars3(h):
    return [box(330 + 80 * i, 630 - h, 390 + 80 * i, 630, width=7, allow_overlap=True) for i in range(3)]
s.tween(bars3, 20, 400, t3 + 0.3, t3 + 3.5, 0.15, ease=False, hold_until=None)
for i, (a, b) in enumerate([((395, 700), (445, 740)), ((410, 760), (440, 800)), ((385, 790), (430, 830))]):
    s.add(zigzag(a[0], a[1], b[0], b[1], 4, 10, "ink", 6, dur=0.2), at=t3 + 1.2 + 1.0 * i)
s.tween(lambda h: [box(1370, 630 - h, 1430, 630, width=7, allow_overlap=True)], 20, 400, tr_ + 0.2, tr_ + 3.2, 0.15, ease=False, hold_until=None)
for i, (dx, dy) in enumerate([(-45, 700), (45, 700), (-50, 770), (50, 770), (-40, 830), (40, 830)]):
    s.add(dot(1400 + dx, dy, 8), at=tw + 0.4 * i)

# ============================================================ p038 honest limits
s = S("p038")
th_ = s.c("word:7")
tn = [s.w("nothing left"), s.w("It also needs"), s.w("pain still")]
sx, sh = 1350, 380
s.add(man(sx, 850, sh, "stand", "smile"), at=0.2, until=th_)
s.add(sspark(sx, 850, sh, [(0.4, 1.0)], until=None))
s.snap([(th_, burst(sx, 640, 40, 140, 12, "ink", 9, 0.1) + burst(sx, 640, 150, 260, 12, "ink", 6, 0.3)),
        (th_ + 0.25, burst(sx, 640, 80, 220, 12, "ink", 7, 0.1))], until=th_ + 0.9)
for i, (txt, t) in enumerate(zip(("total destruction", "food, air, time", "pain first"), tn)):
    y = 280 + 170 * i
    s.snap([(t + 0.07 * k, [box(220 - 100 * (1 - k / 5), y - 45, 700 - 100 * (1 - k / 5), y + 45, txt, 42, width=7)]) for k in range(6)])

# ============================================================ p039 the podium flips
s = S("p039")
tsh, tw_ = s.c("word:5"), s.c("word:9")
s.add(podium_cols(), at=0.1)
s.add(pboxes(ORDER2), at=0.2, until=tsh)
mid = ["strength", "regeneration", "durability", "speed"]
def shuffle(a, b, t0, t1, lift, hold):
    pa, pb = pos_of(a), pos_of(b)
    def fn(v):
        out = []
        for n in ORDER2:
            xa, ya = pa[n]; xb, yb_ = pb[n]
            out.append(pbox(n, xa + (xb - xa) * v, ya + (yb_ - ya) * v - math.sin(math.pi * v) * lift.get(n, 30), big=(n == "regeneration" and v > 0.5)))
        return out
    s.tween(fn, 0.0, 1.0, t0, t1, 0.06, hold_until=hold)
shuffle(ORDER2, mid, tsh, tsh + 1.1, {"strength": 90, "durability": 40, "speed": 60, "regeneration": 120}, tw_ - 1.3)
def rise(v):
    pa, pb = pos_of(mid), pos_of(ORDER3)
    out = []
    for n in ORDER2:
        xa, ya = pa[n]; xb, yb_ = pb[n]
        out.append(pbox(n, xa + (xb - xa) * v, ya + (yb_ - ya) * v - math.sin(math.pi * v) * (140 if n == "regeneration" else 20), big=(n == "regeneration"), glow=(n == "regeneration" and v > 0.95)))
    return out
s.tween(rise, 0.0, 1.0, tw_ - 1.3, tw_, 0.06, hold_until=None)
s.add(text("regeneration", 960, 260, 100, "accent"), at=tw_)
cx, yb = ppos(0)
s.add(burst(cx, yb - 42, 70, 110, 8, "accent", 6, 0.3), at=tw_, until=tw_ + 1.2)
s.add(sam(SX, SY, SH, [("stand", "smile"), ("cheer", "smile")], [0.3, s.w("It's the one")]))
s.add(sspark(SX, SY, SH, [(0.5, 1.0), (s.w("It's the one"), 1.5)]))

# ============================================================ p040 outro
s = S("p040")
s.add(sam(960, 850, 440, [("stand", "smile"), ("wave", "smile")], [0.2, s.pct(40)]))
s.add(sspark(960, 850, 440, [(0.3, 1.5)]))
