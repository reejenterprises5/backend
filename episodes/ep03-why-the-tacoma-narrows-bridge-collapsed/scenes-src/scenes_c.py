"""Chapters 5-6: the morning of 7 November; the fall (p034-p050)."""
from common_ep import *  # noqa

WS = [(820, 60), (840, 200), (860, 330), (880, 470), (870, 600), (850, 760)]
ES = [(1110, 60), (1090, 200), (1060, 330), (1040, 470), (1060, 600), (1080, 760)]

# ======================= CH5
s = S("p034")
t_w = s.w("a steady wind")
s.add(calendar(960, 430, "1940", "Thursday,\nNovember 7", 520, 380, 64), at=0, until=t_w)
s.add(path(WS, "ink", 8, dur=0.8), path(ES, "ink", 8, dur=0.8), at=t_w)
s.add(label("the Narrows", 960, 820), at=t_w + 0.2)
for i, x in enumerate((910, 960, 1010)):
    s.add(arrow((x, 90), (x, 700), "ink", 7, 26, dur=1.0), at=t_w + 0.6 + 0.2 * i)
s.add(label("about 42 mph", 1400, 240), at=s.w("forty-two miles"))
s.add(label("(about 68 km/h)", 1400, 310), at=s.w("sixty-eight"))
s.add(man(1500, 760, 260, "think", "surprised", wear="hat"), at=s.w("strong wind"))
s.add(label("hard to walk", 1500, 440 - 60), at=s.w("walking hard work"), until=s.w("but it's nothing"))
s.add(label("not a hurricane", 500, 400), at=s.w("nothing like"))
s.add(guide("stand"), at=0.3)

s = S("p035")
t_far = s.w("farquharson is out")
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.water(x0=420), at=0, until=t_far)
s.add(GB.ribbon(70, waves=1.5, period=3.0, width=10), at=0, until=t_far)
s.add(path([(GB.tx0 - GB.side, GB.y), (GB.tx0, GB.y)], "ink", 10), path([(GB.tx1, GB.y), (GB.tx1 + GB.side, GB.y)], "ink", 10),
      at=0, until=t_far)
s.add(label("much bigger bounce", 960, 160), at=s.w("much bigger"), until=t_far)
bx = GB.tx0 - GB.side + 40
s.add(path([(bx, GB.y - 6), (bx, GB.y - 120)], "ink", 8), path([(bx - 10, GB.y - 80), (bx + 180, GB.y - 80)], "ink", 12),
      at=s.w("closed to traffic", -0.5), until=t_far)
s.add(box(bx - 20, GB.y - 230, bx + 200, GB.y - 140, "CLOSED", size=44), at=s.w("closed to traffic"), until=t_far)
s.add(ribbon(420, 1820, 300, 46, waves=1.0, period=3.0, width=12, pin="none", men=[0.62], man_h=150, wear="glasses"),
      at=t_far)
s.add(label("Farquharson, filming", 1290, 110), at=t_far + 0.3)
s.add(camera_tripod(700, 860, 220), at=s.w("with his cameras"))
s.add(paper(1350, 640, 320, 300, 5, "notes", 34), at=s.w("what he's been"))
s.add(path([(1220, 740), (1260, 715), (1300, 760), (1340, 712), (1380, 762), (1420, 716), (1460, 755)], "ink", 4, dur=1.2),
      at=s.w("happening right"))
s.add(man(200, 900, 300, "point_right", **FARQ), at=s.w("what he's been"))

s = S("p036")
t_band = s.w("a cable band is")
t_slip = s.w("and when it slips")
s.add(path([(300, 260), (1700, 460)], "ink", 34, dur=0.8), at=0)
s.add(label("main cable", 600, 170), at=0.3, until=t_band)
s.add(path([(1000, 360), (1000, 820)], "ink", 8), path([(940, 820), (1060, 820)], "ink", 12), at=0.5, until=t_slip)
s.add(box(965, 320, 1035, 400, width=10), at=s.w("a cable band slips"), until=t_slip)
s.add(label("cable band", 1250, 230, to=(1040, 340)), at=s.w("cable band slips", 0.3))
s.add(label("a steel clamp holding the hangers", 1420, 600), at=s.w("steel clamp"), until=t_slip)
s.add(box(1125, 340, 1195, 420, width=10), path([(1160, 380), (1160, 820)], "ink", 8), path([(1100, 820), (1220, 820)], "ink", 12),
      at=t_slip)
for a_ in range(6):
    an = a_ * math.pi / 3
    s.add(path([(1160 + math.cos(an) * 60, 380 + math.sin(an) * 60), (1160 + math.cos(an) * 90, 380 + math.sin(an) * 90)], "ink", 6, dur=0.15),
          at=t_slip, until=t_slip + 1.2)
s.add(arrow((1000, 470), (1130, 488), "ink", 6, 22), at=t_slip)
s.add(label("it slips!", 960, 560), at=t_slip + 0.3)
s.add(guide("stand", "surprised"), at=s.w("motion changes"))

s = S("p037")
t_tw = s.w("now she starts")
t_end = s.w("seen from the end")
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.side_decks(), at=0, until=t_end)
s.add(GB.ribbon(55, mode="stand", waves=1, period=2.4, width=10), at=0, until=t_tw)
s.add(label("bouncing, like a skipping rope", 960, 160), at=s.w("skipping rope", -0.6), until=t_tw)
s.add(twist_edges(GB, 40, 4.5, 16), at=t_tw, until=t_end)
s.add(label("twisting", 960, 160), at=t_tw + 0.3, until=t_end)
s.add(deck(960, 470, 760, 56, amp=24, period=4.5, centre=True, man=0.82, man_h=110), at=t_end)
s.add(label("seen from the end", 960, 140), at=t_end + 0.2)
s.add(label("middle stays put", 960, 800, to=(960, 490)), at=s.w("middle of the road"))
s.add(guide("point_right"), at=s.w("then they swap"))

s = S("p038")
t_lp = s.w("the lamp posts")
t_go = s.w("and this time")
s.add(deck(960, 400, 900, 60, amp=28, period=4.5, centre=True), at=0)
s.add(label("the tilt is enormous", 960, 90), at=0.3, until=t_lp)
s.add(lamp_row(560, 1360, 860, 6, 190, 16, 4.5), at=t_lp)
s.add(label("lamp posts swing", 1650, 760), at=t_lp + 0.3, until=t_go)
s.add(path([(1620 + 110 * math.cos(a_ / 20 * 1.7 * math.pi), 640 + 110 * math.sin(a_ / 20 * 1.7 * math.pi)) for a_ in range(21)],
           "ink", 7, dur=1.0), at=s.w("keeps on going"))
s.add(arrow((1620 + 110 * math.cos(1.7 * math.pi) - 10, 640 + 110 * math.sin(1.7 * math.pi) - 30),
            (1620 + 110 * math.cos(1.7 * math.pi) + 10, 640 + 110 * math.sin(1.7 * math.pi) + 6), "ink", 7, 26), at=s.w("keeps on going", 0.9))
s.add(label("it doesn't fade", 1620, 450 - 40 - 20 + 30), at=s.w("doesn't fade"))
s.add(guide("stand", "surprised"), at=0)

s = S("p039")
t_bk = s.w("it's building up")
s.add(deck(700, 380, 760, 56, amp=24, period=4.5, centre=True, pool=11.0), at=0)
s.add(label("energy pours in", 700, 100, color="accent"), at=s.w("a little more orange"))
sc, lp, rp = scale(1480, 600, 240, 0, 860, 150, 90)
sct, lpt, rpt = scale(1480, 600, 240, 60, 860, 150, 90)
s.add(sc, at=0.3, until=t_bk)
s.add(sct, at=t_bk)
s.add(label("in", lpt[0], 470, color="accent"), dot(lpt[0], lpt[1] - 14, 26), at=t_bk + 0.2)
s.add(label("out", rpt[0], 380), dot(rpt[0], rpt[1] - 10, 12, "muted"), at=t_bk + 0.2)
s.add(label("not leaking away", 700, 760), at=s.w("it isn't leaking"), until=t_bk)
s.add(label("twist after twist", 700, 760), at=s.w("twist after twist"))

s = S("p040")
t_dog = s.w("with his daughter's")
s.add(car(760, 760, 560, driver=True), at=0)
s.add(label("Leonard Coatsworth", 760, 180, to=(800, 395)), at=0.4)
s.add(label("Tacoma News Tribune editor", 760, 260), at=s.w("an editor"), until=t_dog)
s.add(card(1500, 540, 440, 420), at=t_dog)
s.add(dog(1490, 700, 1.9), at=t_dog + 0.2, dur=0.8)
s.add(label("Tubby", 1500, 400), at=s.w("named tubby"))
s.add(label("a cocker spaniel", 1500, 800), at=s.w("cocker spaniel"))

# tilted-deck helper for the next scenes (end-on road, car and Coatsworth on it)
def tilted(angle, cx=960, cy=560, L=1300):
    a = math.radians(angle)
    pt = lambda u: (cx + u * math.cos(a), cy + u * math.sin(a))
    return a, pt

s = S("p041")
t_out = s.w("he climbed out")
t_heave = s.w("but the deck")
seq = [(0, -6), (s.w("near the middle", 1.0), 7), (s.w("so violent"), -9), (t_out, 6), (t_out + 2.0, -8), (t_heave, 9),
       (t_heave + 2.2, -10)]
for i, (t0, ang) in enumerate(seq):
    t1 = seq[i + 1][0] if i + 1 < len(seq) else None
    a, pt = tilted(ang)
    kw = dict(at=t0, until=t1, dur=0.15)
    s.add(path([pt(-640), pt(640)], "ink", 14), **kw)
    s.add(path([pt(-640), (pt(-640)[0], pt(-640)[1] + 60)], "ink", 14), path([pt(640), (pt(640)[0], pt(640)[1] + 60)], "ink", 14), **kw)
    cx_, cy_ = pt(-120)
    s.add(car(cx_, cy_ - 8, 300, driver=(t0 < t_out), dog=True, ang=ang), **kw)
    if t0 >= t_out:
        mx, my = pt(250 if t0 < t_heave else 420)
        if t0 < t_heave:
            s.add(man(mx, my - 8, 240, "point_left", "none", **COATS), **kw)
        else:
            s.add(crawler(mx, my - 6, 1.1), **kw)
s.add(label("the car stops", 960, 150), at=s.w("couldn't drive"), until=t_out)
s.add(label("Coatsworth climbs out", 960, 150), at=t_out, until=t_heave)
s.add(label("he holds on to the curb", 960, 150), at=s.w("too much"))

s = S("p042")
t_tow = s.w("toward the tower")
t_made = s.w("he made it")
s.add(path([(120, 720), (1800, 680)], "ink", 14), path([(120, 720), (120, 780)], "ink", 14), at=0)
s.add(label("hands and knees", 600, 260), at=s.w("hands and knees"), until=t_made)
xs = [220, 400, 580, 760, 940, 1120, 1280]
n = len(xs)
for i, x in enumerate(xs):
    t0 = s.w("he got down", 1.6 * i)
    t1 = s.w("he got down", 1.6 * (i + 1)) if i < n - 1 else t_made
    s.add(crawler(x, 718 - (x - 120) * 40 / 1680, 1.2), at=t0, until=t1, dur=0.1)
for i, (h, x) in enumerate(((260, 1620), (420, 1640), (560, 1660))):
    t0 = s.w("tilting deck", 0) if i == 0 else (t_tow if i == 1 else s.w("and safety"))
    t1 = t_tow if i == 0 else (s.w("and safety") if i == 1 else None)
    s.add(path([(x - 34, 690), (x - 30, 690 - h), (x + 30, 690 - h), (x + 34, 690)], "ink", 10, dur=0.3), at=t0, until=t1)
s.add(label("the tower", 1660, 80), at=s.w("and safety"))
s.add(man(1460, 690, 260, "sit", "smile", **COATS), at=t_made)
s.add(label("safe", 1300, 300), at=t_made + 0.4)

s = S("p043")
t_back = s.w("they both had")
s.add(path([(120, 760), (1800, 760)], "ink", 14), at=0)
s.add(car(1500, 752, 360, dog=True), at=0)
s.add(man(500, 760, 250, "walk", "none", wear="cap"), man(760, 760, 250, "walk", "none", **FARQ), at=s.w("two other men"), until=t_back)
s.add(label("Howard Clifford", 420, 380), at=s.w("howard clifford"), until=t_back + 1.5)
s.add(label("Prof. Farquharson", 840, 300), at=s.w("professor farquharson"), until=t_back + 1.5)
s.add(label("Tubby stayed in the car", 1500, 380), at=s.w("too frightened"))
s.add(man(420, 760, 250, "walk", "none", flip=True, wear="cap"), man(680, 760, 250, "walk", "none", flip=True, **FARQ), at=t_back)
s.add(arrow((640, 860 - 40), (300, 860 - 40), "ink", 6, 22), at=t_back + 0.4)

s = S("p044")
t_film = s.w("their footage")
s.add(man(170, 900, 300, "stand", wear="hat"), man(320, 900, 280, "point_right", "smile", wear="cap"), at=0)
s.add(camera_tripod(560, 860, 220), at=0.4)
s.add(label("Elliott and Monroe,\nThe Camera Shop", 470, 260), at=s.w("barney elliott"))
s.add(film_strip(820, 330, 4, 200, 150, (-14, 10, -20, 16)), at=t_film, dur=1.2)
s.add(label("one of the most famous films", 1300, 230), at=s.w("most famous film"), until=s.w("decades later"))
s.add(box(1180, 640, 1600, 820, width=8), path([(1180, 690), (1600, 690)], "ink", 6), at=s.w("decades later"))
s.add(label("National Film Registry, 1998", 1390, 595), at=s.w("national film registry"))
s.add(path([(1360, 740), (1420, 740)], "ink", 8), at=s.w("national film registry"))

# ======================= CH6 THE FALL (quiet)
s = S("p045")
t_h = s.w("the hangers")
t_snap = s.w("began to snap")
t_tore = s.w("a long section")
s.add(clockface(1700, 160, 70, (0.05, -0.55), (0.2, -0.8)), at=0)
s.add(label("just after 11 a.m.", 1700, 290), at=0.3)
s.add(GB.towers(), GB.main_cable(), GB.side_cables(), GB.side_decks(), GB.water(x0=420), at=0)
s.add(twist_edges(GB, 38, 4.5, 16), at=0, until=t_tore)
s.add(spark(960, GB.y, 56), at=0, until=t_tore)
s.add(GB.hangers(), at=0, until=t_snap)
s.add(label("hangers", 960, 160, to=(GB.hanger_xs()[4], GB.cable_y(GB.hanger_xs()[4]) + 30)), at=t_h, until=t_tore)
s.add(GB.hangers(skip=(5, 6, 7, 8, 9)), at=t_snap)
for i, x in enumerate(GB.hanger_xs()[4:9]):
    cy = GB.cable_y(x)
    s.add(path([(x, cy), (x, cy + 40 + 10 * (i % 2))], "muted", 4), at=t_snap + 0.3 * i)
s.add(path([(GB.tx0, GB.y), (760, GB.y)], "ink", 10), path([(1160, GB.y), (GB.tx1, GB.y)], "ink", 10), at=t_tore)
s.add(path([(780, GB.y + 60), (1140, GB.y + 110)], "muted", 10), at=t_tore, until=s.w("dropped into"))
s.add(wave_marks(960, GB.water_y - 20, 3, 60, 20, "ink"), at=s.w("dropped into", 0.5))
for i, (dx, dy) in enumerate(((-150, -120), (120, -150), (-60, 90), (200, 40), (-230, 30), (40, -210))):
    s.add(spark(960 + dx, GB.y + dy, 16, rays=6), at=t_tore + 0.1 * i, until=t_tore + 2.5 + 0.4 * i)

s = S("p046")
t_sag = s.w("the side spans")
t_tow = s.w("but the two towers")
pieces = [(GB.tx0, 640), (640, 760), (1160, 1280), (1280, GB.tx1)]
s.add(GB.towers(), GB.side_cables(), GB.water(x0=420), at=0)
s.add(GB.main_cable(), at=0, until=t_tow)
s.add(GB.hangers(skip=(5, 6, 7, 8, 9)), at=0, until=t_tow)
s.add(GB.side_decks(), at=0, until=t_sag)
for i, (a, b) in enumerate(pieces):
    s.add(path([(a, GB.y), (b, GB.y)], "ink", 10), at=0, until=s.w("piece by piece", 0.8 * i + 0.4))
s.add(label("piece by piece", 960, 160), at=s.w("piece by piece"), until=t_sag)
s.add(GB.side_decks(droop=70), at=t_sag)
s.add(label("the side spans sag", 960, 160), at=t_sag + 0.2, until=t_tow)
s.add(GB.main_cable(slack=50), at=t_tow)
s.add(label("towers and cables still standing", 960, 160), at=t_tow + 0.3)

s = S("p047")
t_np = s.w("not a single")
calm = Bridge(560, 1360, 560, 280, 280)
s.add(calm.towers(), calm.main_cable(slack=50), calm.side_cables(), calm.side_decks(droop=70), at=0, until=t_np, dur=1.0)
s.add([path([(240, 730 + 34 * r), (1680, 730 + 34 * r)], "muted", 5, dur=1.2) for r in range(2)], at=0.4, until=t_np)
s.add(circ(960, 400, 60, width=5, color="muted"), path([(960, 460), (960, 478)], "muted", 4), circ(960, 492, 12, width=4, color="muted"),
      at=s.w("tubby was the only"), until=t_np, dur=1.0)
s.add(text("No person died.", 960, 450, 80), at=t_np + 0.2, dur=1.0)

s = S("p048")
t_cal = s.w("a bridge that")
t_one = s.w("in a single morning")
s.add(path([(120, 860), (1800, 860)], "ink", 8), at=0)
for i in range(6):
    x = 380 + i * 230
    s.add(man(x, 856, 210, "stand", "none", face=False), at=0.2 + 0.2 * i)
    s.add(path([(x + 4, 744), (x + 44, 744)], "ink", 5), path([(x + 12, 744), (x + 14, 724), (x + 34, 724), (x + 36, 744)], "ink", 5),
          at=0.6 + 0.2 * i)
s.add(label("hard to believe", 960, 120), at=s.w("hard to believe"), until=t_cal)
s.add(box(360, 220, 1560, 320, width=7), at=t_cal, until=t_one)
for k in range(1, 19):
    x = 360 + 1200 * k / 19
    s.add(path([(x, 220), (x, 320)], "muted", 3, dur=0.1), at=t_cal + 0.03 * k, until=t_one)
s.add(label("late 1938", 360 + 80, 380), label("November 1940", 1560 - 120, 380), at=t_cal + 0.5, until=t_one)
s.add(label("about 19 months to build", 960, 140), at=s.w("nineteen months"), until=t_one)
s.add(clockface(960, 330, 120, (0.05, -0.55), (0.2, -0.8)), at=t_one)
s.add(label("one morning", 960, 120), at=t_one + 0.3)

s = S("p049")
t_push = s.w("two towers")
small = Bridge(660, 1260, 520, 300, 200, water_y=640)
s.add(small.towers(), small.main_cable(slack=40), small.side_cables(), small.side_decks(droop=50), small.water(x0=420), at=0, until=t_push)
s.add(label("afterwards", 960, 150), at=0.3, until=t_push)
big = Bridge(460, 1460, 560, 200, 300, water_y=720)
s.add(big.towers(), big.main_cable(slack=60), big.side_cables(), big.water(x0=420), at=t_push)
s.add(big.side_decks(droop=80), at=t_push)
for i, x in enumerate(big.hanger_xs()):
    s.add(path([(x, big.cable_y(x) + 60 * 4 * ((x - big.tx0) / (big.tx1 - big.tx0)) * (1 - (x - big.tx0) / (big.tx1 - big.tx0))),
                (x, big.cable_y(x) + 60 * 4 * ((x - big.tx0) / (big.tx1 - big.tx0)) * (1 - (x - big.tx0) / (big.tx1 - big.tx0)) + 30 + 8 * (i % 3))],
               "muted", 4, dur=0.2), at=t_push + 0.5)
s.add(dashed((big.tx0, big.y), (big.tx1, big.y), 30, 20, "muted", 6), at=s.w("where a road"))
s.add(label("an empty gap", 960, 120), at=s.w("an empty gap"))

s = S("p050")
t_gone = s.w("just over four")
s.add(GB.towers(), GB.main_cable(slack=50), GB.side_cables(), GB.side_decks(droop=70), at=0)
s.add(GB.water(x0=420, rows=2), at=0, until=s.w("and went still"))
s.add([path([(240, GB.water_y + 34 * r), (1680, GB.water_y + 34 * r)], "muted" if r else "ink", 6 - r * 2, dur=0.8) for r in range(2)],
      at=s.w("and went still"))
for i, (dx, dy) in enumerate(((-300, -40), (-160, -90), (0, -60), (150, -100), (290, -50), (-80, -150), (220, -160))):
    s.add(spark(960 + dx, GB.water_y + dy, 18, rays=6), at=0.2 + 0.15 * i, until=s.w("and went still", 0.25 * i + 0.3))
s.add(dashed((GB.tx0 + 120, GB.y), (GB.tx1 - 120, GB.y), 30, 20, "muted", 6), at=t_gone)
s.add(label("July to November, 1940", 960, 150), at=s.w("after she opened"))
