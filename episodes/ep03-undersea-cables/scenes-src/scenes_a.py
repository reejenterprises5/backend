from lib import *  # noqa

NX, NY, NH = 230, 900, 340  # recurring narrator spot (left, clear of the subtitle box)
SL = (760, 470)             # the cable slice (anatomy chapter, twist callbacks)
SLS = 2.4


def slice_els(cx=SL[0], cy=SL[1], s=SLS, layers=("gel", "tube", "steel", "copper", "shine", "plastic", "fibres"),
              grey=False):
    d = slice_parts(cx, cy, s)
    out = []
    for k in ("plastic", "copper", "shine", "steel", "gel", "tube", "fibres"):
        if k not in layers:
            continue
        for e in d[k]:
            e = dict(e)
            if grey and k != "fibres":
                e["color"] = "#E6E2D8" if k in ("gel", "shine") else GREY
            out.append(e)
    return out


# ======================= INTRO
s = S("p001")
mpt = s.w("most people think")
allx = s.w("almost all of it")
s.add(man(560, 840, 400, "point_right"), at=0, until=allx)
PX, PY = 560 + 0.4 * 400 + 30, 840 - 0.75 * 400 - 20
s.add(phone(PX, PY, 96, 160, 6), at=0.2, until=allx)
for i, t0 in enumerate([0.5, 1.6, 2.7, 3.8, 4.9]):
    s.add(screen_lines(PX, PY - 6, 54, 90, 3 + i % 2, 3), at=t0, until=(t0 + 1.1 if i < 4 else allx), dur=0.15)
s.add(wavy_h(1080, 1800, 600, 10, 7, 6), wavy_h(1120, 1760, 650, 8, 6, 4, "muted"), at=s.w("crosses the ocean", -0.3),
      until=allx)
s.add(text("?", 1440, 420, 150), at=s.w("crosses the ocean"), until=mpt)
s.add(satellite(1220, 170, 1.2), at=mpt, until=allx)
s.add(dashed([(PX + 40, PY - 90), (1180, 220)], color="ink", width=6, t0=s.w("bounces off"), t1=s.w("bounces off", 0.9)),
      until=allx)
s.add(dashed([(1260, 220), (1720, 560)], color="ink", width=6, t0=s.w("bounces off", 0.9), t1=s.w("bounces off", 1.7)),
      until=allx)
s.add(box(1380, 330, 1720, 450, "MYTH", size=72, width=10), at=s.w("reality is completely"), until=allx)
s.add(xmark(1220, 300, 140, width=14), at=s.w("completely different"), until=allx)
# beat 3: below the waves
s.add(wavy_h(80, 1840, 130, 10, 12, 6), at=allx)
s.add(arrow((1780, 190), (1780, 420), width=6, head=24), at=allx)
s.add(path([(80, 780), (1840, 780)], "muted", 6), at=allx + 0.3)
s.add(cable_side(240, 758, 1300, 18), at=s.w("glass cables", -0.2), dur=0.8)
s.add(label("glass cable", 700, 680), at=s.w("glass cables"))
s.add(hose(1380, 758, 1720, 18), at=s.w("garden hose", -0.2), dur=0.6)
s.add(path(arc((1720, 758), (1800, 640), 30), "ink", 6), at=s.w("garden hose"))
s.add(label("garden hose", 1550, 600), at=s.w("garden hose"))
s.add(text("same thickness", 1100, 520, 40, "muted"), at=s.w("about as thick"))

s = S("p002")
s.add(journey_map(), at=0, dur=1.0)
s.add(station(STATION_L[0] + 20, SEA, 70, 50), station(STATION_R[0] - 20, SEA, 70, 50), at=0.6)
s.add(label("~99% of data between continents", 960, 820), at=s.w("ninety-nine percent"))
s.add(map_phone("me"), at=s.w("video call", -1.0))
s.add(map_phone("friend"), at=s.w("video call", -0.6))
s.add(man(ME[0], ME[1], 200, "point_right"), at=s.w("video call"))
s.add(dashed(arc((ME[0] + 80, SEA - 190), (FRIEND[0] - 80, SEA - 190), 70), color="muted", width=4,
             t0=s.w("video call"), t1=s.w("video call", 1.2)), until=s.w("let's call it"))
s.add(spark(332, 323, 18, dur=0.3), at=s.w("one tiny pulse"), until=s.w("let's call it"))
s.add(blink(332, 323, 30, side=(540, 190)), at=s.w("let's call it"))

s = S("p003")
s.add(man(560, 860, 400, "point_right"), at=0)
CARDS = [(1180, 110, 1740, 290), (1180, 330, 1740, 510), (1180, 550, 1740, 730)]
c1, c2, c3 = s.w("survive a trip"), s.w("what keeps it"), s.w("what happens on")
ICONS = [[wavy_h(1260, 1660, 185, 12, 3, 6), wavy_h(1260, 1660, 225, 12, 3, 5, "muted")],
         [path([(1260, 480), (1660, 480)], "muted", 5), circ(1460, 400, 34, width=7),
          box(1444, 434, 1476, 462, width=5, allow_overlap=True)],
         [path([(1260, 640), (1420, 640), (1440, 628), (1450, 652)], "ink", 9),
          path([(1490, 628), (1500, 652), (1520, 640), (1660, 640)], "ink", 9)]]
for (x0, y0, x1, y1), t, ic in zip(CARDS, (c1, c2, c3), ICONS):
    s.add(slide([box(x0, y0, x1, y1, width=7), ic], "from-right"), at=t)
end = s.w("snaps", 0.9)
s.add(spark(1110, 200, 26), at=c1 + 0.4, until=c2)
s.add(spark(1110, 420, 26), at=c2 + 0.4, until=c3)
s.add(spark(1110, 640, 26), at=c3 + 0.4)
s.add(man(560, 860, 400, "cheer"), at=end)

s = S("p004")
mid = s.w("but the real problem")
s.add(satellite(980, 150, 1.0), at=0)
s.add(wavy_h(300, 960, 700, 7, 7, 5), at=s.w("especially to ships", -0.4), until=mid)
s.add(ship(620, 700, 0.45), at=s.w("ships"), until=mid)
s.add(cabin_on_hill(1400, 760), at=s.w("remote places"), until=mid)
s.add(dashed([(960, 190), (640, 620)], width=5, t0=s.w("ships"), t1=s.w("ships", 0.8)), until=mid)
s.add(dashed([(1000, 190), (1390, 600)], width=5, t0=s.w("remote places"), t1=s.w("remote places", 0.8)), until=mid)
s.add(text("why not satellites?", 960, 330, 56), at=0.2, until=s.w("especially to ships"))
# beat 2: pipe vs straw
s.add(slide([path([(240, 300), (1000, 300)], "ink", 10), path([(240, 430), (1000, 430)], "ink", 10),
             path(ellipse(1000, 365, 22, 65, 0, 360), "ink", 8)], "from-left"), at=mid)
s.add(label("1 cable", 620, 230), at=mid + 0.4)
s.add(slide([path([(240, 640), (1000, 640)], "ink", 4), path([(240, 652), (1000, 652)], "ink", 4)], "from-left"),
      at=s.w("how much they"))
s.add(label("1 satellite", 620, 590, size=40), at=s.w("how much they"))
cnt = s.w("hundreds of terabits")
for i, (t, d0, d1) in enumerate([("1 Tbit/s", -1.6, -0.8), ("10 Tbit/s", -0.8, 0.0)]):
    b_ = box(1180, 300, 1760, 430, t, size=56, width=8)
    s.add(slide([b_], "from-right") if i == 0 else b_, at=cnt + d0, until=cnt + d1, dur=0.2)
s.add(box(1180, 300, 1760, 430, "100s of Tbit/s", size=56, width=8), at=cnt, dur=0.2)
s.add(text("1 terabit = 1,000,000,000,000 bits", 1470, 480, 30, "muted"), at=s.w("a terabit is"))

s = S("p005")
L_BLOB = [(90, 260), (330, 210), (520, 300), (560, 520), (470, 760), (220, 800), (100, 620), (90, 260)]
R_BLOB = [(1360, 300), (1560, 210), (1820, 270), (1830, 600), (1700, 790), (1420, 760), (1360, 520), (1360, 300)]
s.add(path(L_BLOB, "ink", 8, dur=0.7), path(R_BLOB, "ink", 8, dur=0.7), at=0)
for x, y in [(230, 470), (330, 470), (430, 470), (280, 650), (380, 650)]:
    s.add(man(x, y, 90, "point_right"), at=s.w("picture every"))
for x, y in [(1500, 470), (1600, 470), (1700, 470), (1550, 650), (1650, 650)]:
    s.add(man(x, y, 90, "point_left"), at=s.w("picture every", 0.3))
s.add(wavy_h(600, 1320, 560, 8, 6, 4, "muted"), wavy_h(600, 1320, 760, 8, 6, 4, "muted"), at=0.4)
tr = s.w("a satellite sends")
s.add(path([(960, 120), (960, 170), (1020, 170), (1020, 220)], "ink", 14), path([(930, 140), (990, 140)], "ink", 8),
      at=tr)
for k in range(4):
    s.add(dot(1020, 250 + 26 * (k % 2), 6, "ink"), at=tr + 0.5 + 0.6 * k, until=tr + 1.1 + 0.6 * k)
s.add(label("satellite", 1180, 190), at=tr + 0.2)
rv = s.w("a cable sends")
s.add(wavy_h(520, 1400, 620, 14, 4, 8), wavy_h(520, 1400, 720, 14, 4, 8), at=rv, dur=0.7)
for x in (700, 960, 1220):
    s.add(arrow((x - 60, 670), (x + 60, 670), width=6, head=22), at=rv + 0.6)
s.add(label("cables", 960, 820), at=rv + 0.3)

s = S("p006")
EC = (430, 600)
s.add(circ(EC[0], EC[1], 210, width=8), at=0)
s.add(path([(330, 470), (420, 520), (500, 470), (540, 560)], "muted", 5), path([(320, 650), (400, 700), (460, 660)], "muted", 5),
      at=0.3)
far = s.w("thirty-six thousand", -0.6)
s.add(satellite(960, 110, 0.8), at=far)
s.add(dashed([(330, 400), (920, 130)], width=5, t0=s.w("climb all the way"), t1=s.w("climb all the way", 1.0)))
s.add(dashed([(1000, 130), (580, 420)], width=5, t0=s.w("come back down"), t1=s.w("come back down", 0.9)))
s.add(label("36,000 km up", 1300, 120), at=s.w("kilometres up"))
st = s.w("light in a cable")
s.add(path([(1080, 560), (1200, 560), (1260, 640)], "ink", 8), path([(1660, 640), (1720, 560), (1840, 560)], "ink", 8),
      at=st - 0.3)
s.add(path([(1260, 640), (1660, 640)], "muted", 5), at=st - 0.2)
s.add(path([(1240, 625), (1680, 625)], "accent", 9, dur=0.6), at=s.w("straight across"))
sw = s.w("newer low satellites")
for k in range(7):
    a = math.radians(-160 + k * 40)
    x, y = EC[0] + math.cos(a) * 290, EC[1] + math.sin(a) * 290
    if y > 860:
        continue
    s.add(satellite(x, y, 0.32), at=sw + 0.2 * k)
    s.add(path([(x - 5, y + 16), (x - 5, y + 50)], "ink", 3), path([(x + 5, y + 16), (x + 5, y + 50)], "ink", 3),
          at=s.w("only a sliver") + 0.1 * k)

s = S("p007")
G = (700, 450, 320)
s.add(circ(G[0], G[1], G[2], width=8), at=0)
ep1 = s.w("in episode one")
for k, rx in enumerate([300, 200, 90, 20, 120, 240]):
    t0 = 0.2 + k * 0.5
    s.add(path(ellipse(G[0], G[1], rx, G[2], 0, 360), "muted", 4), at=t0, until=t0 + 0.5 if k < 5 else None, dur=0.2)
s.add(path([(G[0] - 300, G[1] - 100), (G[0] + 300, G[1] - 100)], "muted", 4), path([(G[0] - 310, G[1] + 60), (G[0] + 310, G[1] + 60)], "muted", 4),
      at=0.3)
CBL = [arc((480, 260), (900, 300), 40), arc((420, 430), (980, 520), 30), arc((470, 640), (950, 600), -30),
       arc((560, 190), (820, 700), 60), arc((620, 740), (980, 380), -50)]
for k, c in enumerate(CBL):
    s.add(path(c, "ink", 6, dur=0.5), at=s.w("a few hundred", 0.4 * k))
s.add(label("~600 cable systems", 700, 850), at=s.w("six hundred systems"))
# callbacks
pyl = 1420
s.add(slide([path([(pyl - 70, 520), (pyl, 220), (pyl + 70, 520)], "ink", 7), path([(pyl - 80, 300), (pyl + 80, 300)], "ink", 6),
             path([(pyl - 60, 360), (pyl + 60, 360)], "ink", 6), path([(pyl - 50, 360), (pyl + 30, 450)], "ink", 4),
             path([(pyl + 50, 360), (pyl - 30, 450)], "ink", 4)], "from-right"), at=ep1, until=s.w("today"))
s.add(label("Ep 1", pyl, 600, size=36), at=ep1, until=s.w("today"))
s.add(battery_h(1680, 380, 160, 70), at=s.w("episode two"), until=s.w("today"))
for i in range(3):
    s.add(path([(1630 + i * 45, 360), (1630 + i * 45, 400)], "ink", 18, dur=0.2), at=s.w("episode two", 0.3),
          until=s.w("today"))
s.add(label("Ep 2", 1680, 600, size=36), at=s.w("episode two"), until=s.w("today"))
td = s.w("today")
s.add(cable_side(1180, 560, 1800, 22), at=td, dur=0.5)
s.add(spark(1500, 520, 24, dur=0.3), at=s.w("hidden job"), until=s.w("and we'll get"))
s.add(spark(1500, 500, 34, dur=0.3), at=s.w("and we'll get"))
s.add(text("?", 1610, 380, 120), at=s.w("and we'll get"))

s = S("p008")
s.add(phone(260, 470, 130, 230, 7), at=0)
s.add(circ(245, 440, 26, width=5), path([(205, 520), (245, 480), (285, 520)], "ink", 5), at=0.3)
RT = (700, 520)
for k, r in enumerate((60, 110, 160)):
    s.add(path(ellipse(340, 470, r, r, -40, 40, 10), "ink", 6), at=s.w("radio waves", 0.25 * k), dur=0.3)
s.add(box(RT[0] - 90, RT[1] - 40, RT[0] + 90, RT[1] + 40, width=7), path([(RT[0] - 50, RT[1] - 40), (RT[0] - 70, RT[1] - 110)], "ink", 6),
      path([(RT[0] + 50, RT[1] - 40), (RT[0] + 70, RT[1] - 110)], "ink", 6), at=s.w("over wi-fi", -0.5))
s.add(label("Wi-Fi", 470, 330), at=s.w("over wi-fi"))
LZ = (1060, 520)
s.add(path([(RT[0] + 90, RT[1]), (LZ[0] - 90, LZ[1])], "ink", 7, dur=0.6), at=s.w("electricity in a wire"))
s.add(box(LZ[0] - 90, LZ[1] - 60, LZ[0] + 90, LZ[1] + 60, "laser", size=44, width=8), at=s.w("then a laser", -0.3))
s.add(path([(LZ[0] + 90, LZ[1]), (1840, LZ[1])], "ink", 4), path([(LZ[0] + 90, LZ[1] - 14), (1840, LZ[1] - 14)], "muted", 2),
      path([(LZ[0] + 90, LZ[1] + 14), (1840, LZ[1] + 14)], "muted", 2), at=s.w("glass fibre", -0.5))
bits = "1011010"
fl = s.w("each flash")
for i, b in enumerate(bits):
    x = 1240 + i * 85
    if b == "1":
        s.add(dot(x, LZ[1], 13, "ink"), at=s.w("flashes of light", 0.15 * i))
    s.add(text(b, x, LZ[1] - 70, 40, "muted"), at=fl + 0.12 * i)
s.add(blink(1240 + 7 * 85, LZ[1], 26, side=(1650, 700)), at=s.w("one of them is"))

s = S("p009")
GY = 500
s.add(path([(80, GY), (980, GY)], "ink", 7), at=0)
for x in (180, 360, 540, 720, 900):
    s.add(house(x, GY, 1.0), at=0.1 + x / 2000)
CAB = [(80, GY + 70), (1000, GY + 70), (1120, GY + 70), (1180, GY)]
s.add(path([(80, GY + 70), (1180, GY + 70)], "ink", 6, dur=0.6), at=0.2)
s.travel(CAB[:2], 0.4, s.w("to a quiet", 0.0), n=10, r=24, until_last=s.w("to a quiet", 0.3))
LS = (1180, GY)
s.add(station(LS[0], GY, 200, 140), at=s.w("quiet building"))
s.add(label("landing station", LS[0], GY - 250), at=s.w("landing station"))
s.add(path([(980, GY), (1300, GY), (1520, 600), (1860, 760)], "ink", 7), at=s.w("near the coast"))
s.add(wavy_h(1450, 1860, 560, 8, 5, 5), at=s.w("by the beach"))
DIVE = [(1000, GY + 70), (1180, GY + 70), (1320, GY + 70), (1520, 640), (1840, 790)]
s.add(path([(1120, GY + 70), (1180, GY + 70)], "ink", 6), at=s.w("to a quiet"))
s.add(path(DIVE[1:], "ink", 6, dur=0.8), at=s.w("dives under"))
s.add(spark(LS[0], GY + 70, 24), at=s.w("to a quiet", 0.3), until=s.w("dives under"))
s.travel(DIVE[1:], s.w("dives under"), s.w("out into the sea", 0.8), n=10, r=24)

# ======================= ANATOMY
s = S("p010")
b2 = s.w("right in the middle")
s.add(cable_side(240, 600, 1000, 34), at=0, until=b2)
s.add(man(620, 860, 300, "point_right"), at=0.3, until=b2)
saw = [(770 + (12 if i % 2 else 0), 540 + i * 18) for i in range(8)]
s.add(path(saw, "ink", 6), path([(740, 640), (770, 666)], "ink", 12), at=s.w("slice the cable", -0.3), until=b2)
s.add(rings_side(1360, 470, 1.6), at=s.w("like a tree trunk", -0.3), until=b2)
s.add(label("cut end", 1360, 230), at=s.w("like a tree trunk"), until=b2)
s.add(circ(SL[0], SL[1], 270, width=6), at=b2, dur=0.6)
s.add(path(ellipse(SL[0], SL[1], 70, 70, 0, 360), "muted", 4), at=b2 + 0.2)
for dx, dy in ((-30, -20), (30, -28), (-12, 34), (36, 22)):
    s.add(dot(SL[0] + dx, SL[1] + dy, 14), at=s.w("glass fibres", -0.2))
s.add(label("glass fibres", 1300, 250, to=(SL[0] + 40, SL[1] - 40)), at=s.w("glass fibres"))
pr = s.w("they work in pairs")
s.add(path([(1140, 560), (1760, 560)], "accent", 8), path([(1140, 680), (1760, 680)], "accent", 8), at=pr, dur=0.5)
s.add(arrow((1300, 610), (1600, 610), width=6, head=22), at=s.w("one for each"))
s.add(arrow((1600, 730), (1300, 730), width=6, head=22), at=s.w("travel back", -0.3))
s.add(label("to your friend", 1450, 480, size=36), at=s.w("one for each"))
s.add(label("back to you", 1450, 800, size=36), at=s.w("travel back"))

s = S("p011")
s.add(slice_els(layers=("fibres",)), at=0)
s.add(slice_els(layers=("gel", "tube")), at=s.w("inside a tube", -0.2))
s.add(slice_els(layers=("fibres",)), at=s.w("inside a tube"))
s.add(label("gel", 1250, 200, to=(SL[0] + 40, SL[1] - 30)), at=s.w("soft gel"))
s.add(slice_els(layers=("steel",)), at=s.w("steel wires", -0.3))
s.add(label("steel wires", 1300, 360, to=(SL[0] + 150, SL[1] - 50)), at=s.w("steel wires"))
s.add(slide([bridge(1180, 1800, 720, 190), path([(1180, 720), (1180, 800)], "muted", 5),
             path([(1800, 720), (1800, 800)], "muted", 5)], "from-right"), at=s.w("on a bridge"))

s = S("p012")
full = s.w("and that's it")
s.add(slice_els(layers=("gel", "tube", "steel", "fibres")), at=0, until=full + 0.8)
s.add(slice_els(layers=("copper", "shine")), at=s.w("layer of copper", -0.2), until=full + 0.8)
s.add(slice_els(layers=("gel", "tube", "steel", "fibres")), at=s.w("layer of copper"), until=full + 0.8)
s.add(label("copper", 1330, 230, to=(SL[0] + 140, SL[1] - 140)), at=s.w("layer of copper"), until=full + 0.8)
s.add(spark(SL[0] + 225, SL[1] - 40, 22), at=s.w("remember this copper"), until=full + 0.8)
s.add(slice_els(layers=("plastic",)), at=s.w("plastic insulation", -0.5), until=full + 0.8)
s.add(slice_els(layers=("copper", "shine", "gel", "tube", "steel", "fibres")), at=s.w("plastic insulation", -0.3),
      until=full + 0.8)
s.add(label("plastic", 1330, 650, to=(SL[0] + 250, SL[1] + 90)), at=s.w("plastic insulation"), until=full + 0.8)
hz = full + 0.8
s.add(slice_els(cx=700, cy=480, s=1.0), at=hz)
s.add(slide([circ(1180, 480, 100, width=12), circ(1180, 480, 70, width=6),
             path([(1180, 380), (1760, 300)], "ink", 8), path([(1180, 580), (1760, 500)], "ink", 8)], "from-right"), at=hz + 0.3)
s.add(label("deep-sea cable", 700, 680), at=hz + 0.2)
s.add(label("garden hose", 1240, 680), at=s.w("garden hose"))

s = S("p013")
s.add(cable_side(700, 330, 1500, 12), at=0.3)
s.add(label("deep sea", 440, 330), at=s.w("near the beach", -0.5))
s.add(cable_side(700, 570, 1500, 52), at=s.w("much thicker", -0.3))
for k in range(9):
    x = 740 + k * 85
    s.add(path([(x, 610), (x + 50, 530)], "ink", 4, dur=0.2), at=s.w("steel armour", 0.1 * k))
s.add(label("near the beach", 400, 570), at=s.w("much thicker"))
s.add(man(1730, 860, 380, "point_left"), at=s.w("few centimetres", -0.6))
s.add(text("?", 1100, 190, 140), at=s.w("so why"))

s = S("p014")
s.add(wavy_h(80, 1840, 110, 8, 12, 5), at=0)
s.add(arrow((150, 160), (150, 730), width=6, head=26), at=0.2, dur=1.2)
for y in (260, 400, 540):
    s.add(wavy_h(300, 1700, y, 5, 8, 3, GREY), at=0.4 + y / 1000)
s.add(path([(240, 780), (1840, 780)], "muted", 6), at=0.6)
s.add(cable_side(320, 764, 1620, 8), at=1.0, dur=0.8)
s.add(text("cold · dark · calm", 960, 220, 48, "muted"), at=s.w("it's cold"))
nn = s.w("no fishing nets")
s.add(net(1380, 330, 1540, 430, 3), xmark(1460, 380, 70, width=9), at=nn)
s.add(anchor(1700, 380, 0.9), xmark(1700, 380, 70, width=9), at=s.w("no anchors"))
fx = s.w("the cable just")
for k in range(5):
    s.add(fish(1300 - k * 130, 600 + (k % 2) * 8, 1.0, flip=True), at=s.w("almost no people") + k * 0.9,
          until=s.w("almost no people") + (k + 1) * 0.9 if k < 4 else None, dur=0.15)
s.add(label("4,000+ m down", 360, 650), at=fx)

s = S("p015")
SY, BY = 230, 740
s.add(wavy_h(80, 1840, SY, 8, 12, 5), path([(80, BY), (1840, BY)], "ink", 6), at=0)
s.add(ship(460, SY, 0.6), at=s.w("ships drop"), dur=0.4)
s.add(path([(1300, SY + 10), (1330, 500), (1380, BY - 70)], "ink", 4, dur=0.7), at=s.w("drop anchors"))
s.add(anchor(1390, BY - 60, 0.8)[0] | {"sfx": "thud"}, anchor(1390, BY - 60, 0.8)[1:], at=s.w("drop anchors", 0.5))
s.add(ship(1300, SY, 0.6), at=s.w("ships drop", -0.3))
s.add(path([(330, SY + 10), (560, BY - 30)], "ink", 4, dur=0.6), at=s.w("fishing boats"))
s.add(net(560, BY - 80, 820, BY - 4, 4), at=s.w("heavy nets"))
st = s.w("waves and storms")
s.add(wavy_h(80, 1840, SY - 10, 22, 8, 6), at=st, until=s.w("so the cable"))
for k, (x0, x1) in enumerate([(940, 1040), (1100, 1200)]):
    s.add(rock(x0, BY - 26, 1.0), at=st + 0.3, until=st + 1.3)
    s.add(rock(x1, BY - 26, 1.0), at=st + 1.3)
s.add(path([(80, BY - 40), (1840, BY - 40)], "ink", 18, dur=0.8), at=s.w("so the cable"))
for x in range(140, 1800, 70):
    s.add(path([(x, BY - 52), (x + 30, BY - 28)], "#FFFFFF", 3, dur=0.2), at=s.w("so the cable", 0.6))
s.add(shield(1650, 540, 1.0), at=s.w("strongest where"))

s = S("p016")
s.add(slice_els(), at=0, until=s.w("almost everything"))
s.add(circ(SL[0], SL[1], 60, width=7), at=s.w("tiny dot", -0.5), until=s.w("almost everything"))
s.add(slice_els(grey=True), at=s.w("almost everything"))
s.add(circ(SL[0], SL[1], 60, width=7), at=s.w("almost everything"))
s.add(label("the blink's fibres", 1350, 250, to=(SL[0] + 50, SL[1] - 40)), at=s.w("fibres carrying the blink"))
s.add(magnifier(SL[0] + 136, SL[1] - 136, 70), at=s.w("that's a clue", -0.4))
s.add(text("?", SL[0] + 360, SL[1] - 320, 120), at=s.w("that's a clue"))
