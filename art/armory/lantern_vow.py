"""Lantern Vow. Recut the Wayfarer scarf, yoke and sword shoulder on the native body."""

from pathlib import Path
from math import pi, sin, cos, exp, sqrt
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
import bpy, sys, json, os, runpy

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("vigil_portrait_v2") and not rig.get("lantern_vow_v1")
kit = [o for o in bpy.data.objects if o.type == "MESH" and o.get("asset_set") == "wayfarer"]
rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}


def piece(text):
    return next(o for o in kit if text in o.name)


mantle = piece("stormfold mantle")
acorn = piece("oak clasp and split knot")


def clamp(t):
    return min(1, max(0, t))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def g(x, c, w):
    return exp(-(((x - c) / w) ** 2))


def cat(pts, t):
    t = clamp(t) * (len(pts) - 1)
    i = min(len(pts) - 2, int(t))
    q = t - i
    a, b, c, d = [pts[max(0, min(len(pts) - 1, u))] for u in (i - 1, i, i + 1, i + 2)]
    return 0.5 * (
        2 * b + (c - a) * q + (2 * a - 5 * b + 4 * c - d) * q * q + (3 * b - a - 3 * c + d) * q**3
    )


def atlas(meshes):
    coords = []
    faces = []
    for o in meshes:
        start = len(coords)
        coords.extend(v.co.copy() for v in o.data.vertices)
        faces.extend([[start + i for i in p.vertices] for p in o.data.polygons])
    return BVHTree.FromPolygons(coords, faces)


def fit(tree, x, z, gap=0.002):
    hit = tree.ray_cast(V((x, -0.4, z)), V((0, 1, 0)), 0.4)[0]
    assert hit is not None, ("unseated", x, z, gap)
    return V((x, hit.y - gap, z))


def dye(o, material):
    idx = o.data.materials.find(material)
    if idx < 0:
        o.data.materials.append(bpy.data.materials[material])
        idx = len(o.data.materials) - 1
    return idx


def bind(o, rows):
    o.vertex_groups.clear()
    groups = {b: o.vertex_groups.new(name=b) for b in sorted({b for row in rows for b in row})}
    assert set(groups) <= rest.keys() and len(rows) == len(o.data.vertices)
    for i, row in enumerate(rows):
        assert len(row) <= 4 and abs(sum(row.values()) - 1) < 1e-5
        for b, w in row.items():
            groups[b].add([i], w, "REPLACE")
    o.data.update()


def update(o, fun, skin=None):
    for v in o.data.vertices:
        v.co = fun(v.co.copy(), v.index)
    if skin:
        bind(o, [skin(v.co) for v in o.data.vertices])
    o.data.update()


import struct, hashlib

orig = [o for o in bpy.data.objects if o.type == "MESH"]
slot_pairs = {(o.get("asset_set"), o.get("equip_slot")) for o in orig}


def signature(o, full=True):
    h = hashlib.sha256()
    m = o.data

    def digest(fmt, *q):
        h.update(struct.pack("<" + fmt, *q))

    for v in m.vertices:
        if full:
            digest("3f", *v.co)
        digest("I", len(v.groups))
        for group in v.groups:
            digest("If", group.group, group.weight)
    for f in m.polygons:
        digest("II", len(f.vertices), f.material_index)
        digest("I" * len(f.vertices), *f.vertices)
    for uv in m.uv_layers:
        for p in uv.data:
            digest("2f", *p.uv)
    for g in o.vertex_groups:
        h.update(g.name.encode())
    for s in m.materials:
        h.update((s.name if s else "").encode())
    if full:
        for a in m.color_attributes:
            for p in a.data:
                digest("4f", *p.color)
    return h.digest()


rigRest = {b.name: tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
assert len(rigRest) == 213
poses = sorted(a.name for a in bpy.data.actions)
assert len(poses) == 21


def curves():
    h = hashlib.sha256()
    for name in poses:
        a = bpy.data.actions[name]
        h.update(name.encode())
        for l in a.layers:
            for s in l.strips:
                for bag in s.channelbags:
                    for c in bag.fcurves:
                        h.update(c.data_path.encode())
                        h.update(struct.pack("<II", c.array_index, len(c.keyframe_points)))
                        for p in c.keyframe_points:
                            h.update(struct.pack("<6f", *p.co, *p.handle_left, *p.handle_right))
    return h.hexdigest()


actionHash = curves()
before_all = {o.name: signature(o) for o in orig}
vertex_counts = {o.name: len(o.data.vertices) for o in orig}
topology = {o.name: [tuple(f.vertices) for f in o.data.polygons] for o in kit}
materials = {o.name: tuple(o.data.materials) for o in orig}
oldAct = rig.animation_data.action
oldFrame = scene.frame_current

# The same 88 narrow gores now fall obliquely across the breast. A cloth
# roll carries the tension across the ridge into the diagonal compression
# crease. The underside and rear root remain tucked beneath the knot.
old = atlas([mantle])
profile = [
    (0, -0.013),
    (-0.008, -0.008),
    (0.009, 0.001),
    (0.024, 0.005),
    (0.04, 0.005),
    (0.056, 0.002),
    (0.119, 0.003),
    (0.212, 0.006),
    (0.324, 0.011),
    (0.411, 0.015),
    (0.459, 0.010),
    (0.48, 0.003),
    (0.495, -0.006),
    (0.506, -0.009),
    (0.518, -0.001),
    (0.56, 0.007),
    (0.68, 0.013),
    (0.786, 0.012),
    (0.862, 0.011),
    (0.933, 0.005),
    (0.98, 0.006),
    (1.0, 0),
    (0.986, -0.011),
    (0.65, -0.023),
    (0.25, -0.024),
]
assert len(mantle.data.vertices) == 88 * len(profile)


def drape(p, i):
    j, k = divmod(i, len(profile))
    t, r = profile[k]
    a = 2 * pi * (j / 88 - 0.5)
    x = sin(a)
    face = cos(a)
    front = smooth((face + 0.39) / 1.15)
    reach = smooth((face + 0.53) / 1.00)
    tension = 1 - 0.29 * g(x, 0.78, 0.31)
    top = 1.546 - 0.001 * front - 0.047 * front * x + 0.016 * x * x + 0.009 * g(x, -0.83, 0.18)
    hem = 1.47 - 0.051 * front - 0.069 * front * x + 0.021 * x * x + 0.008 * sin(a * 3 - 0.41)
    skew = 0.17 * sin(2.24 * a + 0.6) + 0.21 * x * front - 0.177 * front
    d = t + skew * t * (1 - t) * 1.45
    rip = (0.0062 * sin(5 * a - 1.91 * t) + 0.004 * sin(7 * a + 4.1 * t)) * (0.37 + 0.63 * front)
    crease = 0.009 * g(t, 0.74, 0.26) * g(x, -0.36, 0.42) - 0.016 * g(
        t + 0.43 * x, 0.45, 0.125
    ) * g(x, 0.68, 0.49)
    depth = r * tension + rip + crease
    rx = 0.175 - 0.058 * t + 0.0105 * front + depth
    ry = 0.100 - 0.034 * t + depth + front * (0.062 - 0.015 * t)
    q = V((x * rx, -face * ry - 0.006, hem + (top - hem) * d))
    back_lift = 0.024 * smooth((t - 0.42) / 0.59) * smooth((-face - 0.23) / 0.65)
    p.z += back_lift
    return p.lerp(q, reach)


update(mantle, drape)
surface = atlas([mantle])


def collar(p, i):
    x, y, z = p
    edge = smooth((z - 1.475) / 0.066)
    back = smooth((y + 0.046) / 0.1)
    side = smooth((abs(x) - 0.03) / 0.046)
    roll = (0.28 + 0.72 * back) * edge
    p.x *= 1 + 0.36 * roll + 0.43 * side * edge
    p.y += 0.047 * roll + 0.012 * side * edge + 0.021 * edge * (1 - back)
    p.z += (
        0.059 * roll
        + 0.028 * side * edge
        - 0.040 * (1 - back) * edge
        + 0.009 * (x / 0.084) * side * edge
    )
    return p


update(piece("Tailored high stand collar"), collar)


def frame(tree, x, z):
    origin = fit(tree, x, z, 0.008)
    right = (fit(tree, x + 0.003, z) - fit(tree, x - 0.003, z)).normalized()
    up = V((0, 0, 1))
    return origin, right, right.cross(up), up


before = frame(old, -0.076, 1.499)
after = frame(surface, -0.103, 1.506)


def clasp(p, i):
    if i < 472:
        local = p - before[0]
        return after[0] + 1.32 * sum((b * local.dot(a) for a, b in zip(before[1:], after[1:])), V())
    t = ((i - 472) // 16) / 9
    a = 2 * pi * ((i - 472) % 16) / 16
    radius = 0.039 + 0.005 * sin(2 * a - 3 * t) - 0.009 * g(t, 0.48, 0.13)
    return V(
        (
            0.055 + radius * cos(a) + 0.018 * t,
            0.089 + radius * sin(a) + 0.017 * t,
            1.474 + 0.076 * t + 0.016 * cos(a),
        )
    )


update(acorn, clasp)


def tuck(p, i):
    t = (i // 12) / 23
    a = i % 12 * 2 * pi / 12
    x = -0.132 + 0.106 * t + 0.015 * cos(a)
    z = 1.51 - 0.065 * t + 0.010 * cos(a) + 0.002 * sin(2 * a)
    return fit(
        surface, x, z, 0.0021 * sin(a) + 0.0032 - 0.011 * g(t, 0, 0.3) - 0.012 * g(t, 1, 0.3)
    )


update(piece("__05__Scarf tail"), tuck)


# The long tail sweeps over the cloak. A short end turns the other way
# above it, with a separate weighted path through the cloth animation.
def tie(letter, arc):
    o = piece("Wayfarer scarf " + letter)
    broad = letter == "L"
    R, C = 46, 17
    center = [V(p[:3]) * 0.001 for p in arc]
    widths = [p[3] * 0.001 for p in arc]
    rolls = [p[4] for p in arc]
    rows = []
    for v in o.data.vertices:
        sheet, j = divmod(v.index, R * C)
        j, i = divmod(j, C)
        along = j / (R - 1)
        across = i / (C - 1)
        u = 2 * across - 1
        if broad:
            cut = 0.21 * g(u, 0.08, 0.175) + 0.052 * g(u, -0.53, 0.116) + 0.041 * (1 - u)
        else:
            cut = 0.13 * g(u, -0.39, 0.2) + 0.056 * g(u, 0.5, 0.081) + 0.053 * (1 + u)
        t = along * (1 - cut * smooth((along - 0.64) / 0.36))
        c = cat(center, t)
        tangent = (cat(center, t + 0.001) - cat(center, t - 0.001)).normalized()
        side = Q(tangent, cat(rolls, t)) @ tangent.cross(V((0, 0, 1))).normalized()
        n = tangent.cross(side).normalized()
        flare = 0.008 * g(u, -0.24 + 0.49 * t, 0.32) - 0.005 * g(u, 0.49 - 0.12 * t, 0.23)
        fold = flare + 0.005 * sin(4 * u + 6.1 * t) + 0.003 * g(abs(u), 0.982, 0.081)
        fold -= 0.004 * g(u, -0.59, 0.1) * g(t, 0.39, 0.31)
        p = c + side * (cat(widths, t) * u) + n * (fold + (0.0017 if sheet else -0.0017))
        v.co = p
        row = t * (2.48 if broad else 2.02)
        a = min(2, int(row))
        blend = smooth(row - a)
        col = across if broad else 1 - across
        knot = (
            {(0, 0): 1 - col - blend, (1, 0): col, (0, 1): blend}
            if col + blend <= 1
            else {(1, 1): col + blend - 1, (1, 0): 1 - blend, (0, 1): 1 - col}
        )
        wind = (0.27 + 0.19 * smooth(t)) if broad else (0.23 + 0.129 * smooth(t))
        influence = {
            f"cloth.stream{letter}.{a+y:02}.{x:02}": w * wind
            for (x, y), w in knot.items()
            if w > 1e-7
        }
        if not broad:
            brace = 0.21 + 0.071 * u
            influence = {
                "cloth.streamR.00.01": wind * brace,
                f"cloth.streamL.{a:02}.00": wind * (1 - brace) * (1 - blend),
                f"cloth.streamL.{a+1:02}.00": wind * (1 - brace) * blend,
            }
        influence["chest"] = 1 - wind
        rows.append(influence)
    bind(o, rows)
    o.data.update()


tie(
    "L",
    [
        (49, 59, 1509, 23, -0.37),
        (91, 107, 1505, 39, -0.69),
        (160, 184, 1449, 61, -1.11),
        (225, 264, 1377, 78, -1.24),
        (281, 322, 1329, 71, -1.02),
        (365, 351, 1331, 68, -1.36),
        (432, 369, 1369, 64, -1.03),
        (485, 432, 1333, 36, -0.71),
    ],
)
tie(
    "R",
    [
        (43, 62, 1506, 21, 0.11),
        (85, 112, 1521, 34, -0.33),
        (115, 181, 1552, 40, -0.87),
        (172, 234, 1538, 44, -1.18),
        (217, 281, 1496, 42, -0.91),
        (283, 308, 1502, 33, -1.1),
        (302, 345, 1479, 19, -1.34),
    ],
)


# Recut the whole hanging layer, including its fitted embroidery and edging.
# The shorter shoulder side reveals the belt and the lateral leather panel.
def cape(p, i):
    x, y, z = p
    d = smooth((1.445 - z) / 0.919)
    edge = smooth((1.44 - z) / 0.20)
    p.x = x * (1 - 0.193 * d) + d * 0.084 + 0.009 * edge * sin(4.54 * d)
    p.y += edge * (0.009 * sin(4 * d + 21 * x) + 0.005 * sin(29 * x) - 0.017 * d)
    p.z += d * (0.232 - 0.455 * x) + 0.023 * edge * g(x, -0.11, 0.05) * sin(pi * d)
    return p


for o in kit:
    if o.name.startswith(("wayfarer cloak •", "wayfarer cape •")):
        update(o, cape)


def yoke(p, i):
    x, y, z = p
    p.y += 0.021 * g(x, 0, 0.18) + 0.003 * smooth((1.491 - z) / 0.055)
    p.x *= 1 + 0.087 * smooth((z - 1.438) / 0.042)
    p.z += 0.018 * g(x, -0.09, 0.064) * smooth((z - 1.437) / 0.04)
    return p


for o in kit:
    if o.name.startswith(
        ("wayfarer cloak fitted", "wayfarer cape attachment", "wayfarer cape yoke")
    ):
        update(o, yoke)
        if o.name.startswith("wayfarer cape yoke"):
            o.data.materials[0] = bpy.data.materials["Darkleather"]
        if o.name.startswith("wayfarer cloak fitted"):
            o.data.materials[0] = bpy.data.materials["Darkleather"]

back_panel = atlas([piece("wayfarer cloak fitted")])
for q in (-1, 1):
    rivet = piece(f"wayfarer cape attachment rivet {q}")
    center = V((0.106 * q, 0.08, 1.467))
    hit = back_panel.ray_cast(V((0.087 * q, 0.4, 1.457)), V((0, -1, 0)))[0]
    assert hit
    for v in rivet.data.vertices:
        local = (v.co - center) * 1.12
        v.co = hit + local + V((0, 0.002, 0))
    rivet.data.update()


# The broad leather cup and the antiqued sprig use the same warp.
# Keep the lower moving lame independently cut beneath the rolled lip.
def crown(p, i):
    x, y, z = p
    u = -x
    peak = smooth((z - 1.35) / 0.127)
    flare = smooth((u - 0.18) / 0.14)
    p.x -= 0.019 * flare + 0.012 * g(z, 1.376, 0.025) + 0.009 * g(z, 1.478, 0.035)
    p.y *= 1.25 + 0.096 * peak
    p.z += 0.028 * peak - 0.023 * flare + 0.011 * g(z, 1.37, 0.027) * g(y, -0.028, 0.052)
    p.z -= 0.023 * g(u, 0.244, 0.031) * g(y, -0.071, 0.031)
    return p


def lame(p, i):
    x, y, z = p
    d = smooth((1.43 - z) / 0.126)
    p.y *= 1.15 + 0.062 * d
    p.x -= 0.004 + 0.009 * d - 0.005 * smooth((y - 0.005) / 0.045) * d
    p.z -= 0.012 * d - 0.006 * g(x, -0.312, 0.049)
    return p


for o in kit:
    if o.name.startswith(("wayfarer • R forged crown", "Hedgeward • beaten oak")):
        update(o, crown)
        if o.name == "wayfarer • R forged crown":
            band = dye(o, "Brass")
            for f in o.data.polygons:
                q = min(f.vertices)
                if q < 400 and (q // 25 == 2 or q // 25 == 14):
                    f.material_index = band
        if o.name.endswith(("fitted side edge back", "crown welt")):
            o.data.materials[0] = bpy.data.materials["Brass"]
    elif o.name.startswith("wayfarer • R articulated"):
        update(o, lame)
        if o.name.endswith("rolled hem"):
            o.data.materials[0] = bpy.data.materials["Brass"]


# Soften the undressed arm. Its wool catches at the lower seam, rolls away at the crown
# and opens slightly on the outside of the deltoid.
def wool(p, i):
    x, y, z = p
    u = smooth((x - 0.189) / 0.122)
    s = smooth((z - 1.327) / 0.13)
    ripple = 0.006 * g(z + 0.26 * y, 1.421, 0.013) * u - 0.005 * g(z - 0.37 * y, 1.438, 0.012) * s
    p.z += ripple - 0.008 * u * s
    p.x += u * (ripple - 0.009 * s)
    p.y *= 0.96 + 5 * ripple
    return p


for o in kit:
    if o.name.startswith("wayfarer • L forged crown"):
        update(o, wool)
    if o.name.startswith("wayfarer • L articulated"):
        update(o, wool)
        if not o.name.endswith("rolled hem"):
            o.data.materials[0] = bpy.data.materials["Cloth"]
import bmesh


class Ornament:
    def __init__(self, name, slot):
        self.name = name
        self.slot = slot
        self.coords = []
        self.faces = []
        self.uv = []
        self.mats = []
        self.skins = []

    def strip(self, n, m, point, material, weights, loop=True, cap=True):
        base = len(self.coords)
        for j in range(n):
            for i in range(m):
                t = j / (n - 1)
                q = i / (m if loop else m - 1)
                p = point(t, q)
                self.coords.append(p)
                self.uv.append((q * 0.19 + 0.14, t * 0.24 + 0.21))
                self.skins.append(weights(p))
                if j == n - 1 or (not loop and i == m - 1):
                    continue
                k = base + j * m + i
                next = base + j * m + (i + 1) % m
                self.faces.append((k, next, next + m, k + m))
                self.mats.append(material)
        if loop and cap:
            for b in (base, base + (n - 1) * m):
                self.faces.append(tuple(b + i for i in range(m)))
                self.mats.append(material)

    def finish(self):
        m = bpy.data.meshes.new(self.name)
        m.from_pydata(self.coords, [], self.faces)
        m.update()
        o = bpy.data.objects.new(self.name, m)
        bpy.context.collection.objects.link(o)
        o.parent = rig
        o["asset_set"] = o["set"] = "wayfarer"
        o["equip_slot"] = o["slot"] = self.slot
        cols = {k: dye(o, k) for k in sorted(set(self.mats))}
        for p, c in zip(m.polygons, self.mats):
            p.use_smooth = True
            p.material_index = cols[c]
        bm = bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        bm.to_mesh(m)
        bm.free()
        uv = m.uv_layers.new(name="UVMap")
        for i, v in enumerate(m.loops):
            uv.data[i].uv = self.uv[v.vertex_index]
        bind(o, self.skins)
        o.modifiers.new("Fitted skeleton", "ARMATURE").object = rig

        return o


# The shoulder's unbuttoned lower sleeve opens along a strip of leather.
# Lay every crossing onto the arm itself, taking weights from the cloth face.
from mathutils.geometry import barycentric_transform

sleeve = next(o for o in bpy.data.objects if o.name.endswith("Continuous sleeve R"))
sleeve.data.calc_loop_triangles()
points = [v.co.copy() for v in sleeve.data.vertices]
faces = [tuple(f.vertices) for f in sleeve.data.loop_triangles]
lining = BVHTree.FromPolygons(points, faces, all_triangles=True)


def left_weight(i):
    return sum(
        q.weight
        for q in sleeve.data.vertices[i].groups
        if sleeve.vertex_groups[q.group].name == "forearm.R"
    )


def fitted_arm(p):
    h, _, j, d = lining.find_nearest(p)
    basis = [points[i] for i in faces[j]]
    weights = [V((left_weight(i), 0, 0)) for i in faces[j]]
    w = clamp(barycentric_transform(h, *basis, *weights).x)
    return {"upper_arm.R": 1 - w, "forearm.R": w}


stitches = Ornament("Lantern Vow • crossed sleeve ties", "shoulders.R")
tow = piece("R forged crown • saddle seam stitch 1").data.materials[0].name


def needle(t, s, gap):
    x = -0.286 - 0.039 * t + s + 0.002 * sin(8 * t)
    z = 1.307 - 0.085 * t - 0.46 * s
    return fit(lining, x, z, gap)


def opening(t, q):
    a = q * 2 * pi
    return needle(t, 0.008 * cos(a), 0.002 * sin(a) + 0.001)


stitches.strip(13, 6, opening, "Leather", fitted_arm)
for n in range(3):
    for over in (True, False):

        def tighten(t, q):
            a = q * 2 * pi
            s = 1 if over else -1
            z = 0.101 + n * 0.301 + 0.194 * t + 0.033 * cos(a)
            reach = s * (t - 0.5) * (0.031 + 0.002 * n) + 0.0018 * cos(a)
            fold = (0.0085 if over else 0.0044) * sin(pi * t) - 0.0017
            return needle(z, reach, fold + 0.0018 * sin(a))

        stitches.strip(7, 6, tighten, tow, fitted_arm)
crossing = stitches.finish()

# The refit is confined to the named Wayfarer items. No raw clip data,
# armor bind transforms, non-target surfaces or equipment names may drift.
added = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in before_all]
assert added == [crossing]
changed = [o for o in orig if before_all[o.name] != signature(o)]
slots = {"neck", "shoulders.L", "shoulders.R", "cloak"}
assert set(changed) <= set(kit)
assert {o.get("equip_slot") for o in changed} == slots
assert all(vertex_counts[o.name] == len(o.data.vertices) for o in orig)
assert all(topology[o.name] == [tuple(f.vertices) for f in o.data.polygons] for o in kit)
assert all(
    p in {m for row in materials.values() for m in row}
    for o in changed + added
    for p in o.data.materials
)
assert slot_pairs == {
    (o.get("asset_set"), o.get("equip_slot")) for o in bpy.data.objects if o.type == "MESH"
}
assert rigRest == {b.name: tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
assert sorted(a.name for a in bpy.data.actions) == poses and actionHash == curves()
for o in changed + added:
    assert o.parent == rig and o.get("asset_set") == "wayfarer" and o.get("equip_slot") in slots
    assert all(g.name in rig.data.bones for g in o.vertex_groups)
    for v in o.data.vertices:
        assert len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < 0.001
audit = dict(
    oldMeshes=len(orig),
    changedSlots=sorted(slots),
    changedSurfaces=sorted(o.name for o in changed),
    otherMeshesExact=len(orig) - len(changed),
    oldTopologyExact=True,
    addedSurfaces={o.name: len(o.data.vertices) for o in added},
    restBones=len(rigRest),
    clips=len(poses),
    actionDigest=actionHash,
)
(out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
print("LANTERN VOW", json.dumps(audit), flush=True)
assert rig.animation_data.action == oldAct and scene.frame_current == oldFrame
rig["lantern_vow_v1"] = True
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Oathbound-Armory.blend"), compress=True)
