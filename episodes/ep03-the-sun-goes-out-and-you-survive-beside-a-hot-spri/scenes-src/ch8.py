"""Days 301 to 365: One Year of Night, and Day 365: The Payoff (p056-p063)."""
from lib import *

# ---- p056
s = S("p056", fade_in=0.5)
t, t2, ta = s.w("And the air"), s.w("It's nowhere near"), s.w("for the oxygen")
s.add(full(NIGHT), stars(0, 0, 1920, 260, 90, 5), rect(-10, 300, 1930, 1090, ["#14406B", "#0D2847", "#0A1830", "#081022"]))
lid = [(-200, 250), (300, 236), (800, 256), (1300, 238), (2140, 252), (2140, 440), (1700, 470), (1350, 430), (900, 474), (450, 436), (-200, 466)]
s.add(poly(lid, ["#DCEBFA", ICE, "#6FA3D6"], round=60), [line(p, "#8FC0E6", 5) for p in ([(400, 262), (440, 340), (410, 420)], [(1200, 260), (1160, 330), (1210, 410)], [(1600, 270), (1650, 370)])])
s.add(text("ice", 960, 350, 80, "#17305A"), at=s.w("a thick lid")).add(text("still liquid", 960, 600, 72), at=s.w("there's still liquid"))
fish = [ell(300, 740, 46, 22, "#8FB4DC"), poly([(262, 740), (222, 714), (222, 766)], "#8FB4DC"), dot(326, 734, 4, "#0A1830")]
s.add(mv(fish, (1150, -40), 0, s.end * 1.0, False))
s.shot(t, full(["#1D3160", "#0C1631", "#03050D"]))
Y = lambda T: 140 + (-T) * 3.45
s.add(rect(700, Y(0), 740, Y(-200), ["#C9D6EC", "#7FB2DE", "#2F4F8F"], color=INK, width=6), [[line([(744, Y(v)), (770, Y(v))], "#A3B1C9", 5), text(str(v), 610, Y(v), 44, "#A3B1C9")] for v in (0, -50, -100, -150, -200)])
s.add(line([(690, Y(-70)), (800, Y(-70))], "#F6E27A", 12), text("you: -70", 990, Y(-70), 72, "#F6E27A"), at=t + 0.4)
s.add(line([(690, Y(-190)), (800, Y(-190))], ICE, 12), text("air starts to turn liquid:\nabout -190", 1160, Y(-190) - 14, 60, ICE), at=t2 + 0.2)
s.add({"type": "arrow", "from": [840, 440], "to": [840, 690], "width": 8, "head": 26, "color": "#A3B1C9"}, text("far off", 960, 580, 48, "#A3B1C9"), at=ta - 0.6, dur=0.8)

# ---- p057
s = S("p057")
t, t2 = s.w("Its water comes"), s.w("What's warming")
s.add(full(["#4C6F8F", "#7E9DAF"]), poly([(-200, 560), (300, 400), (760, 540), (1200, 380), (1700, 520), (2140, 430), (2140, 1200), (-200, 1200)], "#6FA078", round=160), poly([(-200, 700), (500, 600), (1100, 680), (1700, 590), (2140, 660), (2140, 1200), (-200, 1200)], ["#4F8560", "#2F5240", "#14241E", "#101B18"], round=140),
      [ell(300 + i * 260, 110 + (i % 2) * 40, 190, 58, "#B9C6D2") for i in range(6)])
s.add(snow(0, 150, 1920, 700, 150, speed=900, size=3.5, drift=0, color="#CFE6F8"))
s.add(glow(1000, 340, 150, "#CFE6F8", 0.6), mv(drop(1000, 240, 1.3), (0, 330), 0.3, t, False))
s.shot(t, rock(True, 120), rect(-10, -10, 1930, 126, "#3F6B4E"))
s.add(line(dense([(560, 120), (540, 300), (600, 470), (560, 640), (640, 700)]), "#9CC8EE", 6, round=60), at=t, dur=t2 - t)
q = (t2 - t) / 4
s.add(legs(drop(560, 130, 1.2), ((-20, 170), t, t + q), ((60, 170), t + q, t + 2 * q), ((-40, 170), t + 2 * q, t + 3 * q), ((80, 60), t + 3 * q, t2)), until=t2)
tk = s.w("can take")
for i, v in enumerate(("1 year", "10 years", "100 years", "1000 years", "thousands of years")):
    s.add(text(v, 1360, 380, 84), at=t + 0.5 + i * (tk + 0.8 - t - 0.5) / 4 if i else t + 0.4, until=t + 0.5 + (i + 1) * (tk + 0.8 - t - 0.5) / 4 if i < 4 else None, dur=0.15)
tn = s.w("your feet")
s.add(flow([(640, 715), (800, 700), (900, 560), (880, 380), (930, 120)], HEAT, 14, speed=150), at=t2, dur=tn - t2)
s.add(legs(drop(640, 700, 1.2, HEAT), ((160, 0), t2, t2 + (tn - t2) * 0.3), ((100, -140), t2 + (tn - t2) * 0.3, t2 + (tn - t2) * 0.55), ((-20, -180), t2 + (tn - t2) * 0.55, t2 + (tn - t2) * 0.8), ((50, -230), t2 + (tn - t2) * 0.8, tn)), at=t2, dur=0.01)
s.shot(tn, feetshot([(560, "#7FA6C9"), (1300, TEAL)]))

# ---- p058
s = S("p058")
t, t2, tb = s.w("and your pantry"), s.w("You wonder"), s.w("No single")
s.add(space(), earth(960, 440, 330, False))
half_ = lambda r: ell_pts(960, 440, r, r, -90, 90, 30)
s.add(poly(half_(330), "#3A2A26"), poly(half_(300), ["#7A2F10", "#A8420F", "#7A2F10"]), poly(half_(185), HEAT), poly(half_(82), "#FFC98A"), line([(960, 110), (960, 770)], INK, 6), glow(1060, 440, 260, HEAT, 0.4))
s.add(text("hot for\nbillions of years", 1580, 440, 64), at=s.w("for billions"))
s.shot(t, indoors(DIM), lamp(560, 170, 0, 1, True, 460, 0.35), shelf(900, 1700, 380), shelf(900, 1700, 700), sack(1130, 700, 1.0, "rice", size=40), sack(1400, 700, 1.0, "beans", size=36), you(480, 850, 420, "stand", "worried"), noor(700, 850, 420, "stand", "worried"), glow(1265, 640, 1, LAMP, 0) and [])
s.add(line([(1060, 800), (1470, 800)], "#F6E27A", 9), text("2 left", 1265, 505, 66), at=s.w("There are two"))
s.shot(t2, space(), glow(960, 450, 820, "#33507F", 0.35), dot(960, 450, 364, "#5D759B"), dot(960, 450, 358, "#0B1730"), [poly([(960 + a * 358, 450 + b * 358) for a, b in p], "#16253F", round=58) for p in LAND])
L = [(760, 300), (840, 230), (905, 330), (735, 400), (930, 560), (900, 640), (1110, 330), (1190, 390), (1160, 300), (1170, 600), (1130, 640)]
for i, (x, y) in enumerate(L):
    s.add(glow(x, y, 60, LAMP, 0.75), dot(x, y, 7, LAMP), at=t2 + 0.5 + i * 0.5, dur=0.4)

# ---- p059
s = S("p059", fade_out=0.6)
t, t2, t3 = s.w("there's a click"), s.w("and then only"), s.w("Noor writes")


def wave_line(y, jag=False):
    out = []
    for i in range(81):
        x = 460 + i * 12.5
        d = 5 * math.sin(i * 1.7) + 4 * math.sin(i * 0.9)
        if jag and 36 <= i <= 46:
            d = (-1) ** i * (30, 70, 130, 105, 60, 90, 120, 64, 40, 24, 12)[i - 36]
        out.append((x, y + d))
    return out


def nightradio(me, her):
    return [indoors(["#1F1916", "#352920"]), window(1560, 180, 1780, 400, 6), glow(960, 560, 420, "#FFD080", 0.3), you(600, 850, 420, "sit", me), noor(1320, 850, 420, "sit", her), bigtable(390, 1530), radio(960, 688, 1.0)]


s.add(nightradio("tired", "tired"))
n = 0
T = 0.0
while T < t:
    s.add(line([(460 + i * 12.5, 270 + (5 * math.sin(i * 1.7 + n) + 5 * math.sin(i * 0.9 - n))) for i in range(81)], "#A3B1C9", 5), at=T if n else None, until=min(t, T + 0.3), dur=0.01)
    T, n = T + 0.3, n + 1
s.shot(t, nightradio("surprised", "surprised"))
s.add([line([(640 + 0, 380), (640, 340)], INK, 7), line([(560, 384), (546, 350)], INK, 7), line([(1360, 380), (1374, 346)], INK, 7), line([(1280, 380), (1272, 342)], INK, 7)], at=t, until=t2)
s.add(line(wave_line(270, True), INK, 7), at=t, until=t2, dur=0.5)
s.add(line(wave_line(270), "#A3B1C9", 5), at=t2, until=t3, dur=0.8)
s.shot(t3, indoors(DIM), window(1560, 180, 1780, 400, 6), lamp(960, 200, 0, 1.1, True, 560, 0.38), radio(820, 668, 0.9), table(620, 1400, 668), book(1210, 660, 0.75), you(500, 850, 420, "lean", "surprised"), noor(1500, 850, 420, "lean", [["none", t3], ["smile", s.w("It counts")]], flip=True), pencil(1300, 654, -60, 90, 0.9))
s.day("DAY 340")

# ---- p060
s = S("p060", fade_in=0.5)
t, t2, t2b, t3, t4 = s.w("Air, around"), s.w("Drain, fifty-four"), s.w("She moves her"), s.w("and closes the"), s.w("Still here")
s.add(chesstable("smile", "smile", wall=LIT, lampst=0.55), cup(540, 688, 1.1), cup(1400, 688, 1.1), steam(540, 640, 30, 90, 18, 6, 0.35, 40), steam(1400, 640, 30, 90, 18, 6, 0.35, 40, seed=5))
pulse(s, s.w("Noor puts"), t, waves(1310, 490, 1, 0.9), 0.6, 0.4)
els, col, row = page(480, 70, 1440, 850)
s.shot(t, desk(), els, [text(a, c, row(0), 60, "#6B543F") for a, c in zip(("214", "54"), (col[0], col[2]))], [text(a, c, row(1), 60, "#6B543F") for a, c in ()], text("365", col[0], row(3), 100, PENCIL))
s.add(text("-70", col[1], row(3), 110, PENCIL), at=s.w("minus seventy")).add(text("54", col[2], row(3), 110, PENCIL), pencil(col[2] + 90, row(3) + 40, -40, 220, 1.6), at=t2 + 0.3)


def king(x, y, ang, k=1.0, c="#F6F2E6", crown=True):
    """Chess king standing on (x, y), tipped by ang degrees about its foot."""
    a = math.radians(ang)
    R = lambda u, v: (x + (u * math.cos(a) - v * math.sin(a)) * k, y + (u * math.sin(a) + v * math.cos(a)) * k)
    body = [(-70, 0), (-70, -34), (-44, -48), (-30, -200), (-52, -224), (-40, -300), (40, -300), (52, -224), (30, -200), (44, -48), (70, -34), (70, 0)]
    out = [poly([R(*q) for q in body], c, color="#191316" if c != "#191316" else "#CFC6B4", width=6 * k)]
    if crown:
        return out + [line([R(0, -300), R(0, -370)], c, 18 * k), line([R(-26, -342), R(26, -342)], c, 16 * k)]
    return out + [dot(*R(d, -316), 15 * k, c) for d in (-34, 0, 34)]


s.shot(t2b, indoors(DIM), glow(960, 420, 800, "#FFD080", 0.35), rect(-10, 700, 1930, 860, BOARD_W), [rect(120 + i * 480, 700, 360 + i * 480, 860, BOARD_B) for i in range(4)], rect(-10, 850, 1930, 1090, ["#241912", "#140E0C"]))
tq = t2b + 0.1
s.add(mv(king(1700, 750, 0, 1.15, "#191316", False), (-560, 0), tq, tq + 0.9))
fall = [(0, None), (-14, 0.0), (-34, 0.12), (-60, 0.22), (-88, 0.30)]
tf = tq + 1.0
for i, (a, d) in enumerate(fall):
    s.add(king(850 - (62 if a else 0) + (0 if a else 0), 752, a, 1.15), at=None if d is None else tf + d, until=(tf + fall[i + 1][1]) if i < 4 else None, dur=0.01)
s.shot(t3, chesstable("smile", "smile", wall=LIT, board=False, lampst=0.55), poly([(1060, 688), (1240, 688), (1240, 660), (1060, 660)], "#5B4636", color=PAPER, width=4))
s.shot(t4, indoors(LIT), window(1560, 180, 1780, 400, 6), lamp(960, 250, 0, 1.2, True, 620, 0.55), you(690, 840, 440, "wave", "smile"), noor(1230, 840, 440, "wave", "smile", flip=True), bigtable(), rect(880, 660, 1060, 688, "#5B4636", color=PAPER, width=4), cup(787, 392, 1.1), cup(1133, 392, 1.1))
s.add([steam(787, 350, 30, 90, 18, 6, 0.35, 40), steam(1133, 350, 30, 90, 18, 6, 0.35, 40)])
s.day("DAY 365")

# ---- p061
s = S("p061")
t, t2 = s.w("The water rushes"), s.w("Steam climbs")
s.add(full(NIGHT), stars(0, 0, 1920, 620, 130, 5), hills("#111A35", 660), poly([(-200, 640), (500, 628), (1100, 646), (2140, 630), (2140, 800), (-200, 800)], ["#6F8CBD", "#3A5284"], round=80), rect(-10, 776, 1930, 1090, ["#1B2036", "#0B0E1B"]),
      rect(-10, 730, 640, 836, "#5F7BAE"), rect(1280, 730, 1930, 836, "#5F7BAE"), line([(-10, 730), (640, 730)], "#B9CCEB", 8), line([(1280, 730), (1930, 730)], "#B9CCEB", 8), rect(640, 742, 1280, 836, "#0B0E1B"))
s.add(rect(640, 716, 1280, 742, "#8A6440", color=DARKWOOD, width=6), until=0.9)
s.add(poly([(640, 742), (1090, 420), (1106, 442), (656, 764)], "#8A6440", color=DARKWOOD, width=6), at=0.9, dur=0.01)
s.add([glowline([(640, 800), (1280, 800)], HEAT, 60, 50, 0.6), {**flow([(644, 800), (1276, 800)], HEAT, 58, speed=420, dash=50, gap=80), "round": 0}], at=0.95, dur=0.3)
s.add(you(540, 730, 330, "point_right", [["none", 0], ["smile", t + 1.0]], coat=MYCOAT, hood=True), noor(1400, 730, 330, "point_left", [["none", 0], ["smile", t + 1.0]], coat=SUIT, hood=True))
s.add([steam(960, 780, 420, 560, 74, 16, 0.4, 110), steam(1100, 780, 260, 460, 60, 10, 0.32, 90, seed=8)], at=1.0)
s.shot(t2, full(NIGHT))
s.add(mv([stars(0, -500, 1920, 1000, 260, 5, 0.95)], (0, 220), t2, s.end, True))
sc = [hills("#111A35", 640), field(700), house(620, 800, 1.05, True), rect(1060, 778, 1330, 800, "#0B0E1B"), glowline([(1060, 792), (1330, 792)], HEAT, 24, 20, 0.5), line([(1064, 792), (1326, 792)], HEAT, 18)]
s.add([{**e, "move": {"by": [0, 560], "start": t2 + 0.8, "end": s.end - 0.6, "ease": True}} for e in flat(sc) if e["type"] not in ("glow", "circle")])
s.add([mv([steam(1190 + dx, 790, w_, h_, sz, 22, 0.34, 90, seed=sd)], (-60, 200), t2 + 0.8, s.end - 0.6) for dx, w_, h_, sz, sd in ((0, 260, 900, 90, 3), (60, 420, 780, 70, 6))])

# ---- p062
s = S("p062", fade_out=0.8, camera=([960, 540, 1], [990, 565, 1.03]))
s.add(wide(people=xf([c_noor(1020, "sit", "smile", y=748), c_you(1285, "sit", "smile", y=748)], WK, WDX, WDY)))
s.day(("DAY 365", -s.off), ("DAY 366", s.w("but by letting")))

# ---- p063
s = S("p063", fade_in=0.5, fade_out=1.0)
s.add(full(NIGHT), stars(0, 0, 1920, 640, 190, 5, 0.9), hills("#101A38", 660, 20), field(730), house(760, 800, 0.72, True, True))
s.add(steam(1080, 800, 80, 330, 40, 12, 0.3, 50))
s.add(you(890, 850, 170, "wave", "smile", coat=MYCOAT, hood=True), noor(1010, 850, 170, "wave", "smile", coat=SUIT, hood=True))
s.add({"type": "box", "xy": [1330, 90, 1800, 220], "label": "SUBSCRIBE", "size": 66, "color": INK, "width": 8, "fill": "#0C1631"}, at=s.w("subscribe"), dur=0.8)
