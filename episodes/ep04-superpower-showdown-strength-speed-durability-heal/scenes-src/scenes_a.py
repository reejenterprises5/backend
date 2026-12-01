from lib import *  # noqa

SX, SY, SH = 230, 850, 380   # Sam's usual spot beside the podium


def brickwall(x0, y0, x1, y1, rows=7, color="ink", width=8, bw=70):
    els = [box(x0, y0, x1, y1, width=width, color=color, dur=0.4)]
    rh = (y1 - y0) / rows
    for r in range(1, rows):
        els.append(path([(x0, y0 + r * rh), (x1, y0 + r * rh)], color, 4, dur=0.3))
    for r in range(rows):
        off = 0 if r % 2 == 0 else bw / 2
        x = x0 + off + bw
        while x < x1 - 8:
            els.append(path([(x, y0 + r * rh), (x, y0 + (r + 1) * rh)], color, 4, dur=0.3))
            x += bw
    return els


CH = [(-.8, -.5, 46), (-.4, -.75, 36), (0, -.6, 52), (.4, -.8, 40), (.8, -.45, 44), (-.6, .1, 40),
      (-.2, .0, 50), (.25, .05, 38), (.65, .15, 46), (-.5, .6, 42), (0, .55, 36), (.5, .65, 50)]


def chunks(cx, cy, w, h, k, color="ink"):
    """wall pieces flying out; k 0 (in the wall) .. 1 (landed in a heap)"""
    out = []
    for i, (u, v, sz) in enumerate(CH):
        x = cx + u * w / 2 * (1 + 0.9 * k) + (0.15 * w * k if u > 0 else -0.05 * w * k)
        y0 = cy + v * h / 2
        yland = cy + h / 2 - sz / 2 - 6 - (i % 3) * 8
        y = y0 + (yland - y0) * (k ** 1.5) - math.sin(k * math.pi) * 90
        out.append(box(x - sz / 2, y - sz / 2, x + sz / 2, y + sz / 2, width=6, color=color, dur=0.0001, allow_overlap=True))
    return out


# ============================================================ p001 the hook
s = S("p001")
t_wall, t_run, t_boom, t_cups, t_q = s.c("word:6"), s.c("word:8"), s.c("word:9"), s.w("strongest"), s.c("92%")
hero_x = 520
s.add(man(hero_x, 850, 380, "point_right", "smile", until=t_run), at=0.2)
s.add(brickwall(790, 410, 1010, 850), at=0.3, until=t_wall)
s.add(burst(900, 640, 60, 130, 10, "ink", 8, 0.2), at=t_wall, until=t_wall + 0.7)
s.snap([(t_wall + 0.1 * i, chunks(900, 630, 220, 440, i / 4)) for i in range(5)], until=t_run)
# beat 2: the hero sprints away from an explosion
def run_frame(x):
    return [man(x, 850, 380, "walk", "smile")] + mlines(x - 190, 640, 4, 170, 36)
s.tween(run_frame, 950, 1720, t_run, t_cups - 0.2, 0.1, hold_until=t_cups - 0.1, ease=False)
s.snap([(t_boom, [star(480, 640, 90, 200, 9, "ink", 9), star(480, 640, 45, 100, 8, "muted", 7)]),
        (t_boom + 0.35, [star(480, 640, 110, 250, 10, "ink", 9), star(480, 640, 55, 130, 8, "muted", 7)])], until=t_cups - 0.1)
# beat 3: three crossed-out trophies, then an orange question mark
for i, (x, name) in enumerate([(560, "strongest"), (960, "fastest"), (1360, "toughest")]):
    t = s.w(name)
    s.add(cup(x, 520, 1.15), at=t)
    s.add(text(name, x, 700, 50), at=t + 0.1)
    s.add(xmark(x, 535, 70, "ink", 11), at=t + 1.5 + i * 0.35)
s.snap([(t_q + 0.1 * i, [text("?", 960, 330 - i * 40, 250, "accent")]) for i in range(4)])

# ============================================================ p002 meet Sam
s = S("p002")
t_sp = s.c("word:15")
sx, sh = 700, 400
s.add(sam(sx, 850, sh, [("wave", "smile")]), at=0.2)
s.add(sspark(sx, 850, sh, [(t_sp, 1.0)]))
t_lbl = s.w("If it stays lit")
s.add(label("still going?", 1260, 400, size=56), at=t_lbl)
s.add(arrow((1130, 440), (sx + 40, 850 - 0.62 * sh - 18), "ink", 6, 30), at=t_lbl + 0.2)

# ============================================================ p003 the plan
s = S("p003")
PW = 260
t_boxes, t_pod, t_sam = s.w("four superpowers"), s.w("rank them"), s.w("By the end")
for i in range(4):
    x0 = PCOL_X[i]
    s.add(box(x0, 560, x0 + PW, 720, width=7), at=t_boxes + 0.35 * i, until=t_pod)
def cols_frame(v):
    out = []
    for i in range(4):
        x0 = PCOL_X[i]
        top = 560 + (PTOPS[i] - 560) * v[0]
        bot = 720 + (860 - 720) * v[0]
        out.append(box(x0, top, x0 + PW, bot, width=7))
    return out
s.tween(cols_frame, [0.0], [1.0], t_pod, t_pod + 1.0, 0.1)
s.add([text(str(i + 1), PCOL_X[i] + 130, (PTOPS[i] + 860) / 2 + 4, 40, "muted") for i in range(4)], at=t_pod + 1.1)
s.add(sam(SX, SY, SH, [("stand", "smile"), ("think", "smile")], [0.2, t_sam]))
s.add(sspark(SX, SY, SH, [(0.5, 1.0)]))

# ============================================================ p004 the four powers
s = S("p004")
c1, c2, c3, c4 = s.c("word:5"), s.c("word:10"), s.c("word:18"), s.c("word:30")
CX = [330, 750, 1170, 1590]
for i, (cx, t, name) in enumerate(zip(CX[:3], (c1, c2, c3), NAMES[:3])):
    w = 4 if name != "durability" else 15
    s.add(box(cx - 165, 330, cx + 165, 650, width=w if name == "durability" else 8), at=t)
    s.add(text(name, cx, 590, 46), at=t + 0.15)
s.add(fist(CX[0], 440, 1.7, "ink", 7), at=c1 + 0.2)
s.add(speedicon(CX[1], 440, 1.5), at=c2 + 0.2)
s.add(shield(CX[2], 445, 1.4, "ink", 9), at=c3 + 0.2)
s.add(box(CX[3] - 120, 470, CX[3] + 120, 620, "regeneration", 34, color="muted", width=5), at=c4)

# ============================================================ p005 rule one (baseline bars)
s = S("p005")
BX = [300, 720, 1140, 1560]
BASE = 640
def bars(cx, t, name, step=0.2, tall=280, color="ink"):
    out = []
    s.add(box(cx - 120, BASE - tall, cx - 50, BASE, width=6, color=color), at=t)
    for j in range(3):
        s.add(box(cx - 20 + j * 58, BASE - 70, cx - 20 + j * 58 + 44, BASE, width=6, color=color), at=t + step * (j + 1))
    s.add(text(name, cx + 10, 300, 38), at=t + 0.3)
t1, t2 = s.c("15%"), s.c("60%")
bars(BX[0], t1, "strength")
for i in range(1, 4):
    bars(BX[i], t2 + 0.3 * (i - 1), NAMES[i])
t_br = s.w("Every package is the same")
for cx in BX:
    s.add(path([(cx - 20, BASE + 18), (cx - 20, BASE + 36), (cx + 140, BASE + 36), (cx + 140, BASE + 18)], "accent", 6), at=t_br)
    s.add(path([(cx + 60, BASE + 36), (960 + (cx - 960) * 0.25, 735)], "muted", 3), at=t_br + 0.2)
s.add(text("same for all", 960, 780, 50, "accent"), at=t_br + 0.2)

# ============================================================ p006 rule two (no limit)
s = S("p006")
t_grow = s.c("word:11")
for i, cx in enumerate(BX):
    s.add(box(cx - 120, BASE - 280, cx - 50, BASE, width=6), at=0.1, until=t_grow)
    for j in range(3):
        s.add(box(cx - 20 + j * 58, BASE - 70, cx - 20 + j * 58 + 44, BASE, width=6), at=0.1)
def tallbars(v):
    out = []
    for cx in BX:
        top = BASE - 280 - v * 640
        out.append(path([(cx - 120, BASE), (cx - 120, top), (cx - 50, top), (cx - 50, BASE)], "ink", 6, dur=0.0001))
    return out
s.tween(tallbars, 0.0, 1.0, t_grow, t_grow + 1.3, 0.08, hold_until=None)
for cx in BX:
    s.add(arrow((cx - 85, 560), (cx - 85, 150), "accent", 9, 36), at=t_grow + 0.2)
s.add(text("no limit", 845, 210, 54, "accent"), at=t_grow + 0.8)
t_same = s.w("The little package")
s.add([path([(BX[i] - 20, BASE + 18), (BX[i] - 20, BASE + 36), (BX[i] + 140, BASE + 36), (BX[i] + 140, BASE + 18)], "muted", 5) for i in range(4)], at=t_same)
s.add(text("never grows", 1000, 740, 46, "muted"), at=t_same + 0.3)
t_bal = s.w("gigantic speciality")
# beat 3 replaces the bars: Sam + a huge balloon (everything above ends)
s.els = [e for e in s.els]  # (bars stay until here)
for e in s.els:
    if "until" not in e:
        e["until"] = t_bal
bx, bh = 960, 340
s.add(sam(bx, 850, bh, [("wave", "smile")]), at=t_bal)
s.add(path([(bx + 0.216 * bh, 850 - 0.75 * bh - 0.308 * bh), (bx + 90, 450)], "ink", 4), at=t_bal + 0.3)
s.add(circ(bx + 90, 270, 175, width=9, label="speciality", size=48, color="accent"), at=t_bal + 0.3, dur=0.9)
s.add(label("ordinary-plus body", 560, 560, to=(bx - 20, 640), size=44), at=s.w("ordinary-plus body"))

# ============================================================ p007 rule three
s = S("p007")
t_b2, t_b3, t_b4, t_b5 = s.w("No combining"), s.w("Durability only"), s.w("Regeneration repairs"), s.w("And remember")
TAGX = [330, 750, 1170, 1590]
icons = [lambda x: fist(x, 480, 1.5), lambda x: speedicon(x, 480, 1.4), lambda x: shield(x, 485, 1.3), lambda x: heart(x, 480, 1.2)]
for i, x in enumerate(TAGX):
    t = 0.3 + 0.35 * i
    s.add(box(x - 160, 330, x + 160, 640, width=7), at=t, until=t_b2)
    s.add(icons[i](x), at=t + 0.2, until=t_b2)
    s.add(text(NAMES[i], x, 580, 42), at=t + 0.1, until=t_b2)
# beat 2: two boxes with a crossed-out plus
s.add(box(420, 400, 760, 640, "strength", 50, width=8), at=t_b2, until=t_b3)
s.add(box(1160, 400, 1500, 640, "speed", 50, width=8), at=t_b2 + 0.2, until=t_b3)
s.add([path([(960, 480), (960, 560)], "ink", 14), path([(920, 520), (1000, 520)], "ink", 14)], at=t_b2 + 0.4, until=t_b3)
s.add(xmark(960, 520, 70, "accent", 12), at=t_b2 + 1.2, until=t_b3)
# beat 3: durability only stops harm from outside
s.add(box(900, 360, 1180, 640, width=8), at=t_b3, until=t_b4)
s.add(shield(1040, 500, 2.0, "ink", 12), at=t_b3 + 0.2, until=t_b4)
s.add(text("durability", 1040, 700, 46), at=t_b3 + 0.2, until=t_b4)
for k in range(3):
    s.add(arrow((560 + k * 20, 400 + k * 100), (850, 450 + k * 70), "muted", 7, 28), at=t_b3 + 0.8 + 0.3 * k, until=t_b4)
s.add(text("outside only", 640, 300, 44, "accent"), at=t_b3 + 0.5, until=t_b4)
# beat 4: regeneration repairs, needs food, air, time
s.add(heart(960, 440, 2.2), at=t_b4, until=t_b5)
s.add(text("regeneration", 960, 640, 46), at=t_b4 + 0.2, until=t_b5)
for i, wd in enumerate(["food", "air", "time"]):
    s.add(text(wd, 600 + i * 360, 740, 50, "muted"), at=s.w(wd, occ=1) if wd != "time" else s.w("and time", 0.3), until=t_b5)
# beat 5: clipboard + stamp
clip, ys, (cx0, cx1) = clipboard(960, 70, 860, 560, 4)
s.add(clip, at=t_b5)
for y in (230, 380, 530, 680):
    s.add(box(760, y - 24, 808, y + 24, width=5), at=t_b5 + 0.2)
    s.add(path([(840, y), (1160, y)], "muted", 6), at=t_b5 + 0.2)
t_st = s.w("not science", -0.5)
s.add(fillrect(700, 400, 1220, 560), at=t_st, dur=0.0001)
s.add(box(700, 400, 1220, 560, "just a game", 80, color="accent", width=12), at=t_st)

# ============================================================ p008 five questions
s = S("p008")
clip, ys, (cx0, cx1) = clipboard(960, 60, 860, 620, 5)
s.add(clip, at=0.1)
qt = [s.w("What can it do"), s.w("What happens when"), s.w("Can a simple trap"), s.w("What happens over"), s.w("And what happens")]
ics = [lambda y: fist(1130, y, 1.2), lambda y: bodyicon(1130, y, 110), lambda y: [box(1085, y - 32, 1175, y + 38, width=6), padlock(1130, y + 4, 0.8)],
       lambda y: calendar(1130, y, 100, 90, "1", size=40, width=5), lambda y: thermo(1130, y - 10, 0.9)]
for i, y in enumerate(ys):
    s.add(box(780, y - 30, 840, y + 30, width=6), at=0.3 + 0.15 * i)
    s.add(ics[i](y), at=qt[i] - 0.1)
    s.add(tick(810, y, 24), at=qt[i] + 0.3)

# ============================================================ p009 gut guess
s = S("p009")
cues = [s.c("10%"), s.c("35%"), s.c("58%"), s.c("78%")]
s.add(podium_cols(), at=0.1)
s.add(sam(SX, SY, SH, [("point_right", "smile"), ("cross", "smile")], [0.2, s.pct(85)]))
s.add(sspark(SX, SY, SH, [(0.4, 1.0)]))
order = ["strength", "speed", "durability", "regeneration"]
for r, n in enumerate(order):
    cx, yb = ppos(r)
    t = cues[r]
    s.tween(lambda y, cx=cx, n=n: [pbox(n, cx, y)], yb - 260, yb, t - 0.3, t, 0.06, hold_until=None, ease=False)
