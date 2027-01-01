"""Data-driven shot templates for the history-battles channel.

render_battle.py turns scenes.json into shots and calls draw_shot(cv, shot, t).
Every shot is a plain dict whose times are already seconds from the shot's start
(a missing "at" means "already there"). The format is documented in
render_battle.py. Building blocks: battle_art.py (drawings), battle_motion.py
(timing, loops, crowds).

Shot types: map, stage (any place with people), wall (perspective assault),
closeup, split (two stages side by side).
"""
from __future__ import annotations

import math
import random
from functools import lru_cache

import cairo

import battle_art as A
import battle_motion as M
from battle_art import (ALL_GAULS, H, W, arrow, blend_expr, chair, clamp, cloud, column, curve, draw_flame, draw_horse, draw_weapon, ease, ell,
                        get_pose, glow, grain_pile, grass, hills, hut, ink, label, lamp, line, log_box, map_hill, mix, palisade, poly, rgba, ring_pt,
                        ring_wall, rrect, sack, sky, src, stamp, table, tent, text, tree, tube)
from battle_motion import (linear, CX, CY, IRX, IRY, ORX, ORY, TAU, CYCLES, _annulus, _north, back, blend, blink_at, draw_cycle, draw_live, idle, layer, out,
                           pop, pop_label, push, put, run_pose, seg, track, vignette)

NEVER = 1e9
KINDS = {"gauls": ALL_GAULS, "romans": ("legionary", "legionary2"), "workers": ("legionary2",), "villagers": ("villager_m", "villager_f", "villager_old", "villager_f2"),
         "families": ("villager_f", "child_b", "villager_m", "child_g", "villager_f2", "villager_old", "child_b")}
CHILD = {"child_b": .64, "child_g": .58}

# ------------------------------------------------------------------ light
# sky name, scenery tint, figure tint, vignette
LIGHTS = {
    "day": ("day", None, None, .2), "noon": ("day", None, None, .12),
    "overcast": ("overcast", ("#7F8A94", .34), ("#7F8A94", .16), .3),
    "morning": ("morning", ("#F0B880", .16), ("#F0B880", .07), .22),
    "golden": ("golden", ("#E8963A", .22), ("#E8963A", .12), .26),
    "dusk": ("dusk", ("#5B2E58", .44), ("#6A3550", .24), .36),
    "night": ("night", ("#0B2068", .62), ("#142A70", .42), .42),
}


def light_at(spec, t):
    """(light a, light b, mix 0..1) from "day" or [{"at":..,"v":"night"},...]."""
    if isinstance(spec, str):
        return spec, spec, 0
    a = spec[0]["v"]
    for k in spec[1:]:
        u = ease(seg(t, k["at"], k["at"] + k.get("dur", 1.4)))
        if u >= 1:
            a = k["v"]
        elif u > 0:
            return a, k["v"], u
        else:
            break
    return a, a, 0


def tint_mix(la, lb, u, i, scale=1.0):
    ta, tb = LIGHTS[la][i], LIGHTS[lb][i]
    if not ta and not tb:
        return None
    ta, tb = ta or (tb[0], 0), tb or (ta[0], 0)
    return mix(ta[0], tb[0], u), (ta[1] + (tb[1] - ta[1]) * u) * scale


def alpha(el, t, fade=.35):
    """Fade factor of an element with at/until."""
    return clamp((t - el.get("at", -99)) / fade) * (1 - clamp((t - el.get("until", NEVER)) / fade))


# ------------------------------------------------------------------ actors with keyframes
def _seed(a):
    return sum(ord(c) * (i + 3) for i, c in enumerate(a.get("id", a["kind"]))) % 97 / 9.7


def actor_state(a, t, slope=None):
    """Fold the keys of an actor up to time t into pose, expression, place and facing."""
    h = a.get("h", 400)
    pose, ex = get_pose(a.get("pose", "stand")), a.get("expr", "calm")
    x, y = a["x"], a.get("y", 840)
    face, look, dist, moving, gait = float(a.get("face", 1)), tuple(a.get("look", ())), 0.0, 0.0, "walk"
    ex = blend_expr(ex, ex, 0)
    for k in a.get("keys", ()):
        u = t - k["at"]
        if u <= 0:
            break
        if "pose" in k:
            d = k.get("d", .5)
            tgt = get_pose(k["pose"])
            if k.get("anticipate", True) and d >= .3:       # small counter-move, then overshoot
                v = -.12 * math.sin(math.pi * clamp(u / (d * .35))) if u < d * .35 else back(seg(u, d * .35, d), 1.1)
            else:
                v = ease(u / d)
            ov = tgt["over"] if u < 99 else 0
            pose = {**blend(pose, tgt, v), "over": max(ov, pose["over"] * (1 if v < .97 else 0)) if v < .97 else ov}
        if "expr" in k:
            ex = blend_expr(ex, k["expr"], ease(u / k.get("de", .35)))
        if "look" in k:
            v = ease(u / .16)
            lo = look or (.35, 0)
            look = tuple(lo[i] + (k["look"][i] - lo[i]) * v for i in (0, 1))
        if "x" in k or "y" in k:
            x1 = k.get("x", x); y1 = slope(x1) if slope and a.get("slope") else k.get("y", y)
            L = math.hypot(x1 - x, y1 - y)
            g = k.get("gait", "walk")
            d = k.get("dur") or L / (h * (1.15 if g == "run" else .55))
            v = clamp(u / d)
            e = v if v < 0 else (v * v * (3 - 2 * v) * .35 + v * .65)
            if "face" not in k and abs(x1 - x) > 8:
                tf = 1 if x1 > x else -1
                face = face + (tf - face) * clamp(u / .22)
            dist += L * e * (-1 if k.get("backward") else 1)
            x0 = x
            x = x + (x1 - x) * e
            y = slope(x) if slope and a.get("slope") else y + (y1 - y) * e
            if 0 < v < 1:
                moving, gait = clamp(min(u, d - u) / .18), g
            del x0
        if "face" in k:
            face = face + (k["face"] - face) * clamp(u / .22)
    if slope and a.get("slope"):
        y = slope(x)
    if moving:
        ph = dist / h * 400
        if gait == "run":
            r = run_pose(ph / (4 * 46), pose if a.get("keep_arms") else "charge")
            r["over"] = 0
        else:
            r = A.walk_pose(ph / (4 * 34), pose, 34)
            s = math.sin(TAU * ph / (4 * 34))
            if not a.get("shield") and not a.get("item"):
                r["hand_f"] = (pose["hand_f"][0] - 10 * s, pose["hand_f"][1]); r["hand_b"] = (pose["hand_b"][0] + 10 * s, pose["hand_b"][1])
            r["lean"] += 3
        pose = {**blend(pose, r, moving), "over": pose["over"]}
    if look:
        pose["look"] = look
    return dict(x=x, y=y, h=h, pose=pose, expr=ex, face=face, moving=moving)


def draw_actor(c_cv, a, t, tint=None, slope=None, t_abs=None):
    """Draw one keyed actor (walker, sitter or rider)."""
    if t < a.get("at", -99) or t > a.get("until", NEVER) + .3:
        return None
    s = actor_state(a, t, slope)
    kind, sd = a["kind"], _seed(a)
    hero = kind == "caesar"
    sx, sy = pop(seg(t, a["at"], a["at"] + .4)) if a.get("at", -99) >= 0 and a.get("enter", "pop") == "pop" else (1, 1)
    if t > a.get("until", NEVER):
        q = 1 - (t - a["until"]) / .3
        sx, sy = sx * q, sy * q
    if sy < .02:
        return s
    f = s["face"]
    sx *= max(abs(f), .14)
    fc = 1 if f >= 0 else -1
    tt = (t_abs if t_abs is not None else t) + sd
    still = a.get("still")
    p = idle(s["pose"], tt, sd, .35 if still else a.get("idle", 1.0))
    p["over"] = s["pose"]["over"]
    per = 3.1 + sd * .17
    p["blink"] = max(blink_at(tt % per, per - .5), a.get("blink", 0))
    if "flutter" in a or hero or a.get("wind"):
        w = a.get("wind", 10 if hero else 0)
        p["wind"] += -w + w * .5 * math.sin(tt * 2.1); p["flutter"] = a.get("flutter", 7 if hero else w * .35) * (.3 if still else 1)
    over = {k: a[k] for k in ("weapon", "shield", "item", "back", "sweat", "firelight", "cloak", "crest") if k in a}
    for k in a.get("keys", ()):          # props can change hands at a key
        if t >= k["at"]:
            over.update({q: k[q] for q in ("weapon", "item", "shield") if q in k})
    over["name"] = a.get("name", kind)
    if tint and tint[1]:
        tint = (tint[0], tint[1] * (.22 if hero else .8))
    rim = a.get("rim", ("#FFF3D6", max(2.5, s["h"] * .012)) if hero else None)
    if a.get("horse"):
        hs = a["horse"] if isinstance(a["horse"], dict) else {}
        ph = None
        if s["moving"]:
            ph = s_dist(a, t, slope) / s["h"] * 400 / 420
        c = c_cv.ctx
        c.save(); c.translate(s["x"], s["y"]); c.scale(sx, sy)
        rk = dict(pose=p, expr=s["expr"], **{k: v for k, v in over.items() if k not in ("item",)})
        c.push_group(); draw_horse(c, 0, 0, s["h"], fc, ph, hs.get("col", "#8A5A3A"), hs.get("deco", False), None if hs.get("empty_at", NEVER) <= t else kind, rk, 7, tt)
        if tint and tint[1]:
            c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(*rgba(*tint)); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
        c.pop_group_to_source(); c.paint(); c.restore()
    else:
        draw_live(c_cv, kind, s["x"], s["y"], s["h"], fc, p, s["expr"], sx, sy, tint=tint, rim=rim, lw=a.get("lw", 7 if s["h"] > 180 else 9), t=tt, **over)
    return s


def s_dist(a, t, slope):
    """Distance travelled, by sampling (horses only)."""
    d, n = 0, 24
    p = actor_state(a, 0, slope)
    for i in range(1, n + 1):
        q = actor_state(a, t * i / n, slope)
        d += math.hypot(q["x"] - p["x"], q["y"] - p["y"]); p = q
    return d


# ------------------------------------------------------------------ crowds
def _walk_cycle(u):
    return A.walk_pose(u, "guard", 34)


def _cheer(u):
    k = abs(math.sin(TAU * u))
    return {**get_pose("raise"), "hand_b": (-100, -282 - 24 * k), "hand_f": (70, -176 - 40 * k), "bob": -16 * k, "foot_f": (34, -13 * k), "foot_b": (-28, -13 * k), "tilt": 5 * math.sin(TAU * u), "weapon": 8 * k}


def _still(u):
    p = get_pose("down")
    p.update(look=(.2, .8), bob=1.2 * math.sin(TAU * u), blink=blink_at(u, .4, d=.05))
    return p


def _dig(u):
    return track(u, (0, get_pose("dig")), (.18, {**get_pose("dig"), "lean": 21, "bob": 6}), (.5, get_pose("dig_lift")), (.66, {**get_pose("dig_lift"), "hand_f": (96, -214), "weapon": 100}), (1, get_pose("dig")))


def _hammer(u):
    return track(u, (0, get_pose("hammer_up")), (.3, {**get_pose("hammer_up"), "lean": -12}), (.44, get_pose("hammer_down"), out), (.55, get_pose("hammer_down")), (1, get_pose("hammer_up")))


def _alert(u):
    p = get_pose("guard")
    s = track(u, (0, 1), (.35, 1), (.45, -1), (.85, -1), (1, 1))
    p.update(look=(.9 * s, 0), turn=.55 + .45 * s, lean=2 * s, hand_b=(-106, -172 - 4 * s), bob=2 * abs(math.sin(TAU * u)))
    return p


CYCLES.update({"walk": (24, 1.0, _walk_cycle, lambda u: 1), "cheer": (30, .95, _cheer, lambda u: .5 + .6 * abs(math.sin(TAU * u))), "still": (36, 4.2, _still, lambda u: 1),
               "dig": (40, 1.7, _dig, lambda u: 1), "hammer": (30, 1.15, _hammer, lambda u: 1), "alert": (60, 2.6, _alert, lambda u: 1)})
CYC_EXPR = {"idle": "stern", "still": "blank", "walk": "calm", "cheer": "cheer", "dig": "calm", "hammer": "calm", "alert": "worried", "run": "shout"}


@lru_cache(maxsize=256)
def _members(key):
    d = dict(key)
    rnd = random.Random(d.get("seed", 1))
    kinds = KINDS.get(d["kinds"], d["kinds"]) if isinstance(d["kinds"], str) else d["kinds"]
    if isinstance(kinds, str):
        kinds = (kinds,)
    x0, x1 = d["x"]; y0, y1 = d["y"]; h0, h1 = d["h"] if isinstance(d["h"], tuple) else (d["h"], d["h"])
    R, C_ = d.get("rows", 1), d.get("cols", 6)
    jit = d.get("jit", .18)
    res, n = [], rnd.randrange(9)
    for r in range(R):
        v = r / max(1, R - 1) if R > 1 else 1
        cols = C_ if h0 == h1 else round(C_ * (h1 / (h0 + (h1 - h0) * v)) ** .75)
        st = (x1 - x0) / max(1, cols)
        for q in range(cols):
            k = kinds[(n * 4 + r) % len(kinds)] if len(kinds) == 9 else kinds[n % len(kinds)]
            n += 1
            res.append(dict(kind=k, x=x0 + st * (q + .5 + (.25 if r % 2 else -.25) * (R > 1)) + rnd.uniform(-1, 1) * jit * st, y=y0 + (y1 - y0) * v + rnd.uniform(-1, 1) * jit * 14,
                            h=(h0 + (h1 - h0) * v) * CHILD.get(k, 1), row=R - 1 - r, seed=rnd.uniform(0, 30), sp=rnd.uniform(.88, 1.14), lag=rnd.uniform(0, 1)))
    return res


def crowd_members(cr):
    keep = {k: (tuple(v) if isinstance(v, list) else v) for k, v in cr.items() if k in ("kinds", "x", "y", "h", "rows", "cols", "jit", "seed")}
    return _members(tuple(sorted(keep.items())))


def crowd_items(cr, slope=None):
    """Yield (y, draw(cv, t, tint)) for every member, for depth sorting."""
    R = cr.get("rows", 1)
    for m in crowd_members(cr):
        yield (slope(m["x"]) if slope and cr.get("slope") else m["y"]), lambda cv, t, tint, m=m: _draw_member(cv, cr, m, t, tint, slope, R)


def _cyc(c, m):
    return c[int(m["seed"] * 7) % len(c)] if isinstance(c, (list, tuple)) else c


def _draw_member(cv, cr, m, t, tint, slope, R):
    at = cr.get("at", -99)
    sx = sy = 1
    if "grow" in cr:             # rows fill up from the front to the back
        g0, g1 = cr["grow"]["at"], cr["grow"]["until"]
        at = g0 + (g1 - g0) * (m["row"] + m["lag"] * .8) / R
    if "vanish" in cr and m["row"] >= cr["vanish"].get("keep", 1):       # back rows leave first
        v0, v1 = cr["vanish"]["at"], cr["vanish"]["until"]
        k = cr["vanish"].get("keep", 1)
        tv = v0 + (v1 - v0) * (R - 1 - m["row"] + m["lag"] * .7) / max(1, R - k)
        q = 1 - seg(t, tv, tv + .28)
        if q <= 0:
            return
        sx, sy = q ** .5, q
    if t < at:
        return
    if at > -50:
        px, py = pop(seg(t, at, at + .34))
        sx, sy = sx * px, sy * py
    if t > cr.get("until", NEVER) + .3:
        return
    if t > cr.get("until", NEVER):        # leave by shrinking, never by a hard cut
        q = 1 - (t - cr["until"]) / .3
        sx, sy = sx * max(q, .02), sy * max(q, .02)
    x, y, face, cyc, t0, mv = m["x"], m["y"], cr.get("face", 1), _cyc(cr.get("cycle", "idle"), m), None, None
    ex = cr.get("expr")
    fcf = float(face)
    dist, prev = 0.0, None
    for k in cr.get("keys", ()):
        lag = m["lag"] * k.get("spread", .5)
        u = t - k["at"] - lag
        if u <= 0:
            break
        if "face" in k:
            fcf += (k["face"] - fcf) * clamp(u / .22)
        if "expr" in k:
            ex = k["expr"]
        if "dx" in k or "dy" in k:
            dx, dy = k.get("dx", 0), k.get("dy", 0)
            L = math.hypot(dx, dy)
            g = k.get("gait", "walk")
            d = k.get("dur") or L / (m["h"] * (1.2 if g == "run" else .6))
            v = clamp(u / d)
            x, y = x + dx * v, y + dy * v
            dist += L * v
            if "face" not in k and not k.get("backward") and abs(dx) > 5:
                fcf += ((1 if dx > 0 else -1) - fcf) * clamp(u / .22)
            if v < 1:
                mv = (g, -1 if k.get("backward") else 1)
            else:
                prev, t0 = (cyc, u - d) if "cycle" not in k else (cyc, u - d), k["at"] + lag + d
                mv = None
                prev = (g, dist)
            if "cycle" in k:
                cyc = _cyc(k["cycle"], m)
        elif "cycle" in k:
            prev, cyc, t0 = (cyc, None), _cyc(k["cycle"], m), k["at"] + lag
    if slope and cr.get("slope"):
        y = slope(x)
    h = m["h"]
    over = {}
    for k in ("weapon", "shield", "item"):
        if k in cr:
            v = cr[k]
            over[k] = v[int(m["seed"] * 11) % len(v)] if isinstance(v, (list, tuple)) else v
    if cr.get("back"):
        over["back"] = True
    fc = 1 if fcf >= 0 else -1
    sx *= max(abs(fcf), .14)
    if not -h < x < W + h:
        return
    if cr.get("shadow", True) and h > 90:
        c = cv.ctx
        c.new_path(); ell(c, x, y, h * .3 * sx, h * .045); src(c, "#2A1030", .22); c.fill()
    if mv:
        u = dist / h * 400 / (4 * (46 if mv[0] == "run" else 34)) * mv[1] + m["seed"]
        name = mv[0]
    elif t0 is not None and t - t0 < .36 and prev:          # blend into the new loop
        pc, pd = prev
        a = CYCLES[pc][2](((pd / h * 400 / (4 * (46 if pc == "run" else 34)) if pd is not None else (t0 * m["sp"] / CYCLES[pc][1] + m["seed"])) + (m["seed"] if pd is not None else 0)) % 1)
        p = blend(get_pose(a), get_pose(CYCLES[cyc][2](0)), ease((t - t0) / .36))
        return draw_live(cv, m["kind"], x, y, h, fc, p, M.expr(ex or CYC_EXPR.get(cyc, "fierce")), sx, sy, tint=tint, lw=7 if h > 180 else 9, **over)
    else:
        name = cyc
        u = (t - t0 - .36) * m["sp"] / CYCLES[cyc][1] if t0 is not None else t * m["sp"] / CYCLES[cyc][1] + m["seed"]
    e = ex or CYC_EXPR.get(name, "fierce" if int(m["seed"]) % 2 else "shout")
    if h > 330:
        draw_live(cv, m["kind"], x, y, h, fc, M.cycle_pose(name, u), {**M.expr(e), "open_mouth": CYCLES[name][3](u % 1)}, sx, sy, tint=tint, t=t + m["seed"], **over)
    else:
        draw_cycle(cv, m["kind"], x, y, h, name, u, fc, e, 7 if h > 180 else 9, sx, sy, tint=tint, **over)
        if A.LOG is not None and h > 240 and not cr.get("back"):
            log_box(cv.ctx, "crowdface", m["kind"], x - h * .13, y - h * .88, x + h * .13, y - h * .66)


# ------------------------------------------------------------------ overlays (screen space)
def overlays(cv, shot, t):
    """Labels, stamps, counters. Always drawn last and never moved by the camera."""
    c = cv.ctx
    for el in shot.get("labels", ()):
        at, un = el.get("at", -99), el.get("until", NEVER)
        if t < at or t > un + .2:
            continue
        k = el.get("kind", "label")
        q = 1 - clamp((t - un) / .2)
        if k == "stamp":
            c.save(); c.translate(el["x"], el["y"]); c.scale(max(q, .01), max(q, .01)); stamp(c, 0, 0, t - at + (.001 if at > -50 else 9), el.get("second"), el.get("size", 62), el.get("rot", -8)); c.restore()
        elif k == "count":                 # big number counting up
            u = out(seg(t, at, at + el.get("dur", 1.6)))
            n = int(round(el["to"] * u, -3 if el["to"] > 20000 else 0))
            s = f"{n:,}" if "text" not in el else el["text"]
            size = el.get("size", 150)
            bump = 1 + .06 * math.exp(-max(0, t - at - el.get("dur", 1.6)) * 9) * (u >= 1)
            c.save(); c.translate(el["x"], el["y"]); c.scale(q * bump or .01, q * bump or .01); text(c, s, 0, size * .36, size, "white", shadow=6, track=3)
            w = A.text_width(s, size, 3) / 2 + size * .1
            log_box(c, "label", s, -w, -size * .5, w, size * .5); c.restore()
        else:
            c.save()
            if q < 1:
                c.translate(el["x"] * (1 - q), el["y"] * (1 - q)); c.scale(max(q, .01), max(q, .01))
            hot = el.get("bar") == "accent"
            pop_label(cv, el["text"], el["x"], el["y"], el.get("size", 46), 1 if at < -50 else seg(t, at, at + .35), **(dict(c="ink", bg="accent") if hot else dict(bar=el.get("bar"))))
            c.restore()


def camera(cv, shot, t, dur):
    """{"cam": [[x, y, zoom], [x, y, zoom]]} drifts over the shot; default is a slow push."""
    cam = shot.get("cam", [[960, 500, 1.0], [960, 500, 1.035]])
    if isinstance(cam, dict):
        keys = [(k["at"] if k.get("at", -99) > -50 else 0, tuple(k["v"])) for k in cam["keys"]]
        x, y, z = track(t, *[(a - .0, v) for a, v in keys]) if len(keys) > 1 else keys[0][1]
    else:
        u = clamp(t / max(dur, .1))
        u = .3 * ease(u) + .7 * u
        x, y, z = (cam[0][i] + (cam[1][i] - cam[0][i]) * u for i in range(3))
    x, y = min(max(x, 960 / z), W - 960 / z), min(max(y, 540 / z), H - 540 / z)
    cv.ctx.translate(960, 540); cv.ctx.scale(z, z); cv.ctx.translate(-x, -y)


# ------------------------------------------------------------------ stage sets (static scenery, drawn once per light)
def _hill_poly(c, pts, col, lw=0, line_c=None):
    c.new_path(); curve(c, pts); c.line_to(pts[-1][0], H + 60); c.line_to(pts[0][0], H + 60); c.close_path(); ink(c, col, lw, line_c or mix(col, "ink", .4))


def lerp_path(pts):
    """Smooth-ish height function through (x, y) points, for standing on slopes."""
    def f(x):
        if x <= pts[0][0]:
            return pts[0][1]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x <= x1:
                return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
        return pts[-1][1]
    return f


def _terrain(pts, n=16):
    """Dense polyline of a smooth curve: drawn and walked on with the same points."""
    res = []
    m = len(pts) - 1
    for i in range(m):
        g = lambda q: pts[max(0, min(m, q))]
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        for j in range(n):
            v = j / n
            res.append(tuple(.5 * (2 * p1[k] + (p2[k] - p0[k]) * v + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * v * v + (3 * p1[k] - p0[k] - 3 * p2[k] + p3[k]) * v ** 3) for k in (0, 1)))
    return res + [pts[-1]]


GERG = _terrain([(-40, 872), (260, 850), (520, 760), (760, 560), (930, 400), (1080, 346), (1500, 336), (1980, 350)])
CREST = _terrain([(-40, 372), (240, 352), (520, 360), (740, 430), (980, 590), (1220, 730), (1480, 806), (1980, 830)])
SIDEHILL = _terrain([(-40, 330), (200, 318), (420, 352), (640, 470), (860, 630), (1060, 752), (1300, 820), (1980, 842)])
NORTH = _terrain([(-40, 470), (200, 560), (480, 690), (760, 786), (1000, 822), (1400, 842), (1980, 846)])
SLOPES = {"gergovia": lerp_path(GERG), "crest": lerp_path(CREST), "hillside": lerp_path(SIDEHILL), "northcamp": lerp_path(NORTH)}


def _ground(c, pts, col, edge=None):
    c.new_path(); poly(c, pts + [(pts[-1][0], H + 60), (pts[0][0], H + 60)]); ink(c, col, 0)
    line(c, pts, edge or mix(col, "ink", .35), 6)


def _town_on(c, x0, x1, y, s, glow_w=False, pal=True, seed=3):
    """Huts in a row with a palisade in front (a hill town seen from outside)."""
    rnd = random.Random(seed)
    n = max(3, int((x1 - x0) / (78 * s)))
    for i in range(n):
        xx = x0 + (x1 - x0) * (i + .5) / n + rnd.uniform(-10, 10) * s
        hut(c, xx, y - rnd.uniform(4, 22) * s, s * rnd.uniform(.85, 1.2), 4 * s ** .5)
        if glow_w and i % 2:
            rrect(c, xx - 8 * s, y - 34 * s, 16 * s, 15 * s, 2); ink(c, "#FFC65A", 0)
    if pal:
        palisade(c, x0 - 40 * s, x1 + 40 * s, y + 12 * s, 46 * s, 3 * s ** .5, 15 * s, seed=seed)


def _scenery(name, cv):
    """Draw the scenery of a set in plain daylight colours (no sky)."""
    c = cv.ctx
    far = lambda y=560: (hills(cv, y - 60, 34, "#B5C3A2", 4, 330), hills(cv, y, 22, "#9FAE82", 9, 300))
    if name == "camp":
        far(540)
        palisade(c, -20, W + 20, 640, 74, 4, 20, seed=8)
        hills(cv, 640, 8, "#C4B47E", 12, 380)
        for x, y, w in ((250, 742, 330), (1660, 752, 350), (1040, 690, 200), (760, 676, 170)):
            tent(c, x, y, w, 6)
        hills(cv, 770, 8, "#B59F68", 2, 500); grass(cv, 800, 1040, 34, "#8E7C4A")
    elif name == "gaul_hills":
        hills(cv, 470, 50, "#AFC29B", 4, 330); hills(cv, 560, 40, "#93AB74", 14, 420)
        for x, y, s in ((210, 590, 1.3), (330, 604, 1.0), (1560, 590, 1.1), (1690, 604, 1.4), (940, 576, .9), (1030, 582, 1.0)):
            hut(c, x, y, s)
        for x, y, h_ in ((520, 610, 150), (1330, 600, 140), (1850, 620, 170), (60, 620, 150)):
            tree(c, x, y, h_, leaf="#6F8F4E")
        hills(cv, 640, 12, "#A9AE6C", 12, 380); hills(cv, 800, 8, "#9AA05E", 2, 500); grass(cv, 690, 1050, 50, "#717B3E")
    elif name in ("gergovia", "crest", "hillside"):
        far(700)
        pts = dict(gergovia=GERG, crest=CREST, hillside=SIDEHILL)[name]
        if name == "gergovia":
            _town_on(c, 1260, 1900, 340, 1.5, pal=False)
            palisade(c, 1230, 1960, 352, 66, 4, 22)
        if name == "hillside":
            _town_on(c, 0, 330, 326, 1.1); palisade(c, -20, 380, 342, 52, 3.5, 17)
        _ground(c, pts, "#9DA365", "#5F6338")
        dy = [(x, y + 46) for x, y in pts]
        c.new_path(); poly(c, dy + [(pts[-1][0], H + 60), (pts[0][0], H + 60)]); ink(c, "#8C9257", 0)
        f = lerp_path(pts); rnd = random.Random(5)
        for _ in range(26):
            x = rnd.uniform(0, W); y = f(x) + rnd.uniform(60, 420)
            for d in (-6, 0, 6):
                line(c, [(x + d * .5, y), (x + d * 1.3, y - 16)], "#6C7240", 3.4)
        for _ in range(7):
            x = rnd.uniform(420, 1000); y = f(x) + rnd.uniform(50, 230)
            c.new_path(); curve(c, [(x - 34, y), (x - 22, y - 24), (x + 8, y - 30), (x + 34, y - 8), (x + 36, y)], True); ink(c, "#B8AE93", 4)
        if name == "crest":
            for x in (1320, 1660):
                tent(c, x + 130, f(x) + 8, 190, 5)
    elif name == "hillfoot":
        hills(cv, 690, 20, "#A7B58A", 4, 330)
        pts = [(210, 1100), (380, 760), (560, 420), (700, 236), (960, 196), (1240, 200), (1430, 250), (1560, 440), (1740, 760), (1900, 1100)]
        _town_on(c, 760, 1380, 222, .85)
        c.new_path(); curve(c, pts); c.close_path(); ink(c, "#8FA062", 6, "#55602F")
        for i, (k, col) in enumerate(((.86, "#98A96B"), (.70, "#A1B174"))):
            c.new_path(); curve(c, [(1070 + (x - 1070) * k, 1100 - (1100 - y) * (k + .11)) for x, y in pts]); c.close_path(); ink(c, col, 0)
        rnd = random.Random(7)
        for _ in range(17):
            y = rnd.uniform(330, 700); w = 250 + (y - 236) * .75; x = 1060 + rnd.uniform(-w, w); s = .5 + (y - 200) / 600
            c.new_path(); curve(c, [(x - 34 * s, y), (x - 24 * s, y - 26 * s), (x + 8 * s, y - 32 * s), (x + 36 * s, y - 8 * s), (x + 36 * s, y)], True); ink(c, "#B8AE93", 4)
        hills(cv, 800, 10, "#B3A467", 12, 420); grass(cv, 830, 1060, 40, "#82743C", s=1.3)
    elif name == "town":
        far(470)
        palisade(c, -20, W + 20, 560, 90, 4, 24, seed=4)
        for x, y, s in ((170, 660, 2.7), (560, 620, 2.1), (1290, 616, 2.1), (1700, 664, 2.9), (930, 596, 1.7)):
            hut(c, x, y, s, 6)
        hills(cv, 640, 8, "#C9B585", 12, 380); hills(cv, 780, 6, "#BBA472", 2, 500); grass(cv, 690, 1050, 24, "#94824C")
    elif name == "dig":
        hills(cv, 560, 20, "#A7B58A", 4, 330)
        _town_on(c, 560, 1360, 318, 1.15, pal=False); palisade(c, 500, 1420, 334, 60, 4, 20)
        c.new_path(); curve(c, [(120, 720), (330, 560), (480, 380), (620, 322), (1300, 322), (1440, 380), (1600, 560), (1820, 720)]); c.close_path(); ink(c, "#8FA062", 5, "#55602F")
        hills(cv, 660, 8, "#B3A467", 12, 420)
        c.new_path(); curve(c, [(-40, 800), (200, 742), (700, 728), (1300, 728), (1960, 740), (1980, 850), (960, 850), (-40, 850)], True); ink(c, "#8C6844", 6, "#4B3526")        # bank
        c.rectangle(-20, 806, W + 40, 400); ink(c, "#B09A60", 0); line(c, [(-20, 806), (W + 20, 806)], "#4B3526", 6)
        c.new_path(); poly(c, [(-20, 872), (W + 20, 872), (W + 20, 1010), (-20, 1010)]); ink(c, "#5A4130", 0); c.new_path(); poly(c, [(-20, 872), (W + 20, 872), (W + 20, 900), (-20, 900)]); ink(c, "#3D2A22", 0)
        c.rectangle(-20, 1000, W + 40, 200); ink(c, "#A58F58", 0)
    elif name == "hilltop":
        hills(cv, 560, 30, "#A9B7A0", 4, 360); hills(cv, 630, 26, "#97A888", 9, 300); hills(cv, 700, 20, "#869A70", 15, 420)
        palisade(c, -20, W + 20, 862, 150, 6, 42, seed=6)
        hills(cv, 850, 6, "#A99A64", 2, 500); grass(cv, 880, 1060, 30, "#7C7040", s=1.2)
    elif name in ("rampart", "rampart_town"):
        if name == "rampart":
            hills(cv, 520, 26, "#A9B98F", 4, 330); hills(cv, 590, 16, "#9CAE76", 9, 300); hills(cv, 660, 8, "#AFB575", 3, 500)
            for x, y, h_ in ((340, 640, 110), (700, 620, 80), (1220, 630, 90), (1600, 650, 130), (1740, 640, 100)):
                tree(c, x, y, h_, leaf="#6F8F4E")
        else:
            hills(cv, 620, 16, "#9CAE86", 4, 330)
            _town_on(c, 640, 1290, 268, 1.1, pal=False); palisade(c, 590, 1340, 284, 54, 4, 18)
            c.new_path(); curve(c, [(120, 860), (360, 640), (520, 400), (660, 290), (960, 268), (1270, 288), (1410, 400), (1570, 640), (1800, 860)]); c.close_path(); ink(c, "#8FA062", 6, "#55602F")
            c.new_path(); curve(c, [(330, 860), (560, 600), (760, 440), (960, 410), (1160, 440), (1360, 600), (1590, 860)]); c.close_path(); ink(c, "#9BAB6D", 0)
            hills(cv, 720, 8, "#AFA96C", 3, 500)
        palisade(c, -20, W + 20, 800, 130, 5, 40, seed=2, c="#A8703E")
        c.rectangle(-20, 796, W + 40, 400); ink(c, "#9A7048", 0); line(c, [(-20, 798), (W + 20, 798)], "#4B3526", 7)
        for i in range(5):
            line(c, [(-20, 850 + i * 58), (W + 20, 850 + i * 58)], "#74512F", 4)
    elif name == "field":
        hills(cv, 372, 16, "#A9B98F", 4, 330); hills(cv, 410, 7, "#B3B67A", 3, 500); hills(cv, 620, 6, "#A9A866", 13, 500); hills(cv, 850, 6, "#9D9A58", 2, 500)
        grass(cv, 640, 1050, 36, "#747238")
    elif name == "plain":
        hills(cv, 430, 34, "#A9B98F", 4, 330); hills(cv, 500, 10, "#9CAE76", 9, 300); hills(cv, 560, 6, "#BDB878", 3, 500); hills(cv, 800, 6, "#AFA565", 2, 500)
        grass(cv, 600, 1050, 50, "#817A40")
    elif name == "lookout":
        hills(cv, 500, 26, "#A9B98F", 4, 330); hills(cv, 560, 14, "#9CAE76", 9, 300)
        palisade(c, -20, W + 20, 640, 78, 4, 20, seed=8)
        c.rectangle(-20, 636, W + 40, 500); ink(c, "#C9AE6C", 0)
        for x in (420, 1120, 1760):
            tent(c, x, 712, 170, 4)
        hills(cv, 800, 5, "#B99C5C", 2, 500)
        c.new_path(); curve(c, [(-160, 1140), (40, 760), (150, 566), (300, 520), (560, 524), (660, 590), (760, 790), (930, 1140)]); c.close_path(); ink(c, "#8FA062", 7, "#55602F")
        c.new_path(); curve(c, [(-60, 1140), (120, 800), (300, 650), (540, 660), (780, 1140)]); c.close_path(); ink(c, "#9BAB6D", 0)
    elif name == "northcamp":
        far(520)
        _ground(c, NORTH, "#9DA365", "#5F6338")
        c.new_path(); poly(c, [(x, y + 60) for x, y in NORTH] + [(W + 20, H + 60), (-40, H + 60)]); ink(c, "#8C9257", 0)
        f = SLOPES["northcamp"]
        c.new_path(); poly(c, [(690, f(690) + 3), (880, f(880) + 3), (852, 900), (724, 888)]); ink(c, "#5A4130", 5, "#3D2A22")       # ditch ...
        rnd = random.Random(4)                                                                                                     # ... filled with branches and earth
        for i in range(24):
            x = 704 + rnd.uniform(0, 150); y = f(x) + rnd.uniform(4, 52)
            line(c, [(x - 24, y + 5), (x + 24, y - 7)], "ink", 12); line(c, [(x - 24, y + 5), (x + 24, y - 7)], ("#8A6A3C", "#A6894F")[i % 2], 6)
        tent(c, 1500, 800, 230, 5); tent(c, 1770, 806, 230, 5)
    elif name == "mid":              # gentle rise with the crest of the hill close behind
        hills(cv, 470, 12, "#A9B98F", 4, 330)
        c.new_path(); curve(c, [(-60, 560), (300, 500), (900, 470), (1500, 490), (1980, 560)]); c.line_to(1980, 1140); c.line_to(-60, 1140); c.close_path(); ink(c, "#9DA365", 6, "#5F6338")
        hills(cv, 720, 10, "#929A5A", 2, 500); grass(cv, 560, 1050, 50, "#6C7240")
    elif name == "overshoulder":     # from the attackers' side, looking at the Roman line
        far(480)
        for x in (330, 1000, 1620):
            tent(c, x, 560, 210, 4)
        c.rectangle(-20, 556, W + 40, 600); ink(c, "#B7A868", 0); hills(cv, 800, 8, "#A39A58", 2, 500); grass(cv, 600, 1050, 40, "#7A7440")
    elif name == "stakes":           # Caesar between two walls
        hills(cv, 540, 26, "#A9B98F", 4, 330)
        palisade(c, -20, W + 20, 700, 190, 6, 46, seed=9, c="#8F6038")
        c.rectangle(-20, 696, W + 40, 500); ink(c, "#C9AE6C", 0); hills(cv, 830, 5, "#B99C5C", 2, 500); grass(cv, 740, 1050, 24, "#94824C")
    elif name == "rome":
        c.rectangle(-20, 300, W + 40, 460); ink(c, "#CFC6B2", 0)
        c.new_path(); poly(c, [(520, 300), (960, 150), (1400, 300)]); ink(c, "#E2DBCA", 6)
        c.new_path(); poly(c, [(640, 286), (960, 178), (1280, 286)]); ink(c, "#CFC6B2", 4)
        c.rectangle(500, 296, 920, 40); ink(c, "#E8E2D3", 6)
        c.rectangle(540, 336, 840, 360); ink(c, "#8E8676", 0)
        for i in range(6):
            column(c, 570 + i * 156, 700, 366, 54)
        for x0 in (-30, 1470):
            c.rectangle(x0, 380, 480, 330); ink(c, "#D9B58C", 6)
            c.new_path(); poly(c, [(x0 - 24, 380), (x0 + 60, 318), (x0 + 420, 318), (x0 + 504, 380)]); ink(c, "#B5613F", 6)
            for i in range(4):
                c.new_path(); rrect(c, x0 + 46 + i * 108, 440, 52, 80, 8); ink(c, "#6B5646", 5)
        c.rectangle(-20, 696, W + 40, 500); ink(c, "#BDB4A0", 0)
        for i in range(7):
            line(c, [(-20, 740 + i * i * 9 + i * 20), (W + 20, 740 + i * i * 9 + i * 20)], "#A39A86", 3)
    elif name == "tent":
        src(c, "#7A5640"); c.paint()
        c.new_path(); poly(c, [(-20, -20), (960, -260), (W + 20, -20), (W + 20, 760), (-20, 760)]); ink(c, "#8C6448", 0)
        for x in (-200, 300, 960, 1620, 2120):
            line(c, [(960 + (x - 960) * .25, -60), (x, 770)], "#6B4833", 9)
        c.new_path(); poly(c, [(1420, 770), (1560, 300), (1700, 770)]); ink(c, "#2B2748", 7)
        ell(c, 1560, 560, 5); ink(c, "#FFF0BE", 0); ell(c, 1590, 640, 4); ink(c, "#FFF0BE", 0)
        c.rectangle(-20, 766, W + 40, 400); ink(c, "#6B4A38", 0); line(c, [(-20, 766), (W + 20, 766)], "#3D2A22", 7)
        c.new_path(); ell(c, 930, 900, 720, 90); ink(c, "#8E3B36", 6); ell(c, 930, 900, 650, 72); ink(c, None, 4, "gold")
        tube(c, [(300, 770), (300, 90)], "wood_d", 20, 6, False)
        A.draw_shield(c, "scutum", 300, 470, 6, 6, 1.25)
    elif name == "cutaway":
        hills(cv, 470, 20, "#A9B98F", 4, 330); hills(cv, 520, 8, "#9CAE76", 9, 300)
        _cutaway(c)


CUT_Y = 610          # ground line of the trap cross-section
PITS = (640, 760, 880)


def _cutaway(c):
    c.rectangle(-20, CUT_Y, W + 40, 600); ink(c, "#8A6244", 0)
    c.rectangle(-20, CUT_Y + 190, W + 40, 600); ink(c, "#74503A", 0)
    c.rectangle(-20, CUT_Y - 3, W + 40, 20); ink(c, "#8FA062", 0); line(c, [(-20, CUT_Y - 3), (W + 20, CUT_Y - 3)], "#55602F", 6)
    rnd = random.Random(3)
    for _ in range(40):
        ell(c, rnd.uniform(0, W), rnd.uniform(CUT_Y + 60, H), rnd.uniform(6, 15), rnd.uniform(4, 9)); ink(c, "#A07A58", 0)
    for x in (330, 420, 510):                    # barbed iron hooks set in buried logs
        c.new_path(); rrect(c, x - 20, CUT_Y + 22, 40, 62, 8); ink(c, "wood", 5)
        for col, w in (("ink", 14), ("iron", 6)):
            line(c, [(x, CUT_Y + 24), (x, CUT_Y - 20), (x + 18, CUT_Y - 30), (x + 24, CUT_Y - 12)], col, w, True)
    for x in PITS:                               # conical pits with a sharpened stake
        c.new_path(); poly(c, [(x - 52, CUT_Y + 12), (x + 52, CUT_Y + 12), (x + 17, CUT_Y + 128), (x - 17, CUT_Y + 128)]); ink(c, "#4A3226", 5)
        c.new_path(); poly(c, [(x - 10, CUT_Y + 126), (x - 9, CUT_Y + 44), (x, CUT_Y + 20), (x + 9, CUT_Y + 44), (x + 10, CUT_Y + 126)]); ink(c, "wood_l", 4)
    for x in (990, 1060, 1130):                  # branches with sharpened points
        for a in (-150, -128, -104, -82):
            r = math.radians(a); q = [(x + 20, CUT_Y + 40), (x + 20 + 62 * math.cos(r), CUT_Y + 40 + 62 * math.sin(r)), (x + 20 + 125 * math.cos(r + .1), CUT_Y + 40 + 125 * math.sin(r + .1))]
            line(c, q, "ink", 15, True); line(c, q, "wood_l", 7, True)
    for x, wet in ((1275, False), (1440, True)):     # the ditch near the wall is dry on high ground; one holds water on low ground
        c.new_path(); poly(c, [(x - 66, CUT_Y - 6), (x + 66, CUT_Y - 6), (x + 30, CUT_Y + 150), (x - 30, CUT_Y + 150)]); ink(c, "#5E4434", 5)
        if not wet:
            continue
        c.new_path(); poly(c, [(x - 46, CUT_Y + 78), (x + 46, CUT_Y + 78), (x + 30, CUT_Y + 148), (x - 30, CUT_Y + 148)]); ink(c, "#6F9DB0", 0)
    c.new_path(); poly(c, [(1520, CUT_Y), (1620, CUT_Y - 170), (1960, CUT_Y - 170), (1960, CUT_Y)]); ink(c, "#8C6844", 6)
    palisade(c, 1625, 1960, CUT_Y - 166, 130, 5, 34)


@lru_cache(maxsize=64)
def _set_fn(name, light):
    def f(cv):
        sk, tn, _, _ = LIGHTS[light]
        if name != "tent":
            sky(cv, sk, 640)
            c = cv.ctx
            if light == "dusk":
                glow(c, 1500, 560, 620, "#FFD27A", .7)
            elif light == "night":
                rnd = random.Random(2)
                for _ in range(70):
                    ell(c, rnd.uniform(0, W), rnd.uniform(0, 420), rnd.uniform(1.2, 2.8)); ink(c, "#E8ECF6", 0)
                ell(c, 1560, 150, 52); ink(c, "#F3EFD8", 0); ell(c, 1582, 138, 46); ink(c, "#16254A", 0)
        cv.ctx.push_group()
        _scenery(name, cv)
        if tn and name != "tent":
            cv.ctx.set_operator(cairo.OPERATOR_ATOP); cv.ctx.set_source_rgba(*rgba(*tn)); cv.ctx.paint(); cv.ctx.set_operator(cairo.OPERATOR_OVER)
        cv.ctx.pop_group_to_source(); cv.ctx.paint()
    f.__name__ = f"set_{name}_{light}"
    return f


def put_lit(cv, maker, lights):
    la, lb, u = lights
    put(cv, maker(la))
    if u > 0:
        c = cv.ctx
        c.save(); c.scale(1 / M.RES, 1 / M.RES); c.set_source_surface(layer(maker(lb)), 0, 0); c.paint_with_alpha(u); c.restore()


CLOUDS = {"day": .55, "noon": .5, "overcast": .32, "morning": .45, "golden": .4, "dusk": .28, "night": .08}


# ------------------------------------------------------------------ stage props
def draw_prop(cv, p, t, tint, T):
    """Movable or changing things on a stage. T = light name for glow choices."""
    c, k = cv.ctx, p["prop"]
    a = alpha(p, t)
    if a <= 0:
        return
    x, y = p.get("x", 0), p.get("y", 840)
    for q in p.get("keys", ()):
        u = (linear if p.get("linear") else ease)(seg(t, q["at"], q["at"] + q.get("dur", .8)))
        x, y = x + (q.get("x", x) - x) * u, y + (q.get("y", y) - y) * u
    c.push_group()
    if k == "grain":
        n = p.get("n", 8)
        for q in p.get("keys", ()):
            n += (q["n"] - n) * ease(seg(t, q["at"], q["at"] + .5)) if "n" in q else 0
        grain_pile(c, x, y, n, p.get("s", 1))
    elif k == "table":
        table(c, x, y, p.get("w", 420), p.get("h", 150))
    elif k == "lamp":
        pass
    elif k == "chair":
        chair(c, x, y, p.get("s", 1))
    elif k == "palisade":
        palisade(c, p["x0"], p["x1"], y, p.get("h", 110), 5, p.get("stake", 34), c="#A8703E", seed=p.get("seed", 2))
    elif k == "stakes":                 # fence posts rising one after another
        n = p["n"]; g = p.get("grow", {"at": -99, "until": -98})
        sw = (p["x1"] - p["x0"]) / n
        for i in range(n):
            u = back(seg(t, g["at"] + (g["until"] - g["at"]) * i / n, g["at"] + (g["until"] - g["at"]) * i / n + .45), 1.9)
            if u > .02:
                xx, hh = p["x0"] + i * sw, p.get("h", 150) * (1 + .05 * math.sin(i * 2.3)) * u
                c.new_path(); poly(c, [(xx, y), (xx, y - hh + sw * .6), (xx + sw / 2, y - hh), (xx + sw, y - hh + sw * .6), (xx + sw, y)]); ink(c, mix("#A8703E", "ink", .05 + .1 * ((i * 7) % 3) / 2), 5)
    elif k == "sword":
        draw_weapon(c, "longsword", x, y, p.get("rot", 84), 6 * 1)
    elif k == "ladder":
        hh = p.get("h", 260); dx = p.get("lean", 70)
        ox, oy = p.get("rung", (52, 0))
        for q in (0, 1):
            tube(c, [(x + q * ox, y + q * oy), (x + q * ox + dx, y + q * oy - hh)], "wood_l", 9, 5, False)
        for i in range(1, 8):
            tube(c, [(x + dx * i / 8, y - hh * i / 8), (x + ox + dx * i / 8, y + oy - hh * i / 8)], "wood", 6, 4, False)
    elif k == "cover":                  # brushwood over a pit; drops in when opened
        u = seg(t, p.get("open_at", NEVER), p.get("open_at", NEVER) + .5)
        for i in range(7):
            q = u * u * (70 + 9 * i)
            xx = x - 54 + i * 18
            line(c, [(xx - 12, CUT_Y + 4 + q), (xx + 16 - u * 14, CUT_Y - 3 + q * 1.1)], "ink", 11); line(c, [(xx - 12, CUT_Y + 4 + q), (xx + 16 - u * 14, CUT_Y - 3 + q * 1.1)], ("#A6894F", "#7E9657")[i % 2], 6)
    elif k == "lily":                   # the flower shape of a pit, drawn in orange
        u = ease(seg(t, p["at"], p["at"] + .7))
        for i in range(5):
            r = math.radians(-90 + (i - 2) * 34 * u)
            px, py = x + math.cos(r) * 118, CUT_Y + 112 + math.sin(r) * 150 * u
            c.new_path(); curve(c, [(x, CUT_Y + 126), ((x + px) / 2 - 22, (CUT_Y + 126 + py) / 2), (px, py), ((x + px) / 2 + 22, (CUT_Y + 126 + py) / 2)], True); src(c, "accent", .22 * u); c.fill_preserve(); src(c, "accent", u); c.set_line_width(6); c.stroke()
    elif k == "dust":
        for i in range(p.get("n", 9)):
            r = random.Random(i)
            xx = x + r.uniform(-1, 1) * p.get("w", 500) + 12 * math.sin(t * 2 + i); s = r.uniform(.7, 1.5) * (1 + .12 * math.sin(t * 3 + i * 2))
            cloud(c, xx, y + r.uniform(-14, 14), s * p.get("s", 1), "#D9C59A", .62)
    elif k == "flame":
        draw_weapon(c, "torch", x, y, 0, 6, t + x)
    elif k == "riders":                 # row of horsemen rising behind a crest
        u = ease(seg(t, p.get("rise", 0), p.get("rise", 0) + 1.6))
        for i, (kind, xx, col) in enumerate((("roman_rider", 400, "#8A5A3A"), ("german_rider", 640, "#5E4A3E"), ("roman_rider", 880, "#A9835A"), ("german_rider", 1120, "#6B5040"), ("roman_rider", 1360, "#8A5A3A"), ("german_rider", 1600, "#74543E"))):
            draw_horse(c, xx, 860 - 290 * u + 7 * math.sin(t * 7 + i * 1.9) * u + 14 * (i % 2), 240, 1, None, col, rider=kind, rider_kw=dict(pose="salute", expr="fierce"), t=t + i)
    elif k == "armour":                 # helmet and breastplate laid on the ground
        c.translate(x, y); c.new_path(); curve(c, [(-62, 0), (-66, -40), (-52, -78), (-22, -66), (22, -66), (52, -78), (66, -40), (62, 0)], True); ink(c, "bronze", 6, shade=A.sh(lambda q: q.rectangle(10, -100, 90, 120)))
        line(c, [(0, -60), (0, -10)], "bronze_l", 4); c.translate(112, 0); c.new_path(); curve(c, [(-40, 0), (-40, -44), (0, -84), (40, -44), (40, 0)], True); ink(c, "iron", 6); line(c, [(-42, -6), (42, -6)], "brass", 9); ell(c, 0, -86, 7); ink(c, "brass", 5)
    elif k == "paper":
        c.new_path(); poly(c, [(x - 90, y + 12), (x - 66, y - 12), (x + 96, y - 12), (x + 84, y + 12)]); ink(c, "#F3E3B8", 5)
        for i in range(3):
            line(c, [(x - 60 + i * 2, y - 5 + i * 6), (x + 50 - i * 14, y - 5 + i * 6)], "#9A7B52", 3)
    elif k == "glowwin":
        pass
    elif k == "tent":
        tent(c, x, y, p.get("w", 300), 6)
    elif k == "scales":
        pass
    if tint and tint[1] and k not in ("lily", "flame", "dust"):
        c.set_operator(cairo.OPERATOR_ATOP); c.set_source_rgba(*rgba(tint[0], tint[1])); c.paint(); c.set_operator(cairo.OPERATOR_OVER)
    c.pop_group_to_source(); c.paint_with_alpha(a)
    if k == "lamp":
        lamp(c, x, y, t, p.get("s", 1.2)); f = 1 + .05 * math.sin(t * 11) + .04 * math.sin(t * 17)
        glow(c, x + 50, y - 50, 520 * f, "#FFB95A", .5)
    elif k == "flame":
        glow(c, x, y - 60, 170 * (1 + .07 * math.sin(t * 12 + x)), "#FFB347", .5)
    elif k == "glowwin":                # lit windows in a far town
        for i, (dx, dy) in enumerate(((-210, 0), (-60, -6), (90, 2), (230, -4))):
            f = a * (.75 + .25 * math.sin(t * 2.2 + i * 1.7))
            rrect(c, x + dx, y + dy, 15, 15, 2); src(c, "#FFC65A", f); c.fill(); glow(c, x + dx + 7, y + dy + 7, 46, "#FFB347", .55 * f)


def draw_stage(cv, shot, t, dur):
    """People in a place. Actors, crowds and props are painted from back to front by their ground y."""
    c = cv.ctx
    lights = light_at(shot.get("light", "day"), t)
    la, lb, u = lights
    name = shot["set"]
    slope = SLOPES.get(name)
    c.save()
    camera(cv, shot, t, dur)
    put_lit(cv, lambda l: _set_fn(name, l), lights)
    if name != "tent":
        ca = CLOUDS[la] + (CLOUDS[lb] - CLOUDS[la]) * u
        for x, y, s, v in ((300, 130, 1.5, 7), (1060, 90, 1.1, 5), (1660, 170, 1.7, 9)):
            cloud(c, x + v * t * (.3 if shot.get("still") else 1), y, s, "#FFFFFF" if la not in ("dusk", "overcast") else ("#FFB070" if la == "dusk" else "#E6E6E0"), ca)
    ft = tint_mix(la, lb, u, 2) if name != "tent" else ("#3A1E10", .16)
    st = tint_mix(la, lb, u, 1, .9) if name != "tent" else None
    items = []
    for a in shot.get("actors", ()):
        s = actor_state(a, max(t, a.get("at", 0)), slope)
        items.append((a.get("z", s["y"]), lambda a=a: (_shadow_for(c, a, t, slope), draw_actor(cv, a, t, ft, slope))))
    for cr in shot.get("crowds", ()):
        for y, fn in crowd_items(cr, slope):
            items.append((cr.get("z", y), lambda fn=fn: fn(cv, t, ft)))
    for p in shot.get("props", ()):
        items.append((p.get("z", p.get("y", 840)), lambda p=p: draw_prop(cv, p, t, st, la)))
    if name in ("town", "hillside", "rampart_town") and shot.get("still"):       # only the grass moves
        for i in range(16):
            r = random.Random(i + 40)
            x, y = r.uniform(40, W - 40), r.uniform(880, 1040)
            for d in (-1, 0, 1):
                line(c, [(x + d * 4, y), (x + d * 11 + 8 * math.sin(t * 1.3 + x * .01), y - 34 + 6 * abs(d))], "#7F8060", 4.5)
    for _, fn in sorted(items, key=lambda q: q[0]):
        fn()
    c.restore()
    vignette(cv, round(LIGHTS[la][3] + (LIGHTS[lb][3] - LIGHTS[la][3]) * u, 1) if name != "tent" else .5)


def _shadow_for(c, a, t, slope):
    if a.get("shadow") is False or t < a.get("at", -99) or t > a.get("until", NEVER) or slope:
        return
    s = actor_state(a, t, slope)
    c.new_path(); ell(c, s["x"], s["y"], s["h"] * (.62 if a.get("horse") else .29), s["h"] * .045); src(c, "#2A1030", .24); c.fill()


# ------------------------------------------------------------------ split screen
def draw_split(cv, shot, t, dur):
    """Two stages side by side; "right_lit"/"left_lit" say when each half lights up."""
    c = cv.ctx
    for i, side in enumerate(("left", "right")):
        sub = shot[side]
        c.save(); c.rectangle(i * 964, 0, 956, H); c.clip()
        c.translate(-sub.get("shift", 480) + i * 960, 0)
        draw_stage(cv, {**sub, "cam": sub.get("cam", [[960, 540, 1], [960, 540, 1]])}, t, dur)
        c.restore()
        lit = ease(seg(t, shot.get(side + "_lit", -99), shot.get(side + "_lit", -99) + .7))
        if side == "right" and lit > 0 and shot.get("gold", True):
            c.save(); c.rectangle(964, 0, 956, H); c.clip(); glow(c, 1440, 380, 760, "#FFC93C", .16 * lit); c.restore()
        if lit < 1:
            c.rectangle(i * 964, 0, 956, H); src(c, "#14101C", .78 * (1 - lit)); c.fill()
    c.rectangle(955, 0, 10, H); src(c, "cream"); c.fill()


# ------------------------------------------------------------------ close-up
def draw_closeup(cv, shot, t, dur):
    """One big face. keys: expr / look ("left", "right", "front", "down", [x, y]) / blink. The head follows the eyes."""
    c = cv.ctx
    la, lb, u = light_at(shot.get("light", "dusk"), t)
    who = shot.get("who", "caesar")
    k = 1 + .03 * ease(t / max(dur, 1))
    for q in shot.get("keys", ()):
        k += q.get("punch", 0) * out(seg(t, q["at"], q["at"] + .45))
    c.save(); push(cv, 960, 560, k)
    bg = shot.get("bg", "crowds")
    fl = 1 + .07 * math.sin(t * 11) + .05 * math.sin(t * 17.3)
    if bg == "crowds":
        put(cv, M._close_bg)
        for x in (130, 1790):
            glow(c, x, 620, 420 * fl, "#FFB14A", .28 * fl)
        for kind, x, y, h, f, cyc, ph, sp, w, amt in M.CLOSE_CAST:
            close = 1 - ease(seg(t, 0, shot.get("close_in", .01)))
            v = (t * sp / CYCLES[cyc][1] + ph) % 1
            x += (1 if x > 960 else -1) * 260 * close
            draw_live(cv, kind, x, y, h, f, M.cycle_pose(cyc, v), M.expr("shout", open_mouth=CYCLES[cyc][3](v)), tint=("#4A2547", amt), weapon=w, t=t + ph * 9)
        glow(c, 960, 480, 560, "#FFB35C", .5 * fl)
    else:
        put_lit(cv, lambda l: _set_fn(bg, l), (la, lb, u))
        ft = tint_mix(la, lb, u, 2)
        for cr in shot.get("crowds", ()):
            for _, fn in sorted(crowd_items(cr), key=lambda q: q[0]):
                fn(cv, t, ft)
        c.rectangle(-50, -50, W + 100, H + 100); src(c, "#F8EBCB" if la in ("day", "noon", "morning") else "#2A2038", .22); c.fill()
    names = {"left": (-1, 0), "right": (1, 0), "front": (0, 0), "down": (0, .8), "up": (0, -.8)}
    def eyes(q):
        v = names.get(shot.get("look", "front"), (0, 0))
        for key in shot.get("keys", ()):
            if "look" in key and q > key["at"]:
                g = names[key["look"]] if isinstance(key["look"], str) else tuple(key["look"])
                e = out((q - key["at"]) / .14)
                v = (v[0] + (g[0] - v[0]) * e, v[1] + (g[1] - v[1]) * e)
        return v
    ex = blend_expr(shot.get("expr", "calm"), shot.get("expr", "calm"), 0)
    blinks = [1.1 + i * 2.9 for i in range(int(dur / 2.9) + 1)]
    for key in shot.get("keys", ()):
        if t > key["at"]:
            ex = blend_expr(ex, key["expr"], ease((t - key["at"]) / key.get("de", .3))) if "expr" in key else ex
        if "expr" in key or "look" in key:
            blinks = [b for b in blinks if abs(b - key["at"]) > .6] + [key["at"] - .06]
    look = eyes(t)
    lag = lambda d: sum(eyes(t - d - j * .05)[0] for j in range(5)) / 5
    turn, body = lag(.06), lag(.2)
    p = get_pose("relaxed")
    p.update(turn=.26 * turn, look=look, tilt=-2 + 3.5 * turn + .8 * math.sin(t * 1.7), hx=6 * turn, lean=1.6 * body, hy=.8 * math.sin(t * 3 - .6) + 2 * look[1], bob=1.2 * math.sin(t * 3), blink=blink_at(t, *blinks))
    drops = []
    if "sweat" in shot:
        a = shot["sweat"] if shot["sweat"] > 0 else 0
        for n in range(3):
            s0 = a + n * 2.6
            x0, x1, y0 = ((-47, -37, -14), (50, 38, 12), (-47, -37, -14))[n]
            g, q = back(seg(t, s0, s0 + .45)), clamp(seg(t, s0 + .8, s0 + 2.1)) ** 1.6
            z = (1 if n != 1 else .8) * g * (1 - seg(q, .86, 1))
            if z > .22:
                drops.append((x0 + (x1 - x0) * q - 4 * math.sin(math.pi * q), y0 + (50 - y0) * q, z))
    extra = {q: shot[q] for q in ("weapon", "shield", "cloak") if q in shot}
    draw_live(cv, who, 960, 1930, 1800, 1, p, ex, lw=4.4, detail=True, sweat=drops, firelight=clamp(.95 * fl, 0, 1.3) if bg == "crowds" else 0,
              nose_dir=clamp(1 + 2 * min(0, turn + .1), -1, 1), t=0, tint=tint_mix(la, lb, u, 2, .35) if bg != "crowds" else None, name=who, **extra)
    c.restore()
    vignette(cv, .4 if bg == "crowds" else .2)


# ------------------------------------------------------------------ wall assault (perspective)
def draw_wall(cv, shot, t, dur):
    M.shot_wall(cv, t + shot.get("skip", 0), light=shot.get("light", "dusk"), caesar=shot.get("caesar", True), look_both=shot.get("look_both", False), horn=shot.get("horn", True), speed=shot.get("speed", 1))


# ------------------------------------------------------------------ MAP
WX, WY = 262, 650                 # relief army's hill
NX, NY = 985, 214                 # northern hill
TOWN_LABEL = (CX, CY + 128)
PATHS = {                         # named arrow routes
    "west_push": [(470, 640), (535, 636), (606, 628)], "west_low": [(460, 740), (560, 770), (690, 766)], "west_high": [(470, 540), (560, 500), (645, 470)],
    "loop": [(420, 455), (520, 250), (700, 104), (880, 66), (1010, 72)], "strike": [(1010, 84), (1006, 140), (992, 232)],
    "town_west": [(1030, 575), (930, 580), (806, 590)], "town_north": [(1180, 470), (1160, 420), (1140, 376)], "town_south": [(1260, 660), (1290, 740), (1300, 772)], "town_east": [(1390, 575), (1490, 575), (1612, 585)],
    "cavalry": [(1560, 300), (1560, 130), (1390, 62), (1190, 56), (1075, 104)], "ride_w": [(760, 560), (600, 480), (330, 420), (60, 330)], "ride_n": [(1000, 420), (880, 300), (700, 130), (560, 50)],
    "ride_e": [(1440, 480), (1640, 330), (1780, 180), (1870, 90)], "ride_s": [(1000, 720), (860, 860), (640, 940), (420, 1010)], "plain_green": [(450, 700), (520, 724), (600, 740)], "plain_red": [(800, 742), (720, 744), (604, 742)],
    "food_w": [(330, 560), (600, 590), (880, 590)], "food_n": [(1100, 60), (1140, 220), (1190, 420)], "food_e": [(1860, 480), (1680, 540), (1500, 570)], "food_s": [(1420, 980), (1380, 860), (1300, 740)],
    "link_town": [(1010, 590), (900, 596), (812, 600)], "link_west": [(470, 640), (540, 630), (604, 620)],
}


def strip_xy(a, side=0.0):
    """Ground point on the Roman strip at angle a (0 east, 90 south, 180 west, 270 north). side -1 inner edge, +1 outer edge."""
    r = math.radians(a)
    return ring_pt(CX, CY, (ORX + IRX) / 2 + side * (ORX - IRX) * .32, (ORY + IRY) / 2 + side * (ORY - IRY) * .32, r)


def _rivers(c):
    for pts in ([(1960, 372), (1700, 356), (1480, 392), (1220, 384), (980, 398), (800, 424), (640, 470), (420, 440), (200, 462), (-40, 440)],
                [(1960, 800), (1740, 770), (1560, 742), (1400, 758), (1210, 766), (1010, 752), (850, 728), (700, 800), (520, 880), (300, 900), (-40, 930)]):
        for w, col in ((28, "#9DAE8D"), (18, "#8DB9BE")):
            line(c, pts, col, w, True)


MAP_TINT = {"day": "#FFFFFF", "noon": "#FFFFFF", "overcast": "#C4CCD2", "morning": "#FFE9CF", "golden": "#FFD69A", "dusk": "#E2B3BE", "night": "#566BBE"}     # multiplied over the map


def _map_ground(mode):
    def f(cv):
        c = cv.ctx
        if mode == "diagram":
            src(c, "#EFE6CB"); c.paint()
            for x in range(0, W + 1, 80):
                line(c, [(x, 0), (x, H)], "#E4D8B6", 2)
            for y in range(0, H + 1, 80):
                line(c, [(0, y), (W, y)], "#E4D8B6", 2)
            c.new_path(); ell(c, NX, NY, 290, 118); ink(c, "#DCCFA8", 5, "#A99A70")
            return
        old = mode == "old"
        src(c, "#E5D2A0" if old else "#C9BF8D"); c.paint()
        rnd = random.Random(4)
        for _ in range(26):
            ell(c, rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(80, 220), rnd.uniform(30, 70)); src(c, "#D6BF88" if old else "#BBB37E", .5); c.fill()
        map_hill(c, WX, WY, 300, 232, 3, 32)
        map_hill(c, NX, NY, 300, 128, 3, 30)
        _rivers(c)
        for x, y, h in ((60, 330, 100), (560, 330, 76), (1620, 130, 86), (1710, 170, 70), (1870, 300, 95), (1856, 700, 90), (90, 210, 86), (620, 930, 76), (1820, 930, 84)):
            tree(c, x, y, h, lw=4, leaf="#7E9657")
        map_hill(c, CX, CY + 24, 330, 158, 3, 26)
        for x, y, s in ((-150, -38, .9), (-78, -62, 1), (0, -70, 1), (80, -62, 1), (152, -38, .9)):
            hut(c, CX + x, CY + y, s, 3.5)
        if old:       # sepia wash and folded edges
            c.rectangle(0, 0, W, H); src(c, "#C08A45", .30); c.fill()
            for x in (640, 1280):
                line(c, [(x, 0), (x, H)], mix("#C08A45", "ink", .25), 2.5)
            line(c, [(0, 540), (W, 540)], mix("#C08A45", "ink", .25), 2.5)
    f.__name__ = f"map_{mode}"
    return f


@lru_cache(maxsize=4)
def map_ground(mode):
    return _map_ground(mode)


def _part_path(c, part):
    c.new_path()
    if part == "town":
        ell(c, CX, CY + 10, 300, 150)
    elif part == "west":
        ell(c, WX, WY - 10, 300, 236)
    elif part == "north":
        ell(c, NX, NY - 4, 306, 138)
    elif part in ("inner", "outer"):
        ell(c, CX, CY, *((IRX, IRY) if part == "inner" else (ORX, ORY)))


def _glows(c, shot, t):
    """Parts of the map lighting up."""
    for g in shot.get("glow", ()):
        a = alpha(g, t, .5)
        if a <= 0:
            continue
        a *= .78 + .22 * math.sin(t * 3.2)
        col = g.get("color", "#FFC21F")
        if g["part"] == "strip":
            _annulus(c, (IRX + 2, IRY + 2), (ORX - 2, ORY - 2), rgba(col, .85 * a))
        else:
            _part_path(c, g["part"])
            if g["part"] in ("town", "west", "north"):
                src(c, col, .30 * a); c.fill_preserve()
            for w, k in ((34, .25), (20, .4), (9, 1)):
                src(c, col, a * k); c.set_line_width(w); c.stroke_preserve()
            c.new_path()


def _ring_state(r, t):
    """Build progress 0..1.12 of a ring declared as true or {"at", "dur"}."""
    if not r:
        return 0
    if r is True or r.get("at", -99) < -50:
        return 1.12
    return 1.12 * (linear if r.get("round") else ease)(seg(t, r["at"], r["at"] + r.get("dur", 2.5)))


def _way(ring, a):
    """Build order of a ring: both ways from the north, or "round" once clockwise."""
    return ((a + math.pi / 2) % TAU) / TAU if isinstance(ring, dict) and ring.get("round") else _north(a)


def _rise(p, gap=None, t=0, ring=None):
    def f(a, tower):
        g = 1
        if gap:
            d = abs((math.degrees(a) - gap["angle"] + 180) % 360 - 180)
            if d < gap.get("width", 16):
                g = 0 if gap.get("closes", NEVER) > t else back(seg(t, gap["closes"] + d * .02, gap["closes"] + .4 + d * .02), 2)
        q = p - _way(ring, a) - (.05 if tower else 0)
        return g * back(q / (.16 if tower else .11), 2.4) if q > 0 else 0
    return f


def _old_rings(c, shot, t):
    """Evidence view: solid orange where traces were found, dotted where the line is unknown."""
    lit = [(150, 205), (232, 262), (285, 330), (20, 62), (95, 128)]
    a0 = shot.get("found_at", 0)
    for j, (rx, ry) in enumerate(((IRX, IRY), (ORX, ORY))):
        c.new_path(); ell(c, CX, CY, rx, ry); c.set_dash([16, 15]); src(c, "#6E4A2C"); c.set_line_width(7); c.stroke(); c.set_dash([])
        full = 1 - ease(seg(t, shot.get("gaps_at", -99), shot.get("gaps_at", -99) + 1))
        if full > 0:
            c.new_path(); ell(c, CX, CY, rx, ry); src(c, "#6E4A2C", full); c.set_line_width(13); c.stroke()
        for i, (d0, d1) in enumerate(lit):
            u = ease(seg(t, a0 + i * .28 + j * .14, a0 + i * .28 + j * .14 + .5))
            if u:
                d0, d1 = d0 + j * 9, d1 + j * 5
                pts = [ring_pt(CX, CY, rx, ry, math.radians(d0 + (d1 - d0) * u * q / 12)) for q in range(13)]
                line(c, pts, "ink", 24); line(c, pts, "accent", 15)


def _diagram_base(c, shot, t):
    """Flat shapes: town, strip, western army."""
    blob = lambda x, y, rx, ry, col: (c.new_path(), ell(c, x, y, rx, ry), ink(c, col, 8))
    blob(WX, WY, 210, 176, "green")
    c.new_path(); ell(c, CX, CY, ORX, ORY); ink(c, "#E3BE82", 0); ell(c, CX, CY, IRX, IRY); ink(c, "#EFE6CB", 0)
    _glows(c, shot, t)
    blob(CX, CY + 4, 250, 120, "blue")
    for rx, ry in ((IRX, IRY), (ORX, ORY)):
        for w, col in ((26, "ink"), (15, "wood_l")):
            c.new_path(); ell(c, CX, CY, rx, ry); src(c, col); c.set_line_width(w); c.stroke()


def _token(c, x, y, s, col="crimson", lw=6, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    A.draw_shield(c, "scutum", 0, 0, 0, lw)
    c.restore()


def _flash(c, x, y, r, t, a):
    k = .55 + .45 * math.sin(t * 9)
    glow(c, x, y, r * 1.7, "accent", .8 * a * k + .2 * a)
    c.new_path()
    for i in range(16):
        q = TAU * i / 16 + t * .5; rr = r * ((1 + .08 * k) if i % 2 else .62)
        (c.line_to if i else c.move_to)(x + rr * math.cos(q), y + rr * .72 * math.sin(q))
    c.close_path(); src(c, "accent", .55 * a + .4 * a * k); c.fill_preserve(); src(c, "ink", a); c.set_line_width(5); c.stroke()


def _sign(c, x, y, t, a):
    """Danger sign: orange triangle with a mark."""
    k = (1 + .08 * math.sin(t * 8)) * a
    if k <= .02:
        return
    c.save(); c.translate(x, y); c.scale(k, k); c.new_path()
    poly(c, [(0, -58), (58, 44), (-58, 44)]); ink(c, "accent", 10); line(c, [(0, -22), (0, 10)], "ink", 13); ell(c, 0, 29, 7); ink(c, "ink", 0); c.restore()


def _mini_camp(c, x, y):
    """Roman camp on the lower slope of the northern hill."""
    c.new_path(); ell(c, x, y, 96, 40); ink(c, "#E3B564", 5, "#6E5B41")
    tent(c, x - 40, y + 6, 56, 3.5); tent(c, x + 34, y + 4, 56, 3.5)
    for i in range(15):
        a = math.pi * (i / 14)
        xx, yy = x + 96 * math.cos(a), y + 40 * math.sin(a)
        c.new_path(); poly(c, [(xx - 6, yy), (xx - 6, yy - 17), (xx, yy - 24), (xx + 6, yy - 17), (xx + 6, yy)]); ink(c, "wood_l", 2.6)


def _map_caesar(cs, t):
    """Caesar on the map: position given as strip angle "a" or x/y; moves between keys."""
    def place(k):
        return strip_xy(k["a"], k.get("side", .1)) if "a" in k else (k["x"], k["y"])
    keys = []
    a_prev = cs.get("a")
    for k in cs.get("keys", ()):
        k = dict(k)
        if "a" in k and a_prev is not None and k.get("walk", True):       # follow the ring in small steps
            n = max(2, int(abs(k["a"] - a_prev) / 12))
            d = k.get("dur", abs(k["a"] - a_prev) / (70 if k.get("gait") == "run" else 42)) / n
            for i in range(1, n + 1):
                x, y = strip_xy(a_prev + (k["a"] - a_prev) * i / n, .1)
                keys.append({"at": k["at"] + (i - 1) * d, "x": x, "y": y + 42, "dur": d, "gait": k.get("gait", "run"), "ring": True})
            a_prev = k["a"]
            rest = {q: v for q, v in k.items() if q not in ("a", "dur", "gait", "walk", "at")}
            if rest:
                keys.append({"at": k["at"] + n * d, **rest})
        else:
            keys.append(k)
    x, y = place(cs)
    return {**{"kind": "caesar", "h": 172, "pose": "stand", "expr": "calm", "lw": 8}, **{q: v for q, v in cs.items() if q not in ("a", "keys", "side")},
            "x": x, "y": y + (42 if "a" in cs else 0), "keys": sorted(keys, key=lambda q: q["at"])}


def _fold_caesar(a, t, cv, tint):
    """Ring steps are continuous: join consecutive steps into one smooth run."""
    ring = [k for k in a["keys"] if k.get("ring") and k["at"] < t]
    if ring and t < ring[-1]["at"] + ring[-1]["dur"]:
        i = len(ring) - 1
        k = ring[i]
        x0, y0 = (ring[i - 1]["x"], ring[i - 1]["y"]) if i else (a["x"], a["y"])
        u = (t - k["at"]) / k["dur"]
        x, y = x0 + (k["x"] - x0) * u, y0 + (k["y"] - y0) * u
        speed = math.hypot(k["x"] - x0, k["y"] - y0) / k["dur"]
        p = run_pose(t * max(speed, 90) / a["h"] * 400 / (4 * 46), "command" if a.get("point_run") else "charge", 40)
        p["wind"] = -46; p["flutter"] = 12; p["blink"] = 0
        face = 1 if k["x"] >= x0 else -1
        draw_live(cv, "caesar", x, y, a["h"], face, p, M.expr(a.get("run_expr", "stern")), tint=tint, rim=("white", 4), lw=8, t=t, name="caesar")
        return
    still = {**a, "keys": [({"at": k["at"], "x": k["x"], "y": k["y"], "dur": .001, "face": None} if k.get("ring") else k) for k in a["keys"]]}
    for k in still["keys"]:
        if k.get("face", 0) is None:
            del k["face"]
    draw_actor(cv, {**still, "rim": ("white", 4)}, t, tint)


def _map_people(cv, shot, t, items, ft):
    """Standard troops of the map, each group optional."""
    c = cv.ctx
    romans = shot.get("romans")
    if romans:
        r0 = romans.get("at", -99) if isinstance(romans, dict) else -99
        cs = shot.get("caesar")
        skip = [q for q in ([cs["a"]] if cs and "a" in cs else []) + [k["a"] % 360 for k in (cs or {}).get("keys", ()) if "a" in k] + list(shot.get("clear", ()))]
        for i in range(20):
            a = 360 * (i + .5) / 20
            x, y = strip_xy(a, .5 if i % 2 == 0 else -.5)
            if abs((a - 90 + 180) % 360 - 180) < 20 or any(abs((a - s + 180) % 360 - 180) < 17 for s in skip):
                continue
            o = i % 2 == 0
            t0 = r0 + 1.1 * _north(math.radians(a)) if r0 > -50 else -99
            items.append((y + 26, lambda x=x, y=y, i=i, o=o, a=a, t0=t0: _map_roman(cv, x, y + 26, i, 1 if (math.cos(math.radians(a)) > 0) == o else -1, t, t0, ft, shot)))
    town = shot.get("town")
    if town:
        t0 = town.get("at", -99)
        mood = town.get("mood", "idle")
        for i, (x, y, k) in enumerate(((4, 58, "vercingetorix"), (-66, 46, "gaul_bare"), (76, 46, "gaul_young"), (-132, 26, "gaul"), (142, 26, "gaul_elder"))):
            if town.get("leader") is False and i == 0:
                continue
            m = mood if isinstance(mood, str) else next((q["v"] for q in reversed(mood) if t >= q.get("at", -99)), "idle")
            items.append((CY + y, lambda x=x, y=y, k=k, i=i, m=m: _map_gaul(cv, CX + x, CY + y, k, 124 if i == 0 else 96, i, m, t, t0 + i * .1 if t0 > -50 else -99, ft)))
    west = shot.get("west")
    if west:
        ta = west.get("at", -99)
        n = 0
        for r, cols in enumerate((3, 4, 3)):
            for q in range(cols):
                n += 1
                sd = (n * 2.37) % 7
                x = WX + (q - (cols - 1) / 2) * 116 + (8 if r == 1 else 0); y = 596 + r * 84 + (n * 13) % 9
                arr = ta + .09 * (4 - q) + .04 * sd if ta > -50 else -99
                items.append((y, lambda x=x, y=y, n=n, arr=arr, sd=sd: _map_relief(cv, x, y, ALL_GAULS[(n * 4) % 9], t, arr, sd, west, ft)))


def _map_roman(cv, x, y, i, f, t, t0, ft, shot):
    sx, sy = pop(seg(t, t0, t0 + .38)) if t0 > -50 else (1, 1)
    if sy > .02:
        draw_cycle(cv, "legionary2" if i % 4 < 2 else "legionary", x, y, 92, "alert" if shot.get("alert") else "idle", t / 2.6 + i * .37, f, "worried" if shot.get("alert") else "stern", 10, sx, sy, tint=ft, weapon="pilum")


def _map_gaul(cv, x, y, k, h, i, mood, t, t0, ft):
    sx, sy = pop(seg(t, t0, t0 + .4)) if t0 > -50 else (1, 1)
    if sy <= .02:
        return
    if mood == "cheer":
        v = t / .95 + i * .37
        draw_live(cv, k, x, y, h, 1 if x > CX else -1, _cheer(v % 1), M.expr("cheer", open_mouth=.5 + .5 * abs(math.sin(TAU * v))), sx, sy, tint=ft, lw=10)
    else:
        e = {"idle": "stern", "worried": "worried", "sad": "sad", "angry": "shout"}[mood]
        p = idle("down" if mood == "sad" else "guard" if k != "vercingetorix" else "stand", t, i * 1.7)
        p["blink"] = blink_at((t + i) % 3.3, 2)
        draw_live(cv, k, x, y, h, 1 if x > CX else -1, p, M.expr(e), sx, sy, tint=ft, lw=10)


def _map_relief(cv, x, y, k, t, arr, sd, west, ft):
    out_t = west.get("leaves", NEVER) + sd * .12
    if t > out_t:                         # run home
        u = t - out_t
        xx = x - 190 * u
        if xx > -120:
            draw_cycle(cv, k, xx, y, 148, "run", 190 * u / 148 / M.RUN_UNITS + sd, -1, "worried", 9, tint=ft)
        return
    cyc = ("shake", "taunt", "bang", "idle")[int(sd * 3) % 4] if west.get("mood", "angry") == "angry" else west["mood"]
    if arr < -50:
        draw_cycle(cv, k, x, y, 148, cyc, t / CYCLES[cyc][1] + sd, 1, "shout" if cyc != "idle" else "stern", 9, tint=ft)
        return
    u = seg(t, arr - 2.0, arr)
    if u > 0:
        d = 620 * (1 - u) * (1 + .35 * (1 - u)) / 1.35
        M.soldier(cv, k, x - d, y, 148, t, -d / 148, arr, cyc, sd, 1, lw=9, tint=ft)


def draw_map(cv, shot, t, dur):
    """Alesia from above, north up. See render_battle.py for all keys."""
    c = cv.ctx
    mode = shot.get("mode", "normal")
    la, lb, lu = light_at(shot.get("light", "day"), t)
    c.save()
    camera(cv, {"cam": shot.get("cam", [[960, 540, 1.0], [960, 540, 1.02]])}, t, dur)
    put(cv, map_ground(mode))
    pi, po = _ring_state(shot.get("inner"), t), _ring_state(shot.get("outer"), t)
    gap = shot.get("gap")
    ft = None                     # the light is laid over the whole map further down
    for el in shot.get("arrows", ()):       # routes that pass behind the northern hill
        if el.get("behind"):
            _map_arrow(c, el, t)
    if any(el.get("behind") for el in shot.get("arrows", ())):
        map_hill(c, NX, NY, 300, 128, 3, 30)
    if shot.get("camp", bool(shot.get("outer"))) and mode == "normal":
        k = 1 if po >= 1.1 else 0
        if k:
            _mini_camp(c, 870, 262)
    weak = shot.get("weak")
    if weak:
        a = alpha(weak, t)
        if a:
            pulse = .7 + .3 * math.sin(t * 5)
            _part_path(c, "north"); src(c, "accent", .22 * a * pulse); c.fill()
            _part_path(c, "north"); c.set_dash([26, 20], -t * 26); src(c, "accent", a); c.set_line_width(10); c.stroke(); c.set_dash([])
    if mode == "diagram":
        _diagram_base(c, shot, t)
    elif mode == "old":
        _old_rings(c, shot, t)
    else:
        if shot.get("glow"):
            pass
        c.save()
        if isinstance(shot.get("inner"), dict) and shot["inner"].get("round"):
            c.new_path(); c.move_to(CX, CY)
            for i in range(61):
                c.line_to(*ring_pt(CX, CY, ORX * 1.3, ORY * 1.3, -math.pi / 2 + TAU * min(pi, 1) * i / 60))
            c.close_path(); c.clip()
        else:
            M._wedge(c, pi)
        _annulus(c, (IRX - 24, IRY - 16), (IRX - 4, IRY - 2), "#6E5B41"); c.restore()
        c.save(); M._wedge(c, po); _annulus(c, (IRX - 4, IRY - 2), (ORX + 8, ORY + 4), "#E3B564"); _annulus(c, (ORX + 8, ORY + 4), (ORX + 26, ORY + 19), "#6E5B41"); c.restore()
        _glows(c, shot, t)
        if po:
            ring_wall(c, CX, CY, ORX, ORY, math.pi, TAU, 130, grow=_rise(po))
        if pi:
            ring_wall(c, CX, CY, IRX, IRY, math.pi, TAU, 90, 26, 10, grow=_rise(pi, gap, t, shot.get("inner")))
    items = []
    if mode != "old":
        _map_people(cv, shot, t, items, ft)
    cs = shot.get("caesar")
    for a in shot.get("figures", ()):
        if a.get("bright"):
            continue
        s = actor_state(a, max(t, a.get("at", 0)))
        items.append((a.get("z", s["y"]), lambda a=a: draw_actor(cv, a, t, ft)))
    for cr in shot.get("crowds", ()):
        for y, fn in crowd_items(cr):
            items.append((y, lambda fn=fn: fn(cv, t, ft)))
    front = []
    for q in sorted(items, key=lambda q: q[0]):
        q[1]()
    if mode == "normal":
        if pi:
            ring_wall(c, CX, CY, IRX, IRY, 0, math.pi, 90, 26, 10, grow=_rise(pi, gap, t, shot.get("inner")))
        if po:
            ring_wall(c, CX, CY, ORX, ORY, 0, math.pi, 130, grow=_rise(po))
    for ch in shot.get("chevrons", ()):     # small arrows that show which way a wall faces
        a = alpha(ch, t)
        if a:
            rx, ry, d = (IRX, IRY, -1) if ch["ring"] == "inner" else (ORX, ORY, 1)
            for i in range(10):
                r = math.radians(360 * i / 10 + 18)
                m = 8 * math.sin(t * 4 - i * .5)
                x0, y0 = ring_pt(CX, CY, rx + d * (16 + m), ry + d * (10 + m), r); x1, y1 = ring_pt(CX, CY, rx + d * (78 + m), ry + d * (58 + m), r)
                if y1 > 930:
                    continue
                c.push_group(); arrow(c, [(x0, y0), ((x0 + x1) / 2, (y0 + y1) / 2), (x1, y1)], "crimson", 24, 5); c.pop_group_to_source(); c.paint_with_alpha(a)
    # light over the whole map, then torches, then the things that must stay bright
    sc = tint_mix(la, lb, lu, 1)
    if sc:
        c.save(); c.set_operator(cairo.OPERATOR_MULTIPLY); c.rectangle(-100, -100, W + 200, H + 200); src(c, mix(MAP_TINT[la], MAP_TINT[lb], lu)); c.fill(); c.restore()
    nightness = (la == "night") * (1 - lu) + (lb == "night") * lu + .4 * ((la == "dusk") * (1 - lu) + (lb == "dusk") * lu)
    if nightness > 0 and mode == "normal":
        nt = 14 if po else 10
        for i in range(nt if pi or po else 0):
            r = TAU * i / nt + .11
            if _rise(po or pi, None if po else gap, t, shot["inner"] if not po and isinstance(shot.get("inner"), dict) else None)(r, 1) < .9:
                continue
            x, y = ring_pt(CX, CY, *((ORX, ORY) if po else (IRX, IRY)), r)
            f = 1 + .1 * math.sin(t * 12 + i * 2)
            glow(c, x, y - 74, 92 * f, "#FFB347", .75 * nightness)
            if nightness > .5:
                draw_flame(c, x, y - 78, 13, t + i, 3)
    for a in shot.get("figures", ()):        # people who must stay readable at night
        if a.get("bright"):
            draw_actor(cv, a, t, None)
    for f in shot.get("flash", ()):         # fighting at a spot on a wall
        a = alpha(f, t, .25)
        if a > 0:
            x, y = ring_pt(CX, CY, *((IRX, IRY) if f.get("ring") == "inner" else (ORX, ORY)), math.radians(f["a"])) if "a" in f else (f["x"], f["y"])
            _flash(c, x, y - 8, f.get("r", 52), t, a)
    for el in shot.get("arrows", ()):
        if not el.get("behind"):
            _map_arrow(c, el, t)
    for l in shot.get("links", ()):          # dotted line that tries to join two points, then snaps
        a = alpha(l, t)
        if a:
            s = ease(seg(t, l.get("snap", NEVER), l.get("snap", NEVER) + .5))
            (x0, y0), (x1, y1) = l["from"], l["to"]
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            c.set_dash([4, 24])
            for (xa, ya), g in (((x0, y0), -1), ((x1, y1), 1)):
                c.new_path(); c.move_to(xa, ya); c.line_to(mx + (xa - mx) * s * .6, my + (ya - my) * s * .6 + 46 * s); src(c, "accent", a * (1 - .75 * s)); c.set_line_width(14); c.stroke()
            c.set_dash([])
    for tk in shot.get("tokens", ()):        # reserve shields
        x, y, s = _token_xy(tk, t)
        a = clamp((t - tk.get("at", -99)) / .2) * (1 - clamp((t - tk.get("until", NEVER)) / .3))
        if a > 0:
            _token(c, x, y, s * back(seg(t, tk.get("at", -99), tk.get("at", -99) + .35), 2) * max(a, .01))
    for s_ in shot.get("signs", ()):
        _sign(c, s_["x"], s_["y"], t, alpha(s_, t, .25))
    if cs:
        _fold_caesar(_map_caesar(cs, t), t, cv, None)
    c.restore()
    if shot.get("note", mode == "normal"):
        w = A.text_width("North is up. Not to scale.", 28, 1.8)
        c.new_path(); rrect(c, 1884 - w - 14, 1020, w + 28, 42, 8); src(c, "ink", .5); c.fill()
        text(c, "North is up. Not to scale.", 1884, 1051, 28, "cream", None, anchor="r")
    vignette(cv, .2)


def _token_xy(tk, t):
    pos = lambda k: strip_xy(k["a"], k.get("side", 0)) if "a" in k else (k["x"], k["y"])
    x, y = pos(tk)
    a, s = tk.get("a"), tk.get("s", .42)
    for k in tk.get("keys", ()):
        u = ease(seg(t, k["at"], k["at"] + k.get("dur", 1.1)))
        if u <= 0:
            break
        if "a" in k and a is not None:       # slide along the strip, never across a wall
            a = a + (k["a"] - a) * u
            x, y = strip_xy(a, k.get("side", 0))
        else:
            x1, y1 = pos(k)
            x, y = x + (x1 - x) * u, y + (y1 - y) * u
            a = k.get("a", a) if u >= 1 else None
    return x, y, s


def _map_arrow(c, el, t):
    """Arrow along a named route or "pts". keys: [{"at", "u"}] lets it stall (u < 1), push back or retreat (u = 0)."""
    at = el.get("at", -99)
    if t < at:
        return
    a = 1 - clamp((t - el.get("until", NEVER)) / .5)
    u = ease(seg(t, at, at + el.get("dur", .9))) * el.get("u", 1)
    for k in el.get("keys", ()):
        u += (k["u"] - u) * ease(seg(t, k["at"], k["at"] + k.get("dur", .8)))
    if u <= .05 or a <= 0:
        return
    pts = PATHS[el["path"]] if "path" in el else [tuple(q) for q in el["pts"]]
    w = el.get("w", 42) * min(1, .25 + u * 1.5)
    nudge = (1 + .03 * math.sin((t - at) * 5)) if u > .9 else 1
    c.push_group(); arrow(c, pts, el.get("color", "green"), w * nudge, 7 * min(1, .25 + u * 1.5), t=max(u, .12)); c.pop_group_to_source(); c.paint_with_alpha(a)


# ------------------------------------------------------------------ entry point
TEMPLATES = {"map": draw_map, "stage": draw_stage, "closeup": draw_closeup, "split": draw_split, "wall": draw_wall}


def draw_shot(cv, shot, t, dur):
    TEMPLATES[shot["type"]](cv, shot, t, dur)
    overlays(cv, shot, t)
