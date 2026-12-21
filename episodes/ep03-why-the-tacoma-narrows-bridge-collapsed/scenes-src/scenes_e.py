"""Chapters 8-9: how Gertie changed every bridge; Gertie today + payoff (p067-p084)."""
from common_ep import *  # noqa


def slotted(cx, cy, w=520, d=46, angle=0, slot=60):
    """end-on deck with an open slot down the middle (static)."""
    a = math.radians(angle)
    R = lambda dx, dy: (cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a))
    return [path([R(-w / 2, 0), R(-slot / 2, 0)], "ink", 9), path([R(slot / 2, 0), R(w / 2, 0)], "ink", 9),
            path([R(-w / 2, -2), R(-w / 2, d)], "ink", 13), path([R(w / 2, -2), R(w / 2, d)], "ink", 13),
            path([R(-slot / 2, -2), R(-slot / 2, d * 0.6)], "ink", 7), path([R(slot / 2, -2), R(slot / 2, d * 0.6)], "ink", 7)]


def wreck_pieces(y=820, x0=560, scale_=1.0):
    """broken deck lengths lying on the seabed (side view)."""
    out = []
    for (cx, ang, L) in ((x0, -8, 300), (x0 + 330, 12, 260), (x0 + 620, -4, 340), (x0 + 900, 20, 200)):
        a = math.radians(ang)
        L *= scale_
        h = 36 * scale_
        dx, dy = math.cos(a) * L / 2, math.sin(a) * L / 2
        nx, ny = -math.sin(a) * h, math.cos(a) * h
        p0, p1 = (cx - dx, y - h - dy), (cx + dx, y - h + dy)
        out.append(path([p0, p1, (p1[0] + nx, p1[1] + ny), (p0[0] + nx, p0[1] + ny), p0], "ink", 7, dur=0.4))
        k = 4
        for i in range(1, k):
            f = i / k
            ax, ay = p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f
            out.append(path([(ax, ay), (ax + nx + (dx * 2 / k) * 0.5, ay + ny + (dy * 2 / k) * 0.5)], "ink", 4, dur=0.2))
    return out


def seabed(y=840):
    return path([(60, y), (400, y - 10), (800, y + 6), (1200, y - 8), (1600, y + 4), (1860, y - 6)], "ink", 7, dur=0.8)


def surface(y=110):
    return water(60, 1860, y, rows=1)


def seaweed(x, base, h=120):
    return path([(x + 10 * math.sin(i / 2.0), base - h * i / 10) for i in range(11)], "muted", 5, dur=0.6)


def bridge_1950(b, depth=40):
    """side view with a deep open truss under the deck (Sturdy Gertie)."""
    out = b.towers() + [b.main_cable()] + b.side_cables() + b.hangers()
    out += [path([(b.tx0 - b.side, b.y), (b.tx1 + b.side, b.y)], "ink", 9, dur=0.6),
            path([(b.tx0 - b.side, b.y + depth), (b.tx1 + b.side, b.y + depth)], "ink", 6, dur=0.6)]
    x = b.tx0 - b.side
    zig = []
    i = 0
    while x <= b.tx1 + b.side + 1:
        zig.append((x, b.y + (depth if i % 2 else 0)))
        x += depth * 1.1
        i += 1
    out.append(path(zig, "ink", 4, dur=0.8))
    return out


# ======================= CH8
s = S("p067")
t_ch = s.w("the biggest change")
b = Bridge(620, 1300, 420, 200, 200, water_y=520)
s.add(b.towers(), b.main_cable(), b.side_cables(), b.side_decks(), at=0, until=s.w("before you build"))
s.add(ribbon(b.tx0, b.tx1, b.y, 20, period=1.2, width=8), at=0, until=s.w("before you build"))
for i in range(6):
    s.add(man(560 + i * 160, 860, 170, "stand", "surprised", wear="hardhat"), at=s.w("shook the engineering", 0.15 * i))
s.add(label("bridge design changed for good", 1500, 120), at=s.w("bridge design changed"), until=s.w("before you build"))
s.add(paper(960, 400, 520, 360, 6, "new bridge plans", 34), at=s.w("before you build"))
s.add(stamp(960, 430, "TEST FIRST", size=72), at=s.w("test it in the wind"))

s = S("p068")
t_wob = s.w("if it starts")
t_fix = s.w("they change the shape")
s.add(tunnel(420, 1640, 260, 680), at=0)
s.add(label("wind tunnel testing", 1030, 180), at=0.3)
mb = Bridge(980, 1360, 520, 400, 90, water_y=600)
s.add(mb.towers(w=7), mb.main_cable(w=5), mb.side_cables(w=5), mb.side_decks(w=7), at=s.w("build a scale model"))
s.add(ribbon(mb.tx0, mb.tx1, mb.y, 0, width=7, still=True), at=s.w("build a scale model"), until=t_wob)
s.add(wind_lines(640, 1600, [340, 420, 620], "muted", 5), at=s.w("front of the fans"))
s.add(ribbon(mb.tx0, mb.tx1, mb.y, 26, width=7, period=1.6), at=t_wob, until=s.w("long before"))
s.add(man(1760, 900, 280, "stand", "surprised"), at=t_wob)
s.add(paper(1500, 820, 150, 120, 2), at=t_fix)
s.add(path([(1450, 840), (1480, 815), (1510, 840), (1540, 815)], "ink", 5, dur=0.8), at=t_fix + 0.3)
s.add(ribbon(mb.tx0, mb.tx1, mb.y, 0, width=7, still=True), at=s.w("long before"))
s.add(label("now it holds still", 1100, 760), at=s.w("long before"))
s.add(man(1760, 900, 280, "point_left", "smile"), at=s.w("long before"))

s = S("p069")
t_tr = s.w("one way is")
s.add(path([(TRX - 20, SEC_TOP - 6), (GRX + 290, SEC_TOP - 6)], "ink", 12), sec_truss(TRX), sec_girder(GRX), at=0)
s.add(label("Eldridge, 25 ft", TRX + 135, 260), label("Moisseiff, 8 ft", GRX + 135, 260), at=0.3)
s.add(label("shape the deck so the wind can't grip it", 960, 120), at=s.w("learned to shape"), until=t_tr)
for i, y in enumerate((470, 590, 710)):
    s.add(arrow((60, y), (800, y), "ink", 6, 22, dur=1.2), at=s.w("blows straight through", 0.25 * i))
s.add(label("gaps let the wind through", TRX + 135, 860 - 20), at=s.w("full of gaps"))
s.add(xmark(GRX + 135, SEC_TOP + 72, 90, "muted", 9), at=s.w("slamming into a wall"))

s = S("p070")
t_air = s.w("so air can pass")
t_tilt = s.w("that makes it")
s.add(box(360, 160, 1560, 360, width=8), at=0)
s.add(label("top view of the deck", 960, 100), at=0.2, until=t_tilt)
s.add(path([(380, 250), (1540, 250)], "ink", 4), path([(380, 270), (1540, 270)], "ink", 4), at=s.w("cut slots"))
for i in range(10):
    x = 430 + i * 112
    s.add(box(x, 180, x + 60, 230, width=4), box(x, 290, x + 60, 340, width=4), at=s.w("and gratings", 0.1 * i))
s.add(label("slot", 1700, 260, to=(1550, 260)), at=s.w("cut slots"))
s.add(slotted(960, 620, 560, 50, 0, 70), at=t_air, until=t_tilt)
for x in (960, 760, 1160):
    s.add(arrow((x, 800), (x, 560), "muted", 6, 22, dur=0.8), at=s.w("up through the road"))
s.add(slotted(960, 620, 560, 50, 6, 70), at=t_tilt, until=s.w("other edge down", -0.3))
s.add(slotted(960, 620, 560, 50, -3, 70), at=s.w("other edge down", -0.3), until=s.w("other edge down", 0.6))
s.add(slotted(960, 620, 560, 50, 0, 70), at=s.w("other edge down", 0.6))
s.add(label("harder to tip", 1500, 620), at=s.w("much harder"))

s = S("p071")
t_wind = s.w("when the wind")
s.add(deck(960, 470, 760, 90, kind="box"), at=0.3)
s.add(label("streamlined box deck", 960, 180), at=s.w("streamlined box"))
s.add(label("hollow, smooth, a bit like a wing", 960, 780), at=s.w("hollow and smooth"), until=t_wind)
for y, bend in ((380, -70), (560, 70)):
    pts_ = [(200 + 1500 * i / 30, y + bend * math.exp(-((i / 30 - 0.5) / 0.2) ** 2)) for i in range(31)]
    s.add(path(pts_, "muted", 6, dur=1.0), at=s.w("wind hits them"))
s.add(arrow((140, 380), (220, 380), "ink", 6, 22), arrow((140, 560), (220, 560), "ink", 6, 22), at=s.w("wind hits them"))
s.add(label("stays level", 960, 780), at=s.w("slides around"))
s.add(guide("stand"), at=0)

s = S("p072")
t_bk = s.w("the wind still")
for i, (x, kind) in enumerate(((420, "truss"), (960, "slot"), (1500, "box"))):
    if kind == "truss":
        s.add(truss_block(x - 140, 150, 280, 150, wl=6, panels=3), at=0.2)
    elif kind == "slot":
        s.add(slotted(x, 220, 300, 36, 0, 40), at=0.4)
    else:
        s.add(deck(x, 210, 300, 50, kind="box"), at=0.6)
    tt = s.w("it hits", 0.7 * i)
    s.add(spark(x, 120, 26), at=tt, until=tt + 0.8)
    for k_, (dx, dy) in enumerate(((-60, 20), (50, -10), (-20, -40), (70, 40))):
        s.add(dot(x + dx, 120 + dy, 6), at=tt + 0.8, until=tt + 1.6 + 0.3 * k_)
els, (tx, hx, hy) = bucket_scene(960, 540, 260, 290, level=0.12, tap_flow=0.3, leak=2.0)
s.add(els, at=t_bk)
s.add(bucket_fill(0.12, 960, 540, 260, 290), at=t_bk + 0.4)
s.add(label("small tap", 560, 470, color="accent"), label("big leak", 1360, 800), at=t_bk + 0.4)
s.add(label("the bucket never fills", 1500, 620), at=s.w("never fills"))
s.add(guide("point_right"), at=s.w("never fills"))

s = S("p073")
t_num = s.w("numbers on paper")
t_today = s.w("today wind is")
s.add(man(300, 900, 300, "cheer", "smile"), at=0, until=t_today)
s.add(deck(300, 520, 260, 40, kind="solid"), at=0.2, until=t_today)
s.add(label("a shape in moving air", 760, 200), at=s.w("a shape sitting"), until=t_today)
for i in range(3):
    s.add(swirl(560 + i * 120, 470 + (i % 2) * 90, 34, flip=(i % 2 == 1), col="ink", w=5), at=s.w("moving air", 0.4 * i), until=t_today)
s.add(paper(1300, 450, 340, 400, 0, allow_overlap=True), at=t_num - 0.5, until=t_today)
for i in range(6):
    s.add(text("12.4   0.83   7.1", 1300, 320 + i * 50, 30, "muted"), at=t_num - 0.4 + 0.08 * i, until=t_today)
s.add(text("?", 1470, 260, 110), at=s.w("may not show"), until=t_today)
s.add(path([(480, 260), (1440, 230), (1480, 680), (520, 710), (480, 260)], "ink", 8), at=t_today)
s.add(bridge_icon(960, 540, 600, 260), at=t_today + 0.3)
s.add(wind(560, 760, [330, 390], "ink", 6, 22), at=s.w("from the very first"))
s.add(label("wind from the first sketch", 960, 820 - 20), at=s.w("first sketch"))

s = S("p074")
t_st = s.w("it was stiffened")
s.add(man(220, 900, 300, "point_right"), at=0)
s.add(label("Ammann", 220, 540), at=0.2)
t_bw = s.w("bronx-whitestone")
for i, x in enumerate((700, 1000, 1300)):
    s.add(bridge_icon(x, 470, 240, 110, slim=True), at=0.3 + 0.4 * i, until=t_bw)
s.add(magnifier(1000, 360, 60), at=s.w("looked at again"), until=t_bw)
s.add(label("older bridges, checked again", 1000, 640), at=s.w("looked at again"), until=t_bw)
s.add(report_cover(1640, 380, 300, 400), at=s.w("investigation board"), until=t_bw)
bw = Bridge(640, 1320, 470, 260, 200, water_y=600)
s.add(bw.towers(), bw.main_cable(), bw.side_cables(), bw.hangers(11), bw.side_decks(), bw.water(x0=420), at=s.w("bronx-whitestone"))
s.add(ribbon(bw.tx0, bw.tx1, bw.y, 18, width=6, period=3.0), at=s.w("bronx-whitestone"), until=t_st)
s.add(label("Bronx-Whitestone, New York", 980, 140), at=s.w("bronx-whitestone", 0.3))
s.add(label("slim and elegant", 980, 760), at=s.w("slim and elegant"), until=t_st)
s.add(ribbon(bw.tx0, bw.tx1, bw.y, 0, width=6, still=True), at=t_st)
s.add(truss_block(bw.tx0 - bw.side, bw.y, bw.tx1 - bw.tx0 + 2 * bw.side, 44, wl=5, panels=26), at=t_st, dur=1.2)
s.add(label("stiffened with a truss", 980, 760), at=t_st + 0.3)

s = S("p075")
t_new = s.w("then on october")
t_piers = s.w("standing on the piers")
s.add(GB.towers(), GB.main_cable(slack=50), GB.side_cables(), GB.side_decks(droop=70), GB.water(x0=420), at=0, until=t_new)
for i, yr in enumerate(("1941", "1943", "1945", "1947", "1949")):
    s.add(calendar(1660, 190, "still empty", yr, 300, 200, 64), at=s.w("stayed empty", 1.6 * i),
          until=s.w("stayed empty", 1.6 * (i + 1)) if i < 4 else t_new)
s.add(label("war, then insurance disputes", 960, 120), at=s.w("the second world"), until=t_new)
b50 = Bridge(560, 1360, 520, 260, 280, water_y=700)
s.add(bridge_1950(b50, 44), b50.water(x0=420), at=t_new, dur=1.0)
s.add(label("October 14, 1950", 960, 120), at=t_new + 0.3)
for x in (b50.tx0, b50.tx1):
    s.add(dot(x, b50.water_y + 4, 16, "ink"), at=t_piers)
s.add(label("on Gertie's old piers", 960, 820 - 20), at=t_piers + 0.2)

s = S("p076")
T25, G8, MX2, T33 = 200, 640, 1200, 1560
s.add(path([(T25 - 20, SEC_TOP - 6), (T33 + 290, SEC_TOP - 6)], "ink", 12), at=0)
s.add(sec_truss(T25), sec_girder(G8), at=0)
s.add(label("25 ft", T25 + 135, 260), label("8 ft", G8 + 135, 260), at=0.2)
s.add(truss_block(T33, SEC_TOP, 270, 33 * FT, wl=8, panels=3), at=s.w("open stiffening truss"), dur=1.2)
s.add(label("1950: 33 ft", T33 + 135, 260), at=s.w("thirty-three feet"), until=s.w("sturdy gertie"))
s.add(scale_man(MX2, pose="stand"), at=0.4, until=s.w("even deeper"))
s.add(man(MX2, SEC_TOP - 12, 6 * FT, "point_right", "none"), at=s.w("even deeper"))
s.add(label("tested in the wind tunnel", 960 - 40, 760), at=s.w("tested in the wind"))
s.add(label("Sturdy Gertie, 33 ft", T33 + 135 - 70, 260), at=s.w("sturdy gertie"))

s = S("p077")
t_cheap = s.w("the cheap slim")
s.add(truss_block(1300, 300, 400, 33 * 14, wl=8, panels=4), path([(1280, 294), (1720, 294)], "ink", 12), at=0)
s.add(man(700, 860, 320, "point_right", "smile", **ELDRIDGE), at=0)
s.add(label("Clark Eldridge", 700, 440), at=0.2)
s.add(label("the deep truss won", 1500, 220), at=s.w("won in the end"))
s.add(man(700, 860, 320, "stand", "smile", **ELDRIDGE), at=t_cheap)
s.add(girder_block(420, 140, 560, 8 * 14), at=t_cheap)
s.add(label("the slim girder", 700, 90), at=t_cheap + 0.2, until=s.w("most expensive"))
for i, (w_, h_) in enumerate(((80, 50), (130, 80), (190, 116))):
    s.add(box(1000, 290, 1000 + w_, 290 + h_, "$" if i < 2 else "$$$", size=30 + 10 * i), path([(980, 250), (1000, 290)], "ink", 4),
          at=s.w("most expensive", -1.4 + 0.7 * i), until=s.w("most expensive", -0.7 + 0.7 * i) if i < 2 else s.w("choice of all", 0.6))
s.add(path([(1000, 410), (1190, 410), (1190, 600), (1000, 600), (1000, 410)], "ink", 8), text("$$$", 1095, 505, 50),
      at=s.w("choice of all", 0.6))
s.add(label("the most expensive choice", 700, 90), at=s.w("most expensive"))

# ======================= CH9
s = S("p078")
t_reef = s.w("over the years")
s.add(surface(130), at=0)
s.add(label("the Narrows", 960, 70), at=0.2, until=s.w("on the floor"))
for i in range(3):
    s.add(circ(700 + i * 260, 260 + i * 50, 12 - 2 * i, width=4, color="muted"), at=0.4 + 0.3 * i)
s.add(seabed(840), at=s.w("on the floor"))
s.add(wreck_pieces(820), at=s.w("broken deck"))
s.add(label("Gertie's deck, still there", 960, 420), at=s.w("deep beneath"), until=t_reef)
for i, (x, y, f) in enumerate(((600, 520, False), (1150, 460, True), (880, 640, False), (1420, 600, True))):
    s.add(fish(x, y, 1.4, f), at=t_reef + 0.5 * i)
s.add(label("an artificial reef", 960, 200), at=s.w("artificial reefs"))

s = S("p079")
t_salv = s.w("from salvagers")
s.add(surface(130), seabed(840), wreck_pieces(820), at=0)
for i, (x, y, f) in enumerate(((520, 560, False), (1000, 480, True), (1380, 620, False))):
    s.add(fish(x, y, 1.3, f), at=0, until=s.w("sheltering"))
    s.add(fish(x + (40 if not f else -40), y - 20, 1.3, f), at=s.w("sheltering"))
for x in (520, 900, 1280, 1500):
    s.add(seaweed(x, 790, 110), at=s.w("sea life", 0.2))
s.add(label("National Register of Historic Places, 1992", 960, 300), at=s.w("national register"), until=t_salv)
s.add(path([(1300, 160), (1560, 160), (1520, 205), (1340, 205), (1300, 160)], "ink", 7), at=t_salv - 0.5)
s.add(man(1430, 160, 110, "point_left", "none"), at=t_salv - 0.5)
s.add(path([(1385, 165), (1385, 520)], "ink", 4), path([(1375, 520), (1385, 540), (1400, 525)], "ink", 5), at=t_salv, until=s.w("for scrap", 0.6))
s.add(box(820, 380 - 80, 1220, 460 - 80, "PROTECTED", size=52), at=s.w("haul it up"))
s.add(path([(1385, 165), (1385, 230)], "ink", 4), at=s.w("for scrap", 0.6))
s.add(box(1500, 640, 1860, 730, "Historic Places, 1992", size=30), path([(1680, 730), (1680, 836)], "ink", 6), at=s.w("for scrap", 0.4))

s = S("p080")
t_down = s.w("high above")
b80 = Bridge(560, 1360, 230, 70, 260, water_y=330)
s.add(b80.towers(), b80.main_cable(), b80.side_cables(), b80.hangers(), at=0)
s.add(ribbon(b80.tx0 - b80.side, b80.tx1 + b80.side, b80.y, 0, cars=[0.1, 0.6], car=70, car_speed=0.06, width=9, still=False), at=0)
s.add(surface(330), at=0.2)
s.add(seabed(860), at=t_down)
s.add(wreck_pieces(840, 640, 0.8), at=s.w("where she fell"))
s.add(path([(960, 360), (960, 720)], "muted", 4), arrow((960, 680), (960, 740), "muted", 4, 18), at=t_down)
s.add(spark(1000, 790, 30), at=s.w("never think", -0.4), until=s.w("never think", 1.6))
s.add(label("what lies beneath", 1500, 620), at=s.w("what lies beneath"))

s = S("p081")
W2 = [(660, 60), (700, 240), (740, 420), (720, 600), (680, 800)]
E2 = [(1260, 60), (1220, 240), (1180, 420), (1200, 600), (1250, 800)]
s.add(path(W2, "ink", 8, dur=1.0), path(E2, "ink", 8, dur=1.0), at=0)
s.add(text("Gig Harbor side", 400, 230, 36, "muted"), text("Tacoma side", 1500, 230, 36, "muted"), at=0.4)
s.add(text("N", 1720, 110, 40), arrow((1720, 230), (1720, 140), width=6, head=22), at=0.4)
s.add(dashed_poly([(750, 395), (1170, 395), (1170, 445), (750, 445), (750, 395)], dash=18, gap=12, color="muted", width=5),
      at=s.w("above her"))
s.add(label("1940 wreck\n(on the seabed)", 1520, 600, to=(1172, 440)), at=s.w("above her", 0.3))
s.add(path([(690, 360), (1230, 360)], "ink", 10), dot(745, 360, 12, "ink"), dot(1185, 360, 12, "ink"), at=s.w("the nineteen fifty"))
s.add(label("1950", 560, 360), at=s.w("the nineteen fifty", 0.3))
s.add(path([(690, 480 + 10), (1230, 480 + 10)], "ink", 10), dot(745, 490, 12, "ink"), dot(1185, 490, 12, "ink"),
      at=s.w("in two thousand seven"))
s.add(label("2007", 560, 490), at=s.w("in two thousand seven", 0.3))
s.add(label("three bridges in one place", 1580, 820), at=s.w("three bridges"))

s = S("p082")
t2 = s.w("she twisted")
t3 = s.w("and she fell")
s.add(text("Gertie's life in three beats", 960, 110, 56), at=0.2)
s.add(ribbon(160, 620, 420, 30, waves=1.5, period=2.6, energy=True, breathe=3.5, width=9), at=s.w("she bounced"))
s.add(label("bounced", 390, 220), at=s.w("she bounced"))
s.add(label("energy drained away", 390, 600), at=s.w("drained away"))
s.add(deck(960, 420, 380, 36, amp=22, period=3.5, pool=4.0), at=t2)
s.add(label("twisted", 960, 220), at=t2)
s.add(label("energy poured in", 960, 600, color="accent"), at=s.w("poured in"))
els, _ = bucket_scene(1560, 400, 220, 220, level=0.9, tap_flow=1.0, leak=0.5, stream=False)
s.add(els, at=t3)
s.add(bucket_fill(0.95, 1560, 400, 220, 220), at=t3 + 0.2)
s.add(path([(1670, 402), (1695, 450), (1702, 600)], "accent", 14), path([(1450, 402), (1425, 450), (1418, 600)], "accent", 14), at=s.w("bucket overflowed"))
s.add(label("fell", 1700, 220), at=t3)

s = S("p083")
t_never = s.w("the wind never")
t_push = s.w("it gave her")
t_tore = s.w("she tore herself")
s.add(text("Did the wind match Gertie's rhythm?", 960, 200, 56), at=0, until=t_never)
s.add(text("It never did.", 960, 400, 64), at=s.w("it never did"), until=t_push)
s.add(wind(200, 700, [330, 420, 510, 600], "ink", 7, 26), at=t_push, until=t_tore)
s.add(label("a steady push", 450, 220), at=t_push, until=t_tore)
s.add(deck(1220, 470, 560, 50, amp=22, period=4.0), at=s.w("her own twisting"), until=t_tore)
s.add(metronome(1220, 690, 150, amp=22, period=4.0, color="accent"), at=s.w("her own twisting", 0.4), until=t_tore)
s.add(deck(960, 420, 640, 56, angle=12), at=t_tore)
s.add(text("She tore herself apart.", 960, 680, 72), at=t_tore + 0.3)

s = S("p084")
t_share = s.w("share it with")
t_q = s.w("and tell us")
s.add(man(260, 900, 320, "wave"), at=0)
b84 = Bridge(760, 1260, 420, 230, 180, water_y=560)
s.add(bridge_1950(b84, 28), b84.water(x0=500), at=0.3, until=t_share)
s.add(box(620, 660, 900, 760, "Like", size=48), at=s.w("give the video a like"), until=t_share)
s.add(box(1000, 660, 1400, 760, "Subscribe", size=48), at=s.w("and subscribe"), until=t_share)
s.add(label("one famous disaster at a time", 1010, 140), at=s.w("one famous disaster"), until=t_share)
s.add(man(260, 900, 320, "point_right"), at=t_share)
s.add(textbook(700, 560, 300, 200), at=t_share)
s.add(man(1200, 860, 320, "cheer", "smile"), at=s.w("resonance in school"), until=t_q)
s.add(label("it was resonance!", 1200, 360), at=s.w("resonance in school"), until=t_q)
s.add(text("?", 1300, 420, 260), at=t_q)
s.add(text("Which disaster next?", 1300, 720, 64), at=s.w("which disaster"))
