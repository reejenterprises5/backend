from lib import *  # noqa
from scenes_a import SX, SY, SH

ORDER1 = ["strength", "durability", "speed", "regeneration"]
ORDER2 = ["durability", "strength", "speed", "regeneration"]


def hatch(x0, y0, x1, y1, step=46, color="muted", width=3):
    out = []
    x = x0 - (y1 - y0)
    while x < x1:
        a, b = (x, y1), (x + (y1 - y0), y0)
        if a[0] < x0:
            a = (x0, y1 - (x0 - a[0]))
        if b[0] > x1:
            b = (x1, y0 + (b[0] - x1))
        if a[0] < b[0]:
            out.append(path([a, b], color, width, dur=0.0001))
        x += step
    return out


def lid(x0, x1, y, color="ink"):
    return [path([(x0 - 14, y), (x1 + 14, y)], color, 14, dur=0.0001), path([(x0 - 14, y - 22), (x0 - 14, y)], color, 8, dur=0.0001)]


# ============================================================ p021 sealed in a box
s = S("p021")
tout, tno, tlid = s.w("Durability only"), s.w("So what if"), s.c("word:26")
s.add(sam(1100, 850, 380, [("stand", "smile")], at=0.2, until=tno, lw=1.5))
s.add(sspark(1100, 850, 380, [(0.4, 1.0)], until=tno))
for k in range(3):
    s.add(arrow((420, 520 + k * 90), (860, 520 + k * 60), "muted", 8, 30), at=tout + 0.3 * k, until=tno)
    s.add(burst(900, 540 + k * 70, 20, 55, 4, "ink", 6, -1.2), at=tout + 0.7 + 0.3 * k, until=tno)
s.add(label("from outside", 600, 350, size=48), at=tout + 0.2, until=tno)
bx0, bx1, by0 = 700, 1220, 420
s.add(box(bx0, by0, bx1, 850, width=9), at=tno)
s.add(hatch(bx0 + 6, by0 + 6, bx1 - 6, 844), at=tlid + 0.1)
s.add(man(960, 850, 300, "stand", "smile"), at=tno + 0.3, until=tlid + 0.9)
s.add(spark(960, 850 - 0.62 * 300, 0.11 * 300), at=tno + 0.4, until=tlid + 0.9)
s.snap([(tlid - 0.45, lid(bx0, bx1, 230)), (tlid - 0.3, lid(bx0, bx1, 300)), (tlid - 0.15, lid(bx0, bx1, 370)), (tlid, lid(bx0, bx1, by0 - 6))])
tsit = tlid + 0.9
s.add(man(960, 850, 290, "sit", "none"), at=tsit)
s.add(sspark(960, 850, 290, [(tsit, 0.9), (tsit + 2.0, 0.45), (tsit + 2.4, 0.9), (tsit + 2.8, 0.35), (tsit + 3.2, 0.7), (tsit + 3.6, 0.3)]))

# ============================================================ p022 durability takes first
s = S("p022")
tup, tnot = s.c("word:6"), s.w("But Sam has")
s.add(podium_cols(), at=0.1)
s.add(sam(SX, SY, 330, [("stand", "smile"), ("think", "surprised")], [0.2, tnot]))
s.add(sspark(SX, SY, 330, [(0.4, 1.0)]))
s.add([pbox(n, *ppos(r)) for r, n in enumerate(ORDER1) if n != "durability"], at=0.2, until=tup)
o1, o2 = ORDER1, ORDER2
p1, p2 = pos_of(o1), pos_of(o2)
def mv(v):
    out = []
    for n in o1:
        a, b = p1[n], p2[n]
        out.append(pbox(n, a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v - (math.sin(math.pi * v) * 50 if n == "durability" else 0), glow=(n == "durability" and v > 0.9)))
    return out
s.add(pbox("durability", *p1["durability"]), at=0.2, until=tup)
s.tween(mv, 0.0, 1.0, tup, tup + 0.9, 0.06)
cx, yb = ppos(0)
s.add(burst(cx, yb - 42, 70, 110, 8, "accent", 6, 0.3), at=tup + 0.9, until=tup + 2.0)
s.add(text("?", SX, 395, 120, "accent"), at=tnot + 0.3)

# ============================================================ p023 the scratch (regeneration, quiet)
s = S("p023")
tg, tm, tsp = s.c("word:10"), s.c("word:17"), s.c("90%")
sx, sh = 640, 450
s.add(sam(sx, 850, sh, [("stand", "smile")], at=0.2))
s.add(sspark(sx, 850, sh, [(0.4, 1.0), (tg, 0.6), (tsp, 1.0)]))
arm = (sx + 0.111 * sh, 850 - 0.75 * sh + 0.275 * sh)
s.add(path([(arm[0] - 14, arm[1] - 6), (arm[0] + 14, arm[1] + 10)], "ink", 4), at=tg)
s.add(circ(1300, 470, 230, width=7, color="muted"), at=tg + 0.2, dur=0.7)
s.add(path([(arm[0] + 20, arm[1] - 20), (1085, 450)], "muted", 4), at=tg + 0.2)
s.add([path([(1130, 400), (1470, 400)], "ink", 8), path([(1130, 540), (1470, 540)], "ink", 8)], at=tg + 0.5)
def scratch(v):
    L = 100 * (1 - v)
    out = []
    if L > 6:
        out.append(path([(1300 - L / 2, 470 - L * 0.15), (1300 + L / 2, 470 + L * 0.15)], "ink", 5, dur=0.0001))
    for i in range(int(7 * v + 0.5)):
        out.append(dot(1300 - 50 + 100 * (i / 6), 470 + (i - 3) * 3, 7))
    return out
s.add(scratch(0.0), at=tg + 0.5, until=tm, dur=0.3)
s.tween(scratch, 0.0, 1.0, tm, tsp, 0.5, hold_until=None, ease=False)

# ============================================================ p024 shrug
s = S("p024")
tmeh, tsl, twalk = s.c("word:2"), s.c("70%"), s.w("Sam walks") if False else s.pct(82)
s.add(podium_cols(), at=0.1)
s.add(sam(SX, SY, SH, [("shrug", "none")], at=0.3, until=twalk))
s.add(sspark(SX, SY, SH, [(0.5, 1.0)], until=twalk))
for r, n in enumerate(ORDER2):
    if n != "regeneration":
        s.add(pbox(n, *ppos(r)), at=0.2)
cx, yb = ppos(3)
s.add(pbox("regeneration", cx, yb - 70), at=0.2, until=tsl)
s.tween(lambda v: [pbox("regeneration", cx, yb - 70 + 70 * v)], 0.0, 1.0, tsl, tsl + 0.7, 0.06)
def leave(x):
    return [man(x, 850, 380, "walk", "surprised")] + [sp(x, 850, 380, 1.0)]
s.tween(leave, 230, 158, twalk, s.end - 0.3, 0.1, ease=False)

# ============================================================ p025 four situations
s = S("p025")
tgd, tbad = s.w("good day"), s.w("very long, very bad")
t_cards = [s.c("word:35"), s.c("word:37"), s.c("word:39"), s.c("word:42")]
s.add(sam(960, 850, 400, [("stand", "smile")], at=0.2, until=t_cards[0] - 0.1))
s.add(sspark(960, 850, 400, [(0.4, 1.0), (tbad, 0.6)], until=t_cards[0] - 0.1))
s.add(sunicon(440, 330, 50), at=tgd, until=t_cards[0] - 0.1)
s.add(cloud(1480, 330, 1.2), at=tbad, until=t_cards[0] - 0.1)
CXS = [380, 760, 1140, 1520]
for cx_, t in zip(CXS, t_cards):
    s.add(box(cx_ - 165, 120, cx_ + 165, 420, width=8), at=t)
icons = [
    lambda c: car(c - 10, 340, 230, 0.7) + [star(c + 80, 255, 30, 62, 8, "ink", 7)],
    lambda c: [box(c - 80, 220, c + 80, 360, width=7), padlock(c, 285, 1.4)],
    lambda c: [circ(c, 270, 75, width=7), circ(c - 20, 258, 4, width=8), circ(c + 20, 258, 4, width=8), path([(c - 25, 295), (c, 285), (c + 25, 295)], "ink", 5)] + [path([(c + 70 + k * 10, 250 + k * 25), (c + 105 + k * 10, 250 + k * 25)], "ink", 5) for k in range(3)],
    lambda c: calendar(c, 280, 140, 150, "100", size=50, width=6),
]
for c_, t, ic in zip(CXS, t_cards, icons):
    s.add(ic(c_), at=t + 0.2)
tready = t_cards[3] + 0.6
for x, nm in zip((560, 960, 1360), ("strong", "fast", "tough")):
    s.add(man(x, 760, 240, "stand", "smile", **({"lw": 1.5} if nm == "tough" else {})), at=tready)
    s.add(spark(x, 760 - 0.62 * 240, 0.11 * 240), at=tready + 0.2)
    s.add(text(nm, x, 815, 44, "muted"), at=tready + 0.3)

# ============================================================ p026 the crash
s = S("p026")
tc0, tspk = s.c("word:3"), s.c("92%")
tb_, tw_, td_ = s.w("wrecks its own hand"), s.w("slams into a wall"), s.w("Durability walks")
XS = [480, 960, 1440]
s.add(sam(XS[0], 850, 360, [("stand", "smile"), ("wave", "surprised")], [0.3, tb_], at=0.3))
s.add(sspark(XS[0], 850, 360, [(0.5, 1.0), (tspk, 0.3)]))
s.add(sam(XS[1], 850, 360, [("stand", "smile")], until=tw_, at=0.3))
s.add(sspark(XS[1], 850, 360, [(0.5, 1.0)], until=tw_))
s.add(box(1110, 400, 1170, 850, width=9, allow_overlap=True), at=tw_ - 0.5)
s.tween(lambda x: [man(x, 850, 360, "stand", "surprised"), sp(x, 850, 360, 1.0)], 960, 1050, tw_, tw_ + 0.4, 0.06, hold_until=tw_ + 0.45)
s.add(man(1050, 850, 360, "stand", "surprised"), at=tw_ + 0.45)
s.add(sspark(1050, 850, 360, [(tw_ + 0.45, 1.0), (tspk, 0.3)]))
s.add(sam(XS[2], 850, 360, [("stand", "smile")], until=td_, at=0.3, lw=1.5))
s.add(sspark(XS[2], 850, 360, [(0.5, 1.0)], until=td_))
def dwalk(x):
    return [man(x, 850, 360, "walk", "smile", lw=1.5), sp(x, 850, 360, 1.0)]
s.tween(dwalk, 1440, 1680, td_, td_ + 2.2, 0.1, ease=False, hold_until=td_ + 2.3)
s.add(man(1680, 850, 360, "stand", "smile", lw=1.5), at=td_ + 2.3)
s.add(sspark(1680, 850, 360, [(td_ + 2.3, 1.0)]))
for x, nm in zip(XS, ("strong", "fast", "tough")):
    s.add(text(nm, x, 440, 44, "muted"), at=0.5)
s.add(star(960, 220, 80, 150, 10, "ink", 9), at=tc0)
s.add(text("crash", 960, 220, 56), at=tc0 + 0.2)
s.add(zigzag(XS[0] + 70, 480, XS[0] + 95, 540, 3, 12, "ink", 7, dur=0.15), at=tb_ + 0.2)
s.add(burst(XS[0] + 80, 495, 40, 75, 6, "ink", 6, 0.2), at=tb_, until=tb_ + 0.6)
s.add(burst(1110, 600, 25, 70, 7, "ink", 6, 0.1), at=tw_ + 0.3, until=tw_ + 1.0)

# ============================================================ p027 the trap
s = S("p027")
tl1, tk, tsp3 = s.c("word:6"), s.c("word:14"), s.c("92%")
CB = [560, 960, 1360]
by0 = 420
for i, cx_ in enumerate(CB):
    t = tl1 - 0.45 + 0.1 * i
    s.add(box(cx_ - 160, by0, cx_ + 160, 850, width=9), at=0.2, until=tk if i == 0 else None)
    s.add(man(cx_, 850, 250, "stand", "smile", **({"lw": 1.5} if i == 2 else {})), at=0.3, until=tk if i == 0 else None)
    s.add(spark(cx_, 850 - 0.62 * 250, 0.11 * 250), at=0.5, until=tk if i == 0 else tsp3)
    s.snap([(t, lid(cx_ - 160, cx_ + 160, 240)), (t + 0.12, lid(cx_ - 160, cx_ + 160, 320)), (t + 0.24, lid(cx_ - 160, cx_ + 160, by0 - 6))], until=tk if i == 0 else None)
# strength box splits, Sam falls out
s.add([path([(400, by0), (400, 850), (520, 850), (470, 760), (520, 690)], "ink", 9), path([(720, by0), (720, 850), (610, 850), (650, 740), (600, 650)], "ink", 9),
       path([(380, by0 - 30), (560, by0 - 120), (700, by0 - 60)], "ink", 12)], at=tk)
s.add(burst(560, 640, 70, 150, 10, "ink", 7, 0.2), at=tk, until=tk + 0.6)
s.add(man(340, 850, 250, "sit", "surprised"), at=tk + 0.5)
s.add(sspark(340, 850, 250, [(tk + 0.5, 0.8), (tsp3, 0.4)]))
s.add(sspark(960, 850, 250, [(tsp3, 0.4)]))
s.add(sspark(1360, 850, 250, [(tsp3, 0.4)]))

# ============================================================ p028 a cold, in bed
s = S("p028")
tsn, tlift, tsp4 = s.c("word:6"), s.w("Strength can't"), s.c("92%")
bsx, bsh = 780, 320
bed_scene(s, [("think", "none")], [0.3], [(0.5, 1.0), (tsp4, 0.45)])
s.add(box(842, 565, 884, 607, width=5, allow_overlap=True), at=0.4)
s.add([path([(640 + 5 * ((i % 2) * 2 - 1), 520 + i * 25), (640 - 5 * ((i % 2) * 2 - 1), 545 + i * 25)], "muted", 4) for i in range(4)], at=1.0, until=tsn)
s.add(burst(850, 520, 50, 100, 5, "ink", 6, -0.5), at=tsn, until=tsn + 0.7)
s.add(text("achoo!", 1000, 450, 52, "muted"), at=tsn + 0.1, until=tsn + 1.8)
s.add(circ(1400, 470, 210, width=7, color="muted"), at=tlift, dur=0.7)
s.add(path([(bsx + 20, 845 - 0.62 * bsh), (1190, 480)], "muted", 4), at=tlift)
s.add(germ(1300, 400, 30), at=tlift + 0.6)
s.add(germ(1500, 380, 30), at=tlift + 1.5)
s.add(germ(1440, 570, 30), at=tlift + 2.4)
s.add(spark(1400, 470, 44), at=tlift + 0.4, until=tsp4)
s.add(spark(1400, 470, 24), at=tsp4)

# ============================================================ p029 a hundred years
s = S("p029")
tf1, tf2, tf3, tspk = s.c("word:5"), s.c("word:8"), s.c("word:11"), s.c("92%")
told = s.w("Strength gets old")
ccx, ccy = 960, 380
s.add(calendar(ccx, ccy, 260, 300, "1"), at=0.3, until=tf1)
pages = [("1", "31", 0, "ink"), ("31", "66", 1, "ink"), ("66", "100", 2, "muted")]
for (n0, n1, th_, col), t in zip(pages, (tf1, tf2, tf3)):
    nxt_t = {tf1: tf2, tf2: tf3, tf3: told + 0.5}[t]
    s.snap([(t + 0.07 * i, calendar_flip(ccx, ccy, 260, 300, n0, n1, i / 4)) for i in range(5)] + [(t + 0.4, calendar(ccx, ccy, 260, 300, n1, col, thick=th_ + 1))], until=nxt_t)
tags = [(560, "stand"), (960, "stand"), (1360, "stand")]
tt = [told, told + 1.5, told + 3.0]
for (x, _), t, i in zip(tags, tt, range(3)):
    s.add(man(x, 850, 340, "stand", "none", **({"lw": 1.5} if i == 2 else {})), at=t)
    s.add(sspark(x, 850, 340, [(t + 0.2, 0.9), (tspk, 0.28)]))
    s.add(path([(x - 24, 580), (x, 650), (x + 24, 580)], "muted", 5), at=t + 0.3)
    s.add([path([(x + 44, 722), (x + 52, 850)], "ink", 7), path([(x + 44, 722), (x + 30, 712)], "ink", 7)], at=t + 0.3)

# ============================================================ p030 podium wobbles, then the question
s = S("p030")
tg2, tq = s.w("Three powers"), s.c("88%")
s.add(podium_cols(), at=0.1, until=tq)
glowset = ("strength", "durability", "speed")
def wob(i):
    out = []
    for r, n in enumerate(ORDER2):
        cx, yb = ppos(r)
        dx = (7 if (i + r) % 2 else -7)
        out.append(pbox(n, cx + dx, yb - (4 if (i + r) % 3 == 0 else 0), glow=(n in glowset and (0.9 + 0.08 * i) < tg2)))
    return out
s.add(pboxes(ORDER2, glow=glowset), at=0.2, until=0.9)
frames = [(round(0.9 + 0.08 * i, 3), wob(i)) for i in range(int((tq - 0.9) / 0.08))]
s.snap(frames, until=tq)
s.add(text("?", 960, 430, 420, "accent"), at=tq)
