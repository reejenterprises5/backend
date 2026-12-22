#!/usr/bin/env python3
"""Ep17 in 3D (Blender / Cycles): the asset library. anim3d.py animates and renders the shots.

Positions on screen are given in 1080x1920 pixels: view.at(px, py, y) gives the world
point seen at that pixel, y units behind the subject plane (negative = nearer).
World axes: +X right, +Y away from the viewer, +Z up. 1 unit is about 267 px at y = 0.
"""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector

W, H = 1080, 1920
ACCENT = "#FF7A1A"
STAR_PX = (830, 510)               # the orange star's spot in every shot
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"


# ---------------------------------------------------------------- helpers
def lin(hexcol):
    """#RRGGBB -> linear RGB."""
    c = np.array([int(hexcol[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return tuple(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4))


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def material(name, color, rough=.5, emit=0, bump=0, bump_scale=30, attr=None, **sockets):
    """Principled material. attr = name of a point colour attribute multiplied into the colour."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    rgb = (*lin(color), 1)
    p.inputs["Base Color"].default_value = rgb
    p.inputs["Roughness"].default_value = rough
    p.inputs["Emission Color"].default_value = rgb
    p.inputs["Emission Strength"].default_value = emit
    for k, v in sockets.items():
        p.inputs[k.replace("_", " ")].default_value = v
    if attr:
        a = nt.nodes.new("ShaderNodeAttribute"); a.attribute_name = attr
        nt.links.new(a.outputs["Color"], p.inputs["Base Color"])
        nt.links.new(a.outputs["Color"], p.inputs["Emission Color"])
    if bump:
        co = nt.nodes.new("ShaderNodeTexCoord")
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = bump_scale
        n.inputs["Detail"].default_value = 5
        b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = .05
        nt.links.new(co.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs[0], b.inputs["Height"])
        nt.links.new(b.outputs["Normal"], p.inputs["Normal"])
    return m


def light_material(name, color, strength, soft=0):
    """See-through light (adds to what is behind). Fades by the point attribute 'fade';
    soft > 0 also fades towards the silhouette, so beams have soft edges."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    N = nt.nodes.new
    out, add = N("ShaderNodeOutputMaterial"), N("ShaderNodeAddShader")
    em, tr, at = N("ShaderNodeEmission"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeAttribute")
    at.attribute_name = "fade"
    em.inputs["Color"].default_value = (*lin(color), 1)
    mul = N("ShaderNodeMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = strength
    nt.links.new(at.outputs["Fac"], mul.inputs[0])
    last = mul
    if soft:
        lw = N("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = .5
        inv = N("ShaderNodeMath"); inv.operation = "SUBTRACT"; inv.inputs[0].default_value = 1
        pw = N("ShaderNodeMath"); pw.operation = "POWER"; pw.inputs[1].default_value = soft
        mix = N("ShaderNodeMath"); mix.operation = "MULTIPLY"
        nt.links.new(lw.outputs["Facing"], inv.inputs[1]); nt.links.new(inv.outputs[0], pw.inputs[0])
        nt.links.new(pw.outputs[0], mix.inputs[0]); nt.links.new(mul.outputs[0], mix.inputs[1])
        last = mix
    nt.links.new(last.outputs[0], em.inputs["Strength"])
    nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(tr.outputs[0], add.inputs[1])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    return m


def picture_material(name, rgb, strength=1.0, additive=True):
    """Emissive material from a float RGB array (rows top to bottom)."""
    h, w, _ = rgb.shape
    img = bpy.data.images.new(name, w, h, float_buffer=True)
    img.colorspace_settings.name = "Linear Rec.709"
    buf = np.ones((h, w, 4), np.float32); buf[..., :3] = rgb[::-1]
    img.pixels.foreach_set(buf.ravel())
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new
    out, em, tx = N("ShaderNodeOutputMaterial"), N("ShaderNodeEmission"), N("ShaderNodeTexImage")
    tx.image = img; em.inputs["Strength"].default_value = strength
    nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    if additive:
        add, tr = N("ShaderNodeAddShader"), N("ShaderNodeBsdfTransparent")
        nt.links.new(em.outputs[0], add.inputs[0]); nt.links.new(tr.outputs[0], add.inputs[1])
        nt.links.new(add.outputs[0], out.inputs["Surface"])
    else:
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


def link(ob, parent=None, mat=None):
    if ob.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(ob)
    if parent: ob.parent = parent
    if mat: ob.data.materials.append(mat)
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.location = loc
    return link(e, parent)


def grid(name, V, mat, parent=None, wrap=True, attrs=None):
    """Smooth mesh from a (rows, cols, 3) array; wrap joins the last column to the first."""
    r, c, _ = V.shape
    i = np.arange(r * c).reshape(r, c)
    j = np.roll(i, -1, 1) if wrap else i[:, 1:]
    i = i if wrap else i[:, :-1]
    F = np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new(name)
    me.vertices.add(r * c); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.astype(np.int32).ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool))
    for k, v in (attrs or {}).items():
        v = np.asarray(v, np.float32)
        if v.ndim == 3:
            a = me.attributes.new(k, "FLOAT_COLOR", "POINT")
            a.data.foreach_set("color", np.concatenate([v, np.ones((r, c, 1), np.float32)], -1).ravel())
        else:
            a = me.attributes.new(k, "FLOAT", "POINT"); a.data.foreach_set("value", v.ravel())
    return link(bpy.data.objects.new(name, me), parent, mat)


def lathe(name, profile, mat, parent=None, n=96, ribs=0, rib_depth=0, squash=1, round_=0):
    """Revolve (radius, z) points around Z. ribs = grooves around the side; squash scales Y."""
    p = np.array(profile, float)
    for _ in range(round_):          # Chaikin corner cutting = soft, moulded edges
        q = np.stack([.75 * p[:-1] + .25 * p[1:], .25 * p[:-1] + .75 * p[1:]], 1).reshape(-1, 2)
        p = np.vstack([p[:1], q, p[-1:]])
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    r = p[:, :1] * (1 + rib_depth * np.cos(a * ribs)[None])
    V = np.stack([r * np.cos(a), r * np.sin(a) * squash, np.repeat(p[:, 1:], n, 1)], -1)
    return grid(name, V, mat, parent)


def ball(name, loc, r, mat, parent=None, rot=None, n=32):
    """Ellipsoid; r = number or (rx, ry, rz)."""
    a = np.linspace(-math.pi / 2, math.pi / 2, n)
    ob = lathe(name, np.stack([np.cos(a), np.sin(a)], 1), mat, parent, n=n * 2)
    ob.location = loc; ob.scale = (r,) * 3 if np.isscalar(r) else r
    if rot: ob.rotation_euler = rot
    return ob


def tube(name, pts, radii, mat, parent=None, **kw):
    """Round-ended tube through pts (smooth). puffs = number of padded-jacket bulges."""
    return grid(name, tube_verts(pts, radii, **kw), mat, parent)


def reshape(ob, V):
    """Give a grid() object new vertex positions (same topology)."""
    ob.data.vertices.foreach_set("co", V.astype(np.float32).ravel()); ob.data.update()


def tube_verts(pts, radii, n=24, steps=14, puffs=0):
    P, R = np.array(pts, float), np.array(radii, float)
    t = np.linspace(0, len(P) - 1, steps * (len(P) - 1) + 1)
    ext = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    i = np.minimum(t.astype(int), len(P) - 2); u = (t - i)[:, None]
    a, b, c, d = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
    C = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3)
    r = np.interp(t, range(len(R)), R)
    if puffs: r = r * (.86 + .16 * np.abs(np.sin(np.linspace(0, math.pi * puffs, len(t)))) ** .6)
    T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
    q = np.linspace(0, math.pi / 2, 8)[:-1]       # hemispherical ends
    C = np.vstack([C[0] - T[0] * (r[0] * np.cos(q))[:, None], C, C[-1] + T[-1] * (r[-1] * np.cos(q[::-1]))[:, None]])
    r = np.concatenate([r[0] * np.sin(q), r, r[-1] * np.sin(q[::-1])])
    T = np.vstack([np.repeat(T[:1], 7, 0), T, np.repeat(T[-1:], 7, 0)])
    n0 = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); V = []
    ang = np.linspace(0, 2 * math.pi, n, endpoint=False)[:, None]
    for c, rr, tt in zip(C, r, T):
        n0 = n0 - tt * n0.dot(tt); n0 /= np.linalg.norm(n0)
        V.append(c + rr * (np.cos(ang) * n0 + np.sin(ang) * np.cross(tt, n0)))
    return np.array(V)


def box(name, size, loc, mat, parent=None, bevel=.1, rot=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.object; ob.name = name
    ob.data.transform(Matrix.Diagonal((*size, 1)))
    b = ob.modifiers.new("bevel", "BEVEL"); b.width = bevel; b.segments = 6
    ob.data.polygons.foreach_set("use_smooth", [True] * 6)
    ob.location = loc
    if rot: ob.rotation_euler = rot
    if parent: ob.parent = parent
    ob.data.materials.append(mat)
    return ob


def aim(ob, direction, axis="-Y", up="Z"):
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector(direction).to_track_quat(axis, up)


def no_light(ob):
    """Seen by the camera only (does not light, shade or reflect in anything)."""
    ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False
    return ob


# ---------------------------------------------------------------- stage
class View:
    """Level camera, `dist` in front of y = 0. `horizon` = pixel row of its eye level."""
    def __init__(self, dist=10, eye=0, horizon=960, lens=50):
        self.d, self.eye, self.hz, self.k = dist, eye, horizon, 36 / lens
        c = bpy.data.cameras.new("cam"); ob = link(bpy.data.objects.new("cam", c))
        c.sensor_fit, c.sensor_height, c.lens = "VERTICAL", 36, lens
        c.shift_y = (horizon - 960) / H
        c.clip_end = 500
        ob.location, ob.rotation_euler = (0, -dist, eye), (math.pi / 2, 0, 0)
        bpy.context.scene.camera = ob
        self.ob = ob

    def unit(self, y=0):
        """Pixels per world unit at depth y."""
        return H / ((self.d + y) * self.k)

    def at(self, px, py, y=0):
        u = self.unit(y)
        return Vector(((px - W / 2) / u, y, self.eye - (py - self.hz) / u))


def stage(res, samples, ambient="#8FA8D8", ambient_strength=.05):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.render.resolution_x, s.render.resolution_y = res
    c = s.cycles
    c.samples, c.use_denoising, c.use_adaptive_sampling = samples, True, True
    c.adaptive_threshold = .02
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transparent_max_bounces = 4, 2, 2, 16
    c.caustics_reflective = c.caustics_refractive = False
    s.render.use_persistent_data = True
    s.view_settings.view_transform = "Khronos PBR Neutral"
    w = s.world = bpy.data.worlds.new("space"); w.use_nodes = True
    # ambient fill lights the objects, but the sky itself stays pure black
    nt = w.node_tree; bg = nt.nodes["Background"]
    bg.inputs["Color"].default_value = (*lin(ambient), 1)
    lp, m = nt.nodes.new("ShaderNodeLightPath"), nt.nodes.new("ShaderNodeMath")
    m.operation = "MULTIPLY_ADD"; m.inputs[1].default_value = -ambient_strength; m.inputs[2].default_value = ambient_strength
    nt.links.new(lp.outputs["Is Camera Ray"], m.inputs[0]); nt.links.new(m.outputs[0], bg.inputs["Strength"])
    return s


def set_ambient(k):
    m = next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == "MATH")
    m.inputs[1].default_value, m.inputs[2].default_value = -k, k


def sun(direction, energy, color="#FFFFFF", angle=3, only=None):
    """direction = the way the light travels. only = objects it lights (light linking)."""
    l = bpy.data.lights.new("sun", "SUN"); l.energy, l.color, l.angle = energy, lin(color), math.radians(angle)
    ob = link(bpy.data.objects.new("sun", l)); aim(ob, direction, "-Z", "Y")
    if only: light_only(ob, only)
    return ob


def light_only(lamp, objects):
    """Light linking: the lamp lights (and is shadowed by) only these objects and their parts."""
    col = bpy.data.collections.new("lit")
    for o in objects:
        for x in (o, *o.children_recursive): col.objects.link(x)
    lamp.light_linking.receiver_collection = lamp.light_linking.blocker_collection = col


def area(loc, target, energy, size=3, color="#FFFFFF", only=None):
    l = bpy.data.lights.new("area", "AREA"); l.energy, l.size, l.color, l.shape = energy, size, lin(color), "DISK"
    ob = link(bpy.data.objects.new("area", l)); ob.location = loc
    ob.visible_camera = False
    if only: light_only(ob, only)
    aim(ob, Vector(target) - Vector(loc), "-Z", "Y")
    return ob


# ---------------------------------------------------------------- assets
def star_radius(ang, size=1, inner=.48, soft=.13):
    """Outline of a rounded five-pointed star (radius at each angle, one point up)."""
    n = 720; a = np.arange(n) * 2 * math.pi / n
    k = np.abs((a / (2 * math.pi / 5)) % 1 - .5) * 2      # 1 at a tip, 0 in a notch
    f = math.pi / 5
    tip, notch = np.array([1, 0]), inner * np.array([math.cos(f), math.sin(f)])
    th = (1 - k) * f; e = notch - tip                     # straight edge tip -> notch
    r = (tip[0] * e[1] - tip[1] * e[0]) / (np.cos(th) * e[1] - np.sin(th) * e[0])
    w = np.exp(-.5 * (np.minimum(a, 2 * math.pi - a) / soft) ** 2); w /= w.sum()
    r = np.real(np.fft.ifft(np.fft.fft(r) * np.fft.fft(w)))
    return np.interp((np.asarray(ang) - math.pi / 2) % (2 * math.pi), a, r, period=2 * math.pi) * size / r.max()


def orange_star(loc, size=.3, glow=1.0):
    """The hero: a puffy glowing star. Animate .location/.scale; glow via the material."""
    a = np.linspace(0, 2 * math.pi, 160, endpoint=False); p = np.linspace(-math.pi / 2, math.pi / 2, 40)[:, None]
    r = star_radius(a, size)[None]
    V = np.stack([r * np.cos(p) * np.cos(a), .42 * size * np.sin(p) * np.ones_like(r), r * np.cos(p) * np.sin(a)], -1)
    ob = grid("star", V, material("star", ACCENT, .35, emit=.62 * glow, Coat_Weight=.3))
    ob.location = loc; ob.rotation_euler = (math.radians(-8), 0, math.radians(-14))
    sun((.5, .7, -.6), 1.7, "#FFE9D2", 8, only=[ob])     # own light: looks the same in every shot
    return no_light(ob)


def craters(points, centres, radii, depth=.16):
    """Soft toy-like craters. Returns (height, floor 0-1) at each point."""
    h, floor = np.zeros(points.shape[:-1]), np.zeros(points.shape[:-1])
    for c, r in zip(centres, radii):
        x = np.linalg.norm(points - c, axis=-1) / r
        bowl = 1 - smooth(.45, 1, x)
        h += r * depth * (.38 * np.exp(-((x - 1.02) / .2) ** 2) - bowl)
        floor = np.maximum(floor, bowl)
    return h, floor


def waves(points, rng, freq, n=24):
    """Smooth random pattern, about -1..1."""
    k = rng.normal(size=(n, points.shape[-1])); k *= freq * rng.uniform(.5, 1.5, (n, 1)) / np.linalg.norm(k, axis=1)[:, None]
    return np.sin(points @ k.T + rng.uniform(0, 7, n)).sum(-1) / math.sqrt(n)


def moon(loc, radius, seed=5, emit=0, relief=1.0, detail=560, tint="#FFFFFF"):
    """Cratered Moon. Rotate the object to turn it."""
    rng = np.random.default_rng(seed)
    a = np.linspace(0, 2 * math.pi, detail, endpoint=False); p = np.linspace(-math.pi / 2, math.pi / 2, detail // 2)[:, None]
    D = np.stack([np.cos(p) * np.cos(a), np.cos(p) * np.sin(a), np.sin(p) * np.ones_like(a)[None]], -1)
    n = 190
    c = rng.normal(size=(n, 3)); c /= np.linalg.norm(c, axis=1)[:, None]
    rad = np.clip(.045 * rng.uniform(.02, 1, n) ** -.55, .045, .30)
    h, floor = craters(D, c, rad)
    sea = smooth(.1, .9, waves(D, rng, 2.2))
    shade = .80 - .30 * sea - .16 * floor + .05 * waves(D, rng, 14) + np.clip(h, 0, 1) * 3
    col = np.clip(shade, .12, .95)[..., None] * np.array(lin(tint))
    m = material("moon", "#FFFFFF", .95, emit=emit, attr="col", bump=.25, bump_scale=14)
    ob = grid("moon", D * (1 + h * relief)[..., None], m, attrs={"col": col})
    ob.location, ob.scale = loc, (radius,) * 3
    return ob


def lunar_ground(z=0, curve=55, seed=3, keep_flat=(0, 0, 1.2), shade=.42, near=-8.5, far=32, wide=16, spots=150, rocks=26):
    """Cratered ground, falling away with radius `curve` (small = little asteroid)."""
    rng = np.random.default_rng(seed)
    gx = np.linspace(-1, 1, 620); gx = wide * np.sign(gx) * np.abs(gx) ** 1.4
    gy = near + (far - near) * np.linspace(0, 1, 620) ** 1.7
    X, Y = np.meshgrid(gx, gy); P = np.stack([X, Y], -1)
    c = np.stack([rng.uniform(-9, 9, spots), near + (far - near) * rng.uniform(0, 1, spots) ** 1.5], 1)
    r = np.clip(.17 * rng.uniform(.01, 1, spots) ** -.55, .17, 1.2)
    fx, fy, fr = keep_flat
    ok = np.linalg.norm(c - [fx, fy], axis=1) > r + fr
    h, floor = craters(P, c[ok], r[ok], .2)
    roll = .10 * waves(P, rng, .8) + .025 * waves(P, rng, 3)
    h = (h + roll) * smooth(fr * .5, fr * 1.6, np.hypot(X - fx, Y - fy)) - (X**2 + np.maximum(Y, 0) ** 2) / (2 * curve)
    tone = np.clip(shade * (1 - .25 * floor + .08 * waves(P, rng, 2.5) + .05 * waves(P, rng, 9)), .03, 1)
    col = tone[..., None] * np.array([1, .985, .96])
    grid("ground", np.stack([X, Y, h + z], -1), material("regolith", "#FFFFFF", 1, attr="col", bump=.35, bump_scale=5),
         wrap=False, attrs={"col": col})
    m = material("rock", "#8E8B86", .95, bump=.5, bump_scale=6)
    for _ in range(rocks):
        x, y = rng.uniform(-5, 5), near + 3 + 12 * rng.uniform() ** 1.3
        if math.hypot(x - fx, y - fy) < fr + .7: continue
        i, j = np.abs(gx - x).argmin(), np.abs(gy - y).argmin(); s = rng.uniform(.04, .13)
        a, q = np.linspace(0, 2 * math.pi, 40, endpoint=False), np.linspace(-math.pi / 2, math.pi / 2, 20)[:, None]
        D = np.stack([np.cos(q) * np.cos(a), np.cos(q) * np.sin(a), np.sin(q) * np.ones_like(a)[None]], -1)
        o = grid("rock", D * (s * (1 + .16 * waves(D, rng, 2.6)))[..., None] * [1.4, 1, .75], m)
        o.location, o.rotation_euler = (x, y, h[j, i] + z + s * .2), (0, 0, rng.uniform(0, 6))
    return lambda x, y: float(h[np.abs(gy - y).argmin(), np.abs(gx - x).argmin()] + z)     # height at a spot


class Kid:
    """The beanie kid with a simple rig. pose(**p) sets everything at once; all fields are numbers or
    (x, y, z) hands, so poses can be blended (see REST for the fields and neutral values):
      turn / lean / tilt  body turn (+ = screen right), forward lean, sideways lean, degrees
      up / side / roll    head up, head turn, head tilt, degrees
      L, R                hand position in body units: x outwards, y forward (-), z up. L = screen right
      blink 0-1, smile 0-1 (0 = small round "oh" mouth), point_L / point_R 0-1 (index finger)
      hop (up), squash (0 = none, + = flatter and wider), breathe (-1..1)"""
    REST = dict(turn=0, lean=0, tilt=0, up=0, side=0, roll=0, L=(.60, -.14, .02), R=(.60, -.14, .02), blink=0, smile=1,
                point_L=0, point_R=0, hop=0, squash=0, breathe=0)
    SHOULDER = Vector((.27, -.01, .45))

    def __init__(self, loc, height=2.4, hat_color="#C4183C"):
        self.loc, self.k = Vector(loc), height / 2.4
        root = self.root = empty("kid", loc)
        body = self.body = empty("kid_body", (0, 0, .5), root)
        head = self.head = empty("kid_head", (0, -.02, .56), body)
        skin = material("skin", "#F4C3A0", .45, Subsurface_Weight=.12, Subsurface_Scale=.08)
        coat = material("coat", "#2F74C0", .55, Sheen_Weight=.25)
        trim = material("trim", "#F4EFE4", .8, bump=.25, bump_scale=60)
        wool = material("wool", hat_color, .85, bump=.35, bump_scale=70, Sheen_Weight=.15)
        navy, boot = material("navy", "#26324F", .7), material("boot", "#4A3B3B", .5)
        dark, white = material("eye", "#15120F", .12, Coat_Weight=1), material("glint", "#FFFFFF", .3, emit=1)
        blush, lip = material("blush", "#EC8A98", .6), material("lip", "#7E2B34", .5)

        for s in (-1, 1):                                                    # legs and boots
            tube("leg", [(s * .19, 0, .52), (s * .2, 0, .16)], [.175, .15], navy, root)
            ball("boot", (s * .21, -.07, .10), (.17, .245, .125), boot, root)
            ball("sole", (s * .21, -.07, .035), (.168, .243, .05), trim, root, n=16)
        z = np.linspace(0, 1, 60)                                            # padded jacket
        prof = np.interp(z, [0, .06, .3, .7, .92, 1], [.02, .36, .43, .37, .25, .02]) * (.9 + .11 * np.abs(np.sin(z * math.pi * 4)) ** .5)
        lathe("jacket", np.stack([prof, -.1 + z * .74], 1), coat, body, squash=.86)
        a = np.linspace(0, 2 * math.pi, 9)
        tube("scarf", [(.27 * math.cos(t), .25 * math.sin(t) - .01, .575) for t in a], [.105] * 9, trim, body)
        self.scarf = empty("scarf_joint", (.13, -.25, .56), body)
        tube("scarf_end", [(0, 0, 0), (.04, -.13, -.14), (.04, -.155, -.32)], [.085, .09, .1], trim, self.scarf)

        self.arms = {}
        for side, s in (("L", 1), ("R", -1)):
            arm = tube("arm", [(s * .26, 0, .46), (s * .5, 0, .2), (s * .6, -.1, 0)], [.145, .14, .125], coat, body, puffs=4)
            hand = empty("hand_" + side, parent=body)
            ball("cuff", (0, 0, -.045), (.135, .135, .06), trim, hand)
            ball("mitten", (0, 0, .09), (.125, .10, .155), trim, hand)
            ball("thumb", (-s * .115, -.02, .05), (.05, .05, .085), trim, hand, rot=(0, -s * .6, 0))
            finger = ball("finger", (s * .03, 0, .20), (.05, .05, .13), trim, hand)
            self.arms[side] = (arm, hand, finger, s)

        c = Vector((0, 0, .46)); R = Vector((.60, .54, .53))                  # head
        ball("skull", c, R, skin, head, n=48)
        def on(az, el, out=0):
            az, el = math.radians(az), math.radians(el)
            d = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
            return c + Vector((d.x * R.x, d.y * R.y, d.z * R.z)) + d * out, d
        def stick(name, az, el, r, mat, out=0):
            p, d = on(az, el, out); o = ball(name, p, r, mat, head); aim(o, d); return o
        self.eyes, self.glints = [], []
        for s in (-1, 1):
            self.eyes.append(stick("eye", s * 22, -3, (.066, .035, .092), dark))
            self.glints.append(stick("glint", s * 22 + 3, 1.5, (.02, .012, .024), white, .032))
            stick("cheek", s * 38, -20, (.10, .012, .065), blush, -.002)
            tube("brow", [on(s * x, e, .01)[0] for x, e in ((15, 15.5), (22, 17), (29, 14))], [.018, .022, .016], boot, head, n=12)
        stick("nose", 0, -11, (.055, .055, .048), skin, .012)
        self.oh = stick("mouth_oh", 0, -29, (.05, .018, .062), lip)
        self.grin = empty("grin", on(0, -26)[0], head)
        g = tube("mouth_smile", [on(x, e, .004)[0] - self.grin.location for x, e in ((-14, -23), (-6, -28), (6, -28), (14, -23))], [.017] * 4, lip, self.grin, n=12)

        hat = self.hat = empty("beanie", (0, .02, .655), head)
        q = np.linspace(0, math.pi / 2, 30)
        lathe("beanie_top", np.stack([.625 * np.cos(q) ** .9, .60 * np.sin(q)], 1), wool, hat, n=360, ribs=36, rib_depth=.012, squash=.92)
        t = np.linspace(0, 2 * math.pi, 28)
        lathe("beanie_brim", np.stack([.62 + .062 * np.cos(t), .03 + .125 * np.sin(t)], 1), wool, hat, n=360, ribs=44, rib_depth=.017, squash=.92)
        rng = np.random.default_rng(1); u = np.linspace(0, 2 * math.pi, 120, endpoint=False); v = np.linspace(-math.pi / 2, math.pi / 2, 60)[:, None]
        D = np.stack([np.cos(v) * np.cos(u), np.cos(v) * np.sin(u), np.sin(v) * np.ones_like(u)[None]], -1)
        self.pom = grid("pompom", D * (.165 * (1 + .07 * waves(D, rng, 16)))[..., None], wool, hat)
        self.pose()

    def pose(self, **kw):
        p = {**self.REST, **kw}; rad = math.radians
        sq, br = p["squash"], p["breathe"]
        self.root.location = self.loc + Vector((0, 0, p["hop"]))
        self.root.scale = (self.k * (1 + .5 * sq), self.k * (1 + .5 * sq), self.k * (1 - sq))
        self.root.rotation_euler = (0, 0, rad(p["turn"]))
        self.body.rotation_euler = (rad(p["lean"]), rad(p["tilt"]), 0)
        self.body.scale = (1 + .010 * br, 1 + .016 * br, 1 + .008 * br)
        self.head.rotation_euler = (rad(-p["up"]), rad(p["roll"]), rad(p["side"]))
        self.scarf.rotation_euler = (rad(-2 + 3 * br), rad(-p["tilt"] * 1.5), 0)
        self.hat.rotation_euler = (rad(-9), 0, 0)
        self.pom.location = (.02 * math.sin(rad(p["roll"] * 4)), 0, .69 - .10 * sq)
        for e, g in zip(self.eyes, self.glints):
            e.scale = (.066, .035 * (1 - .3 * p["blink"]), .092 * (1 - .9 * p["blink"]))
            g.scale = tuple(np.array((.02, .012, .024)) * (0.001 + max(0, 1 - 1.6 * p["blink"])))
        s = p["smile"]
        self.grin.scale = (max(.001, 2 * s - 1),) * 3          # one mouth at a time
        self.oh.scale = tuple(np.array((.05, .018, .062)) * max(.001, 1 - 2 * s))
        self.state = [round(float(x), 4) for h in "LR" for x in p[h]]
        for side, (arm, hand, finger, sx) in self.arms.items():
            S = Vector((sx * self.SHOULDER.x, self.SHOULDER.y, self.SHOULDER.z))
            H = Vector((sx * p[side][0], p[side][1], p[side][2]))
            d = H - S; L = max(d.length, .05); half = max(.31, L / 2 * 1.02)   # two equal bones, slight stretch
            hint = Vector((sx * .7, .25, -.6)); hint -= d * hint.dot(d) / d.dot(d); hint.normalize()
            el = S + d / 2 + hint * math.sqrt(max(0, half**2 - (L / 2) ** 2))
            reshape(arm, tube_verts([S, el, H], [.145, .14, .125], puffs=4))
            f = (H - el).normalized()
            hand.location = H + f * .1; aim(hand, f, "Z", "Y")
            k = p["point_" + side]; finger.scale = (.05, .05, .02 + .12 * k)


def photo_camera(loc, look_at, scale=1.0, opening=.45):
    """Chunky toy camera; the lens points at look_at. Returns root, blades and the lens front point.
    Shutter: set_shutter(blades, 0..1)."""
    root = empty("camera", loc); root.scale = (scale,) * 3
    aim(root, Vector(look_at) - Vector(loc))
    glow = material("glowdisc", "#FFFFFF", 1, emit=1.6)
    body, cream = material("body", "#2C7F94", .42, Coat_Weight=.35), material("cream", "#F1EADC", .38, Coat_Weight=.4)
    black, steel = material("black", "#23262C", .38, Coat_Weight=.3), material("steel", "#C9CED6", .28, Metallic=.85)
    box("body", (2.22, .82, 1.42), (0, 0, 0), body, root, .2)
    box("top", (2.32, .92, .42), (0, 0, .56), cream, root, .18)
    box("base", (2.32, .92, .16), (0, 0, -.68), cream, root, .07)
    box("hump", (.86, .84, .46), (0, .0, .90), cream, root, .16)
    box("window", (.52, .06, .22), (0, -.42, .93), black, root, .025)
    box("flash", (.36, .08, .2), (-.86, -.45, .56), material("flash", "#F7FBFF", .15, emit=.25), root, .03)
    z = lambda name, r, h, x, zz, m, ribs=0: setattr(lathe(name, [(0, h), (r * .9, h), (r, h * .8), (r, 0), (0, 0)], m, root, ribs=ribs, rib_depth=.03 if ribs else 0, n=144, round_=2), "location", (x, 0, zz))
    z("dial", .25, .2, .82, .76, steel, 24); z("button_base", .2, .1, -.84, .76, steel); z("button", .13, .19, -.84, .78, black)
    lens = empty("lens", (0, -.42, -.08), root); lens.rotation_euler = (math.pi / 2, 0, 0)   # +Z = forward
    lathe("mount", [(.60, 0), (.74, 0), (.74, .12), (.60, .12)], steel, lens, round_=2)
    lathe("barrel", [(.40, .05), (.66, .05), (.66, .50), (.40, .50)], black, lens, round_=2)
    lathe("focus", [(.60, .16), (.70, .16), (.70, .40), (.60, .40)], black, lens, n=288, ribs=48, rib_depth=.022, round_=2)
    lathe("front", [(.47, .20), (.53, .62), (.56, .78), (.64, .78), (.66, .70), (.66, .48), (.55, .48)], cream, lens, round_=2)
    lathe("inner", [(.54, .66), (.50, .52), (.50, .44), (.46, .44), (.46, .2), (0, .2)], material("inner", "#0C0E12", .5), lens)
    lathe("sensor_glow", [(0, .215), (.40, .215)], glow, lens)
    blade_m = [material("blade%d" % i, c, .38, Metallic=.35) for i, c in enumerate(("#596271", "#6D7788"))]
    blades = []
    for k in range(7):                       # each blade = a disc segment sliding in and out
        hinge = empty("hinge", (0, 0, .30), lens); hinge.rotation_euler = (0, 0, k * 2 * math.pi / 7)
        a = np.linspace(0, math.pi, 40); top = np.stack([.44 * np.cos(a), .44 * np.sin(a)], 1)
        V = np.stack([np.c_[top * [1, 0], a * 0], np.c_[top, a * 0], np.c_[top, a * 0 - .012]])
        b = grid("blade", V, blade_m[k % 2], hinge, wrap=False); b.rotation_euler = (0, math.radians(7), 0)
        b.data.polygons.foreach_set("use_smooth", [False] * len(b.data.polygons)); blades.append(b)
    set_shutter(blades, opening)
    # front glass: clear with a soft reflection (no slow real refraction)
    g = bpy.data.materials.new("glass"); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear(); N = nt.nodes.new
    out, mix, tr, gl, lw = N("ShaderNodeOutputMaterial"), N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent"), N("ShaderNodeBsdfGlossy"), N("ShaderNodeLayerWeight")
    tr.inputs["Color"].default_value = (.80, .90, 1, 1); gl.inputs["Roughness"].default_value = .08; lw.inputs["Blend"].default_value = .12
    nt.links.new(lw.outputs["Fresnel"], mix.inputs["Fac"]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(gl.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs["Surface"])
    q = np.linspace(0, 1, 24)
    glass = lathe("glass", np.stack([.52 * q, .60 + .11 * (1 - q**2)], 1), g, lens); glass.visible_shadow = False
    bpy.context.view_layer.update()
    return {"root": root, "blades": blades, "lens": lens, "glow": glow.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"], "front": lens.matrix_world @ Vector((0, 0, .74)), "mouth": .5 * scale,
            "foot": root.matrix_world @ Vector((0, 0, -.76))}


def set_shutter(blades, opening):
    for b in blades: b.location = (0, .40 * opening - .012, 0)


def tripod(top, foot_z, spread=.75, scale=1.0):
    black, cream = material("legs", "#2B2F37", .4, Coat_Weight=.3), material("feet", "#F1EADC", .5)
    top = Vector(top)
    ball("head", top + Vector((0, 0, -.08)), .2 * scale, black)
    for a in (200, 340, 90):
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0)) * spread
        end = Vector((top.x + d.x, top.y + d.y, foot_z)); mid = top.lerp(end, .52)
        tube("leg", [top + d * .12 + Vector((0, 0, -.12)), mid], [.095 * scale] * 2, black)
        tube("leg_low", [mid, end], [.062 * scale] * 2, cream)
        ball("foot", end, .1 * scale, black)


def light_beam(a, ra, b, rb, color="#FFFFFF", strength=.5, soft=1.6, fade=(1, 1), name="beam"):
    """Cone of light from a (radius ra) to b (radius rb); fade = brightness along the way."""
    a, b = Vector(a), Vector(b); L = (b - a).length; t = np.linspace(0, 1, 40)
    ob = lathe(name, np.stack([ra + (rb - ra) * t, t * L], 1), light_material(name, color, strength, soft), n=96)
    k = np.repeat(np.interp(t, np.linspace(0, 1, len(fade)), fade)[:, None], 96, 1).astype(np.float32)
    at = ob.data.attributes.new("fade", "FLOAT", "POINT"); at.data.foreach_set("value", k.ravel())
    ob.location = a; aim(ob, b - a, "Z", "Y")
    return no_light(ob)


def orion(loc, axis, scale=1.0, roll=45):
    """Small Orion-like capsule: cone, service module, engine, four solar wings. axis = nose direction."""
    root = empty("orion", loc); root.scale = (scale,) * 3; aim(root, axis, "Z", "Y")
    spin = empty("spin", parent=root); spin.rotation_euler = (0, 0, math.radians(roll))
    hull, grey = material("hull", "#E9ECF0", .4, Coat_Weight=.3), material("grey", "#8A919C", .35, Metallic=.6)
    dark, cell = material("dark", "#22262E", .4), material("cell", "#27468C", .5, Coat_Weight=.15)
    lamp = material("cabin", "#FFF1CF", .5, emit=1.6)
    lathe("cone", [(0, .74), (.17, .74), (.19, .68), (.47, .12), (.49, .04), (.42, 0), (0, 0)], hull, spin, round_=3)
    lathe("hatch", [(0, .80), (.11, .80), (.13, .76), (.13, .72)], grey, spin, round_=2)
    lathe("ring", [(.40, .02), (.455, .02), (.455, -.05), (.40, -.05)], dark, spin, round_=1)
    lathe("service", [(0, -.04), (.42, -.04), (.42, -.52), (.36, -.60), (0, -.60)], hull, spin, round_=2)
    lathe("band", [(.40, -.27), (.432, -.27), (.432, -.36), (.40, -.36)], grey, spin, round_=1)
    lathe("nozzle", [(.09, -.58), (.12, -.66), (.21, -.84), (.19, -.84), (.10, -.66)], grey, spin, round_=2)
    for k in range(4):
        h = empty("win_joint", (0, 0, .40), spin); h.rotation_euler = (0, 0, math.radians(45 + 90 * k))
        w = ball("cabin_window", (.345, 0, 0), (.022, .055, .07), lamp, h, rot=(0, math.radians(-26), 0), n=16)
        j = empty("wing_joint", (0, 0, -.42), spin); j.rotation_euler = (0, math.radians(8), math.radians(90 * k))
        tube("strut", [(.38, 0, 0), (.62, 0, 0)], [.025, .025], grey, j, n=12)
        for i in range(3):
            x = .82 + i * .42
            box("frame", (.40, .035, .38), (x, 0, 0), grey, j, .015, rot=(math.radians(68), 0, 0))
            for sx in (-.095, .095):
                for sz in (-.09, .09):
                    box("cell", (.165, .05, .155), (0, 0, 0), cell, j, .01).matrix_local = \
                        Matrix.Translation((x, 0, 0)) @ Matrix.Rotation(math.radians(68), 4, "X") @ Matrix.Translation((sx, 0, sz))
    return root


def plane(name, loc, half, mat, parent=None):
    """Upright picture facing -Y (the viewer)."""
    x, z = half
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-x, 0, -z), (x, 0, -z), (x, 0, z), (-x, 0, z)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[i].uv = c
    ob = link(bpy.data.objects.new(name, me), parent=parent, mat=mat); ob.location = loc
    return no_light(ob)


def beam_strength(ob):
    """The value socket that dims a light_beam (for animation)."""
    return next(n for n in ob.data.materials[0].node_tree.nodes if n.type == "MATH" and n.operation == "MULTIPLY" and not n.inputs[1].is_linked).inputs[1]


def question_mark(loc, height=1.1):
    """Solid 3D question mark, soft white."""
    c = bpy.data.curves.new("qmark", "FONT"); c.body = "?"
    c.font = bpy.data.fonts.load(FONT)
    c.size, c.extrude, c.bevel_depth, c.bevel_resolution, c.align_x, c.align_y = height * 1.35, .11, .035, 4, "CENTER", "CENTER"
    c.materials.append(material("qmark", "#FFFFFF", .35, emit=.12, Coat_Weight=.4))
    ob = link(bpy.data.objects.new("qmark", c)); ob.location = loc; ob.rotation_euler = (math.pi / 2, 0, 0)
    return ob


def rounded_slab(name, w, h, depth, r, mat, parent=None):
    """Thin upright slab with round corners, facing -Y."""
    c = bpy.data.curves.new(name, "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"
    a = np.linspace(0, math.pi / 2, 10); P = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        P += [(sx * (w / 2 - r) + r * math.cos(t + k * math.pi / 2), sy * (h / 2 - r) + r * math.sin(t + k * math.pi / 2)) for t in a]
    sp = c.splines.new("POLY"); sp.points.add(len(P) - 1); sp.use_cyclic_u = True
    for q, (x, y) in zip(sp.points, P): q.co = (x, y, 0, 1)
    b = min(.02, depth * .3); c.extrude, c.bevel_depth, c.bevel_resolution, c.offset = depth / 2 - b, b, 3, -b
    ob = link(bpy.data.objects.new(name, c), parent, mat); ob.rotation_euler = (math.pi / 2, 0, 0)
    return ob


def photo_card(loc, picture, width=1.3):
    """Instant-photo print. picture = sRGB float array (square). Returns the root joint."""
    root = empty("card", loc)
    h = width * 1.2
    rounded_slab("card_paper", width, h, .05, .05, material("paper", "#F6F4EF", .5), root)
    half = width * .44
    lin_pic = np.where(picture <= .04045, picture / 12.92, ((picture + .055) / 1.055) ** 2.4)
    plane("card_picture", (0, -.035, h / 2 - width * .06 - half), (half, half), picture_material("card_picture", lin_pic, .95, additive=False), root)
    return root


def phone(loc, w=1.24, h=2.3):
    """Big toy phone, screen towards -Y. Returns root and the four screen corners (local)."""
    root = empty("phone", loc)
    rounded_slab("phone_body", w, h, .16, .17, material("phone_body", "#D9DEE6", .3, Metallic=.5), root)
    f = rounded_slab("phone_front", w - .05, h - .05, .10, .15, material("phone_front", "#0A0B0E", .2), root); f.location = (0, -.04, 0)
    a, b = w / 2 - .085, h / 2 - .085
    return root, [Vector((x, -.095, z)) for x, z in ((-a, b), (a, b), (a, -b), (-a, -b))]


def street_lamp(foot, height, reach):
    """Curved street lamp; reach = arm length to the right. Returns lamp point, bulb socket."""
    m = material("lamp_post", "#56657C", .4, Metallic=.3); x, y, z = foot
    tube("post", [(x, y, z), (x, y, z + height * .5), (x, y, z + height * .86), (x + reach * .35, y, z + height), (x + reach, y, z + height)], [.085, .07, .06, .055, .055], m)
    lathe("post_foot", [(0, .3), (.12, .3), (.16, .1), (.2, 0)], m, round_=2).location = foot
    top = Vector((x + reach, y, z + height))
    lathe("shade", [(0, .12), (.12, .12), (.2, .02), (.34, -.12), (.31, -.13), (0, -.05)], m, round_=2).location = top
    bulb = material("bulb", "#FFF6E0", .5, emit=0)
    ball("bulb", top + Vector((0, 0, -.13)), (.2, .2, .11), bulb)
    return top + Vector((0, 0, -.16)), bulb.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]


def street(z=0):
    """Night pavement, road edge and a few sleepy houses."""
    box("pavement", (30, 5.2, .5), (0, -.4, z - .25), material("pavement", "#59637A", .85, bump=.2, bump_scale=8), bevel=.06)
    box("road", (30, 14, .4), (0, -9.8, z - .46), material("road", "#2C3242", .9, bump=.25, bump_scale=12), bevel=.02)
    seam = material("seam", "#3A4254", .9)
    for i in range(-6, 7): box("seam", (.035, 5.0, .02), (i * 1.5 + .4, -.4, z + .001), seam, bevel=.005)
    rng = np.random.default_rng(4); lit = material("window", "#E6D9A0", .5, emit=.32); off = material("window_off", "#1E2840", .3)
    for i, (x, w, h) in enumerate(((-3.9, 2.1, 2.9), (-1.7, 1.9, 2.2), (.4, 2.0, 2.7), (2.6, 2.0, 2.0), (4.6, 1.9, 3.0))):
        wall = material("house%d" % i, ("#46557A", "#525A80", "#3F4F76", "#5A6187", "#4A587E")[i], .8)
        box("house", (w, 1.5, h), (x, 6, z + h / 2), wall, bevel=.12)
        for cx in (-.5, .1, .7)[:3]:
            for cz in np.arange(.7, h - .3, .75):
                box("window", (.3, .05, .38), (x + cx * w * .5 - .05, 5.24, z + cz), lit if rng.uniform() < .3 else off, bevel=.02)
