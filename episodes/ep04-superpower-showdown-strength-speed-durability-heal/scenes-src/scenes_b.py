from lib import *  # noqa
from scenes_a import brickwall, chunks, SX, SY, SH

ORDER0 = ["strength", "speed", "durability", "regeneration"]


def person(x, y, h=140, turned=False, color="ink"):
    """tiny crowd member, feet at (x, y). turned = looking right"""
    hr = h * 0.13
    neck = y - h * 0.78
    hip = y - h * 0.42
    out = [path([(x, neck), (x, hip)], color, 5), circ(x, neck - hr, hr, width=5, color=color, allow_overlap=True),
           path([(x - h * 0.2, neck + h * 0.2), (x, neck + h * 0.06), (x + h * 0.2, neck + h * 0.2)], color, 5),
           path([(x - h * 0.15, y), (x, hip), (x + h * 0.15, y)], color, 5)]
    ey = neck - hr * 1.05
    if turned:
        out += [circ(x + hr * 0.45, ey, 2.5, width=5, color=color, allow_overlap=True),
                path([(x + hr, ey + 3), (x + hr * 1.4, ey + hr * 0.4), (x + hr, ey + hr * 0.45)], color, 4)]
    else:
        out += [circ(x - hr * 0.35, ey, 2.5, width=5, color=color, allow_overlap=True), circ(x + hr * 0.35, ey, 2.5, width=5, color=color, allow_overlap=True)]
    return out


# ============================================================ p010 car lift
s = S("p010")
tl = s.c("word:13")
sx, sh = 640, 380
s.add(sam(sx, 850, sh, [("grab", "smile"), ("lift", "surprised")], [0.2, tl + 0.15]))
s.add(sspark(sx, 850, sh, [(0.4, 1.0), (tl, 1.5)]))
s.add(car(885, 850, 340), at=0.5, until=tl)
s.tween(lambda v: car(v[0], v[1], 340), [885, 850], [640, 432], tl, tl + 0.9, 0.07)
t_st = s.w("like a shopping bag")
s.add(stars(sx, 520, 250, 6, 16, "ink"), at=t_st)
s.add(stars(sx, 520, 300, 6, 12, "ink", 0.5), at=t_st + 0.25)

# ============================================================ p011 punch the wall
s = S("p011")
tp, tc, tr, tpod = s.c("word:5"), s.c("word:10"), s.c("word:16"), s.w("For now")
wx0, wx1, wy0 = 800, 1060, 400
s.add(sam(620, 850, 380, [("stand", "smile"), ("point_right", "smile")], [0.2, tp - 0.15], until=tpod))
s.add(sspark(620, 850, 380, [(0.4, 1.0), (tp, 1.3)], until=tpod))
s.add(brickwall(wx0, wy0, wx1, 850, 8, bw=80), at=0.3, until=tr)
s.add(burst(wx0, 566, 25, 70, 6, "ink", 7, 0.5), at=tp, until=tp + 0.5)
CR = [[(930, 560), (900, 520), (940, 480), (905, 440)], [(930, 560), (975, 590), (950, 640), (1000, 690)],
      [(930, 560), (880, 600), (905, 660), (860, 720)], [(930, 560), (990, 520), (1020, 470)]]
for i, pts_ in enumerate(CR):
    s.add(path(pts_, "ink", 5), at=tc + 0.25 * i, until=tr, dur=0.5)
s.add(burst(930, 600, 120, 260, 12, "muted", 7, 0.1), at=tr, until=tr + 0.5)
s.snap([(tr + 0.1 * i, chunks(930, 625, 260, 450, i / 4)) for i in range(5)], until=tpod)
# podium: strength sits on top with a small orange glow
s.add(podium_cols(), at=tpod)
s.add(sam(SX, SY, SH, [("stand", "smile")], at=tpod))
s.add(sspark(SX, SY, SH, [(tpod, 1.3)]))
s.add(pboxes(ORDER0, glow=("strength",)), at=tpod + 0.2)
cx, yb = ppos(0)
s.add(burst(cx, yb - 42, 70, 105, 7, "accent", 6, 0.5), at=tpod + 0.6, until=tpod + 1.6)

# ============================================================ p012 the catch: hand breaks
s = S("p012")
tb = s.c("word:37")
t_force, t_hand, t2 = s.w("The force keeps"), s.w("Sam's hand does"), s.w("So at full power")
s.add(text("force", 1310, 130, 48), at=t_force, until=t2)
s.tween(lambda v: [box(1250, 820 - v, 1370, 820, width=8)], 40, 640, t_force, t_force + 3.0, 0.12, hold_until=t2, ease=False)
s.add(fist(600, 770, 1.0), at=t_hand, until=t2)
s.add(text("hand", 600, 690, 48), at=t_hand + 0.2, until=t2)
# beat 2
s.add(sam(380, 850, 380, [("stand", "smile"), ("point_right", "smile")], [t2, s.w("the punch lands")]))
s.add(sspark(380, 850, 380, [(t2 + 0.3, 1.0), (tb, 0.5), (tb + 0.4, 0.9), (tb + 0.8, 0.45)]))
s.add(circ(1060, 470, 235, width=7, color="muted"), at=t2 + 0.2, dur=0.7)
s.add(path([(540, 565), (830, 480)], "muted", 4), at=t2 + 0.2)
s.add(fist(1060, 480, 4.2, "ink", 7), at=t2 + 0.8)
s.add(zigzag(950, 330, 1170, 620, 6, 26, "ink", 12, dur=0.15), at=tb)
s.add(burst(1060, 480, 150, 215, 10, "ink", 7, 0.1), at=tb, until=tb + 0.6)

# ============================================================ p013 leg problem + cold + wobble
s = S("p013")
tj, tcold, tpod = s.c("word:3"), s.w("And a cold"), s.w("Strength is still")
tw = s.c("88%")
SX2 = 360
s.add(sam(SX2, 850, 380, [("stand", "smile")], at=0.2, until=tj))
s.add(sspark(SX2, 850, 380, [(0.4, 1.0)], until=tcold))
def jump(v):
    y = 850 - 330 * math.sin(math.pi * v)
    return sam(SX2, y, 380, [("lift", "surprised")] if 0 < v < 1 else [("sit", "surprised")]) + [sp(SX2, y, 380, 1.2)]
tl_ = tj + 1.15
s.tween(jump, 0.001, 0.999, tj, tj + 1.1, 0.06, ease=False, hold_until=tl_)
# Sam folds on landing
s.add(sam(SX2, 850, 380, [("sit", "surprised"), ("shrug", "none")], [tl_, s.w("hold back")], until=tcold))
s.add(sspark(SX2, 850, 380, [(tl_, 0.6), (tl_ + 0.5, 1.0)], until=tcold))
s.add(burst(SX2 - 90, 845, 30, 80, 5, "ink", 6, math.pi), at=tl_, until=tl_ + 0.5)
s.add(burst(SX2 + 90, 845, 30, 80, 5, "ink", 6, 0), at=tl_, until=tl_ + 0.5)
# cold: a germ Sam cannot grab
s.add(sam(SX2, 850, 380, [("point_right", "surprised")], at=tcold, until=tpod))
s.add(sspark(SX2, 850, 380, [(tcold, 1.0)], until=tpod))
s.add(germ(780, 640, 64), at=tcold + 0.2, until=tpod)
s.add(path([(740, 760), (820, 760)], "muted", 5), at=tcold + 0.2, until=tpod)
s.add(text("?", 780, 470, 130, "accent"), at=tcold + 0.8, until=tpod)
# podium: strength wobbles
s.add(podium_cols(), at=tpod)
s.add(sam(SX, SY, SH, [("stand", "smile")], at=tpod))
s.add(sspark(SX, SY, SH, [(tpod, 1.0)]))
s.add([pbox(n, *ppos(r)) for r, n in enumerate(ORDER0) if r], at=tpod + 0.2)
cx, yb = ppos(0)
frames = [(tpod + 0.2, [pbox("strength", cx, yb)])]
for i in range(18):
    frames.append((round(tw + 0.07 * i, 3), [pbox("strength", cx + (9 if i % 2 else -9), yb - (3 if i % 3 == 0 else 0))]))
frames.append((tw + 0.07 * 18, [pbox("strength", cx, yb)]))
s.snap(frames)

# ============================================================ p014 speed: bus
s = S("p014")
tz = s.c("word:8")
s.add(ground(40, 1880, 850), at=0.1)
s.add(path([(930, 590), (1850, 590)], "muted", 5), at=0.2)
CROWD = [1020, 1180, 1340, 1500, 1660]
for x in CROWD:
    s.add(person(x, 590, 150), at=0.8, until=tz + 1.0)
    s.add(person(x, 590, 150, turned=True), at=tz + 1.0)
s.tween(lambda v: bus(v - 280, v + 280, 850), 430, 640, 0.3, s.end - 0.3, 0.15, ease=False)
def streak(x):
    out = [man(x, 850, 380, "walk", "smile")]
    for k in (1, 2, 3):
        out.append(man(x - 70 * k, 850, 380, "walk", "none", color="muted", face=False, allow_overlap=True))
    return out + mlines(x - 330, 640, 4, 230, 40)
s.tween(streak, 380, 1750, tz, tz + 0.8, 0.05, hold_until=tz + 0.85, ease=False)
s.add(text("a blur", 560, 330, 60, "muted"), at=s.w("only sees a blur"))
s.add(mlines(520, 420, 3, 120, 30, "muted", 5, 1), at=s.w("only sees a blur"))

# ============================================================ p015 explosion behind
s = S("p015")
tb_, tw_ = s.c("word:4"), s.c("word:7")
s.add(sam(700, 850, 380, [("walk", "smile")], at=0.2, until=tw_))
s.add(sspark(700, 850, 380, [(0.4, 1.3)], until=tw_))
s.snap([(tb_, [star(340, 650, 80, 170, 9, "ink", 9), star(340, 650, 40, 85, 8, "muted", 7)]),
        (tb_ + 0.25, [star(340, 650, 110, 230, 10, "ink", 9), star(340, 650, 55, 120, 8, "muted", 7)]),
        (tb_ + 0.5, [star(340, 650, 130, 270, 10, "ink", 9), star(340, 650, 65, 140, 8, "muted", 7)]),
        (tw_ + 0.3, [circ(300, 700, 90, width=6, color="muted"), circ(380, 600, 70, width=6, color="muted"), circ(330, 520, 55, width=6, color="muted")])])
def walkaway(x):
    return [man(x, 850, 380, "walk", "smile")] + [sp(x, 850, 380, 1.3)] + mlines(x - 180, 640, 3, 150, 36)
s.tween(walkaway, 700, 1680, tw_, s.end - 0.2, 0.1, ease=False)

# ============================================================ p016 lamp post
s = S("p016")
th_, tt_, tlamp = s.c("word:29"), s.c("word:33"), s.w("a lamp post")
def runner(x):
    return [man(x, 850, 380, "walk", "smile")] + [sp(x, 850, 380, 1.2)] + mlines(x - 190, 640, 3, 170, 36)
s.tween(runner, 250, 1395, 0.3, th_, 0.1, hold_until=th_, ease=False)
s.add(ground(40, 1880, 850), at=0.1)
s.snap([(tlamp, lamp(1440, 850, 0.0)), (th_ + 0.05, lamp(1440, 850, 0.12)), (th_ + 0.25, lamp(1440, 850, 0.07)), (th_ + 0.45, lamp(1440, 850, 0.12))], until=tt_ - 0.3)
s.tween(lambda v: lamp(1440, 850, v), 0.12, 1.0, tt_ - 0.3, tt_ + 0.4, 0.06)
s.add(man(1395, 850, 380, "stand", "surprised"), at=th_)
s.add(sspark(1395, 850, 380, [(th_, 0.5), (th_ + 0.35, 1.0), (th_ + 0.7, 0.4), (th_ + 1.05, 1.0), (th_ + 1.4, 0.45), (th_ + 1.9, 1.0), (tt_, 0.4)]))
s.snap([(th_ + 0.12 * i, stars(1395, 520, 110, 4, 14, "ink", i * 0.8)) for i in range(14)])

# ============================================================ p017 locked door
s = S("p017")
tk, tsl, tpod = s.c("word:19"), s.c("90%"), s.w("Speed is still")
s.add(door(1200, 250, 1560, 850), at=0.3, until=tpod)
def skid(x):
    return [man(x, 850, 380, "walk", "smile")] + [sp(x, 850, 380, 1.0)] + mlines(x - 190, 640, 3, 170, 36)
tsam = s.w("Sam skids")
s.tween(skid, 250, 1040, tsam, tk, 0.08, ease=False, hold_until=tk)
def bounce(x):
    return [man(x, 850, 380, "stand", "surprised")] + [sp(x, 850, 380, 0.8)]
s.tween(bounce, 1040, 900, tk, tk + 0.5, 0.07, hold_until=tpod)
s.add(burst(1170, 560, 30, 80, 7, "ink", 7, 0.3), at=tk, until=tk + 0.5)
s.add(padlock(1380, 520, 2.6, "ink", 10), at=tk + 0.4, until=tpod)
s.add(podium_cols(), at=tpod)
s.add(sam(SX, SY, SH, [("stand", "smile")], at=tpod))
s.add(sspark(SX, SY, SH, [(tpod, 1.0)]))
s.add(pboxes(ORDER0), at=tpod + 0.2, until=tsl)
o1, o2 = ["strength", "speed", "durability", "regeneration"], ["strength", "durability", "speed", "regeneration"]
p1, p2 = pos_of(o1), pos_of(o2)
def movefn(v):
    out = []
    for n in o1:
        a, b = p1[n], p2[n]
        out.append(pbox(n, a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v - (math.sin(math.pi * v) * 40 if n == "speed" else 0)))
    return out
s.tween(movefn, 0.0, 1.0, tsl, tsl + 0.8, 0.06)

# ============================================================ p018 durability: car crash
s = S("p018")
th_, tcl = s.c("word:9"), s.c("word:14")
SDX = 1250
s.add(sam(SDX, 850, 380, [("stand", "smile"), ("shrug", "none")], [0.2, tcl], lw=1.5))
s.add(sspark(SDX, 850, 380, [(0.4, 1.0)]))
s.add(ground(40, 1880, 850), at=0.1)
s.tween(lambda v: car(v, 850, 340), 190, 1015, 0.4, th_, 0.08, ease=False, hold_until=th_)
s.tween(lambda v: car(1015, 850, 340, v), 0.0, 1.0, th_, th_ + 0.8, 0.07)
s.add(burst(1195, 700, 40, 110, 9, "ink", 8, 0.2), at=th_, until=th_ + 0.5)
s.add([path([(SDX + 60, 560), (SDX + 90, 535)], "muted", 5), path([(SDX + 85, 575), (SDX + 120, 560)], "muted", 5), path([(SDX + 50, 540), (SDX + 70, 505)], "muted", 5)], at=tcl, until=tcl + 1.5)

# ============================================================ p019 strolls away; hazards bounce off
s = S("p019")
tf, tfa, tbl, tw3 = s.w("Fire"), s.w("falls"), s.w("blades"), s.c("word:3")
s.add(ground(40, 1880, 850), at=0.1)
s.add(car(480, 850, 340, 1.0), at=0.1)
s.snap([(0.3, [circ(560, 540, 40, width=6, color="muted")]), (1.0, [circ(560, 540, 40, width=6, color="muted"), circ(600, 470, 55, width=6, color="muted")]),
        (2.0, [circ(560, 540, 40, width=6, color="muted"), circ(600, 470, 55, width=6, color="muted"), circ(570, 380, 70, width=6, color="muted")])])
def stroll(x):
    return [man(x, 850, 380, "walk", "smile", lw=1.5)] + [sp(x, 850, 380, 1.0)]
s.tween(stroll, 640, 1000, tw3, tf, 0.1, ease=False, hold_until=tf)
s.add(sam(1000, 850, 380, [("stand", "smile")], at=tf, lw=1.5))
s.add(sspark(1000, 850, 380, [(tf, 1.0), (s.pct(75), 1.35)]))
s.add(flame(760, 800, 1.1), at=tf)
s.add(arrow((820, 700), (900, 640), "muted", 6, 24), at=tf + 0.5)
anv = lambda cx, cy: [path([(cx - 70, cy - 30), (cx + 70, cy - 30), (cx + 40, cy), (cx + 40, cy + 20), (cx + 70, cy + 40), (cx - 70, cy + 40), (cx - 40, cy + 20), (cx - 40, cy), (cx - 70, cy - 30)], "ink", 8)]
s.snap([(tfa, anv(1000, 170)), (tfa + 0.15, anv(1000, 230)), (tfa + 0.3, anv(1000, 290)), (tfa + 0.45, anv(1030, 250)), (tfa + 0.6, anv(1090, 330)), (tfa + 0.75, anv(1180, 450)), (tfa + 0.9, anv(1260, 640)), (tfa + 1.05, anv(1300, 790))])
s.add(burst(1000, 410, 50, 100, 5, "ink", 6, -1.57 - 0.8), at=tfa + 0.3, until=tfa + 0.8)
s.add([path([(1400, 650), (1260, 650)], "ink", 9), path([(1400, 620), (1400, 680)], "ink", 9), path([(1410, 650), (1560, 650)], "ink", 14)], at=tbl)
s.add(arrow((1330, 590), (1260, 590), "muted", 6, 24), at=tbl + 0.4)
s.add(burst(1120, 640, 20, 60, 4, "ink", 6, -0.8), at=tbl + 0.5, until=tbl + 1.2)

# ============================================================ p020 three hammers
s = S("p020")
tcs = [s.c("word:7"), s.c("word:10"), s.c("word:13")]
HX = 1150
s.add(sam(HX, 850, 380, [("stand", "smile"), ("think", "surprised")], [0.2, s.w("Sam just yawns")], lw=1.5))
s.add(sspark(HX, 850, 380, [(0.4, 1.0)]))
def hammer2(k, sc):
    """pivot to the left; k 0 raised .. 1 hits Sam"""
    L = 330 * sc
    gx, gy = HX - 60 - L * math.cos(math.radians(-6)), 690 - L * math.sin(math.radians(-6)) * 1 + 0
    th = math.radians(-75 + 69 * k)
    ex, ey = gx + L * math.cos(th), gy + L * math.sin(th)
    ux, uy = math.cos(th), math.sin(th)
    nx, ny = -uy, ux
    a, b = 75 * sc, 48 * sc
    head = [(ex + nx * b - ux * 0, ey + ny * b), (ex + ux * a * 1.2 + nx * b, ey + uy * a * 1.2 + ny * b), (ex + ux * a * 1.2 - nx * b, ey + uy * a * 1.2 - ny * b),
            (ex - nx * b, ey - ny * b), (ex + nx * b, ey + ny * b)]
    return [path([(gx, gy), (ex, ey)], "ink", 9 * max(0.7, sc)), path(head, "ink", 9 * max(0.7, sc))]
for tc_, sc in zip(tcs, (1.0, 0.78, 0.55)):
    fr = [(tc_ - 0.5, hammer2(0.0, sc)), (tc_ - 0.35, hammer2(0.35, sc)), (tc_ - 0.2, hammer2(0.75, sc)), (tc_ - 0.07, hammer2(1.0, sc))]
    s.snap(fr, until=tc_ + 0.8)
    s.add(burst(HX - 40, 640, 30 * sc, 85 * sc, 7, "ink", 7, 0.3), at=tc_, until=tc_ + 0.5)
s.add(text("yawn", 1380, 430, 52, "muted"), at=s.w("Sam just yawns") + 0.3)
