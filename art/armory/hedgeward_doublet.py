"""The Hedgeward doublet. Tailor the living Wayfarer torso, full starter
harness, lighter right pauldron and brass oak clasp to the original bones.
Apply once after Lantern Crest, in Blender with the Oathbound master open.
"""

from pathlib import Path
from math import pi, sin, cos, exp, sqrt
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import bpy, bmesh, sys, json, hashlib, struct

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("lantern_crest_v1") and not rig.get("hedgeward_v1")
src = [o for o in bpy.data.objects if o.type == "MESH"]
slots = {(o.get("asset_set"), o.get("equip_slot")) for o in src}
rest = {b.name: tuple(x for row in b.matrix_local for x in row) for b in rig.data.bones}
assert len(rest) == 213 and len(bpy.data.actions) == 21
kit = [o for o in src if o.get("asset_set") == "wayfarer"]
chest = {int(o.name.split("__")[3]): o for o in kit if o.get("equip_slot") == "chest"}
arms = [
    o
    for o in kit
    if o.get("equip_slot", "").startswith("shoulders.") and o.name.startswith("wayfarer • ")
]
scarf = next(o for o in kit if "stormfold mantle" in o.name)
short = next(o for o in kit if "__05__Scarf tail" in o.name)
bracers = [
    o
    for o in kit
    if o.name.startswith("EQ__wayfarer__hands.") and o.get("equip_slot", "").startswith("hands.")
]
assert len(bracers) == 22
targets = set([*chest.values(), *arms, short, *bracers])
assert len(chest) == 21 and len(arms) == 40


def signature(o, full=True):
    h = hashlib.sha256()
    m = o.data

    def digest(fmt, *a):
        h.update(struct.pack("<" + fmt, *a))

    for v in m.vertices:
        if full:
            digest("3f", *v.co)
            for q in v.groups:
                digest("If", q.group, q.weight)
    for p in m.polygons:
        digest("I", len(p.vertices))
        digest("I" * len(p.vertices), *p.vertices)
        if full:
            digest("I", p.material_index)
    for uv in m.uv_layers:
        for p in uv.data:
            digest("2f", *p.uv)
    if full:
        for s in m.materials:
            h.update(s.name.encode())
        for c in m.color_attributes:
            for q in c.data:
                digest("4f", *q.color)
    return h.digest()


def clip_signature():
    h = hashlib.sha256()
    for a in sorted(bpy.data.actions, key=lambda a: a.name):
        h.update(a.name.encode())
        for l in a.layers:
            for s in l.strips:
                for bag in s.channelbags:
                    for c in bag.fcurves:
                        h.update(c.data_path.encode())
                        h.update(struct.pack("<II", c.array_index, len(c.keyframe_points)))
                        for p in c.keyframe_points:
                            h.update(struct.pack("<6f", *p.co, *p.handle_left, *p.handle_right))
    return h.hexdigest()


orig = {o.name: signature(o, o not in targets) for o in src}
digest = clip_signature()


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


sewn = []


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
        sewn.append(o)
        return o


# The original leather plates and their metal trim were cut to a smaller
# torso. Tailor each layer onto the actual wrapped jerkin, sharing weights by
# anatomical row from hem to shoulder so that crouching still closes it.
body = chest[0]
indices = [i * 40 for i in range(35)]


def get_skin(v):
    return {body.vertex_groups[q.group].name: q.weight for q in v.groups if q.weight > 1e-7}


rings = [(body.data.vertices[i].co.z, get_skin(body.data.vertices[i])) for i in indices]


def skin(p):
    z = p.z
    for (lo, wa), (hi, wb) in zip(rings, rings[1:]):
        if z <= hi:
            t = clamp((z - lo) / (hi - lo))
            return {k: (1 - t) * wa.get(k, 0) + t * wb.get(k, 0) for k in wa.keys() | wb.keys()}
    return rings[-1][1]


def underlayer(p, i):
    x, y, z = p
    u = abs(x)
    front = smooth((-y - 0.012) / 0.049)
    # Laid over the pectoral masses, thumbed flat at the belt and wrinkled
    # at the compression points below the armholes.
    volume = 0.002 + 0.010 * g(u, 0.083, 0.061) * g(z, 1.345, 0.053)
    darts = 0.004 * g(z, 1.187 + x * 0.24, 0.016) + 0.004 * g(z, 1.154 - x * 0.12, 0.012)
    grain = 0.0024 * sin(63 * z + 10 * x) * g(z, 1.22, 0.093)
    p.y -= front * (volume + darts + grain)
    p.x *= 1 + 0.022 * g(z, 1.183, 0.076) + 0.011 * g(z, 1.324, 0.115)
    return p


update(body, underlayer)
darker = dye(body, "Darkleather")
for face in body.data.polygons:
    c = face.center
    if c.z > 1.06 and c.y < 0.035:
        face.material_index = darker
base = atlas([body])


def wing(q, u, t):
    # Hand-cut dovetail around the hem, a shallow lapel and a tapered underarm.
    x0 = cat([0.019, 0.014, 0.012, 0.017, 0.027, 0.044, 0.059], t)
    x1 = cat([0.103, 0.119, 0.134, 0.149, 0.161, 0.172, 0.158], t)
    x = q * (x0 + (x1 - x0) * u)
    z = (
        1.062
        + 0.385 * t
        - 0.014 * g(u, 0.40, 0.29) * (1 - t) ** 3
        + 0.018 * (u - 0.5) * t * t
        + 0.013 * g(t, 0.89, 0.12) * sin(pi * u)
    )
    gap = 0.006 + 0.005 * sin(pi * u) + 0.0016 * g(u, 0.22, 0.1) - 0.002 * g(u, 0.69, 0.13)
    return fit(base, x, z, gap)


for q, offset in [(-1, 1), (1, 8)]:
    o = chest[offset]

    def refit(p, i):
        rear = i >= 135
        x = (i % 15) / 14
        u = x if q > 0 else 1 - x
        t = ((i % 135) // 15) / 8
        pos = wing(q, u, t)
        pos.y += 0.0047 if rear else 0
        return pos

    update(o, refit, skin)
    piping = dye(o, "Darkleather")
    for poly in o.data.polygons:
        if max(poly.vertices) >= 135:
            poly.material_index = piping
        elif min(poly.vertices) % 15 in (0, 13):
            poly.material_index = piping
        else:
            poly.material_index = 0
    for edge in (0, 1):
        trim = chest[offset + 1 + edge]

        def trim_point(p, i):
            u = (0.084 if (q > 0) == (edge == 0) else 0.924) + (0.015 if i % 2 else -0.015)
            t = 0.125 + 0.750 * (i // 2) / 6
            pos = wing(q, u, t)
            pos.y -= 0.0039
            return pos

        update(trim, trim_point, skin)
for q, offset in [(-1, 1), (1, 8)]:
    for j in range(4):
        o = chest[offset + 3 + j]
        center = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
        anchor = wing(q, 0.176, 0.205 + 0.155 * j)
        anchor.y -= 0.00183
        update(o, lambda p, i: anchor + (p - center) * 1.38, skin)
panel = atlas([body, chest[1], chest[8]])


def strap_path(q, t):
    # The long strap crosses the heart. A shorter retainer runs to the belt
    # at the left hip, making enough space to expose the underarm gussets.
    path = (
        [(-139, 1471), (-128, 1416), (-91, 1355), (-40, 1287), (17, 1218), (69, 1141), (110, 1050)]
        if q < 0
        else [(136, 1470), (133, 1410), (117, 1345), (103, 1260), (90, 1192), (61, 1123), (37, 1055)]
    )
    return cat([V(a) * 0.001 for a in path], t)


def harness(q, t, across, depth):
    x, z = strap_path(q, t)
    direction = (strap_path(q, t + 0.002) - strap_path(q, t - 0.002)).normalized()
    x -= across * direction[1]
    z += across * direction[0]
    extra = (0.007 * g(t, 0.847, 0.11) if q < 0 else 0) + 0.004 * g(t, 0.2, 0.17)
    return fit(panel, x, z, depth + extra)


for q, k in [(-1, 15), (1, 18)]:
    w = 0.021 if q < 0 else 0.0145

    def flat(p, i):
        u = i % 10
        t = (i // 10) / 27
        section = [
            (-1, 0.0011),
            (-0.94, 0.005),
            (-0.76, 0.0062),
            (0.76, 0.0062),
            (0.94, 0.005),
            (1, 0.0011),
            (0.89, -0.0017),
            (0.7, -0.002),
            (-0.7, -0.002),
            (-0.89, -0.0017),
        ]
        x, d = section[u]
        return harness(q, t, x * w, d + 0.0039)

    update(chest[k], flat, skin)
    buckle = chest[k + 1]
    center = sum((v.co for v in buckle.data.vertices), V()) / len(buckle.data.vertices)
    t = 0.355 if q < 0 else 0.34
    length = (strap_path(q, t + 0.01) - strap_path(q, t - 0.01)).length / 0.02
    sx = w / 0.0123
    for o in (buckle, chest[k + 2]):

        def seat(p, i):
            p -= center
            return harness(q, t - p.z * 1.32 / length, p.x * sx, 0.0145 - p.y * 1.48)

        update(o, seat, skin)
# Shape the old loose cloth end into a short fold entering the clasp.
scarfSkin = atlas([scarf])


def cloth_end(p, i):
    t = (i // 12) / 23
    a = i % 12 * 2 * pi / 12
    path = [(-96, 1513), (-87, 1506), (-72, 1494), (-55, 1476), (-35, 1466)]
    x, z = cat([V(a) * 0.001 for a in path], t)
    x += 0.012 * cos(a) * (1 - 0.28 * t)
    z += 0.008 * cos(a) + 0.005 * t**4 * sin(2 * a)
    target = fit(scarfSkin, x, z, 0.003 * sin(a) + 0.001 - 0.009 * g(t, 0, 0.3) - 0.009 * g(t, 1, 0.3))
    return target


update(short, cloth_end, lambda p: {"chest": 0.50, "neck": 0.50})
ornament = Ornament("Hedgeward • oak clasp and split knot", "neck")


def neck_skin(p):
    return {"chest": 0.50, "neck": 0.50}


# The brass acorn is a real convex shell, with a dark cap and small
# sprouting stem. Use the local scarf slope for the brooch tangent.
pin = fit(scarfSkin, -0.076, 1.499, 0.008)
slope = fit(scarfSkin, -0.07, 1.499) - fit(scarfSkin, -0.082, 1.499)
basis = slope.normalized()
normal = V((basis.y, -basis.x, 0))
up = V((0, 0, 1))


def pin_point(x, d, z):
    return pin + basis * (x - 0.16 * z) + up * (z + 0.16 * x) + normal * d


def acorn(profile):
    def point(t, q):
        z, w, d = cat([V(p) * 0.001 for p in profile], t)
        return pin_point(cos(2 * pi * q) * w, 0.004 + sin(2 * pi * q) * d, z)

    return point


ornament.strip(
    12,
    16,
    acorn([(-24, 0.9, 0.6), (-20, 8, 4), (-13, 14, 6), (-4, 16, 7), (6, 15, 7), (10, 12, 4)]),
    "Brass",
    neck_skin,
)
ornament.strip(
    9,
    16,
    acorn([(3, 16, 8), (6, 19, 10), (12, 17, 9), (17, 10, 6), (19, 2, 2)]),
    "Darkleather",
    neck_skin,
)
ornament.strip(5, 16, acorn([(3, 15, 7), (4, 19, 10), (7, 19.5, 11), (8, 17, 8)]), "Brass", neck_skin)
ornament.strip(
    7,
    8,
    lambda t, q: pin_point(
        0.009 * t * t + 0.0026 * cos(2 * pi * q), 0.005 + 0.0026 * sin(2 * pi * q), 0.016 + 0.013 * t
    ),
    "Brass",
    neck_skin,
)
ornament.strip(
    10,
    16,
    lambda t, q: V(
        (
            0.049 + 0.027 * cos(2 * pi * q) * (0.87 + 0.13 * sin(t * pi)),
            0.078 + 0.028 * sin(2 * pi * q),
            1.482 + 0.053 * t + 0.009 * cos(2 * pi * q),
        )
    ),
    "Wine",
    neck_skin,
)
ornament.finish()
# A few clear strap edge lines and tapered underarm gussets, with
# punched ends. Each following strip shares the jerkin ring weights.
thread = Ornament("Hedgeward • fitted strap welts and riveted gussets", "chest")
for q, width in [(-1, 0.021), (1, 0.0145)]:
    for sign in (-1, 1):

        def seam(t, a):
            return harness(
                q,
                0.079 + 0.74 * t,
                sign * width * 0.72 + 0.00104 * cos(a * 2 * pi),
                0.01036 + 0.0007 * sin(a * 2 * pi),
            )

        thread.strip(20, 5, seam, "Leather", skin)

    def gusset(t, a):
        x = q * (0.107 + 0.028 * t + 0.021 * a * (sin(t * pi) ** 0.72 + 0.04))
        z = 1.157 + 0.211 * t - 0.025 * a * sin(t * pi)
        return fit(base, x, z, 0.003 + 0.003 * sin(pi * a))

    thread.strip(12, 6, gusset, "Darkleather", skin, False, False)
thread.finish()


# Cut an asymmetric shoulder silhouette. The sword arm gets a raised
# oak guard with a cupped front flange. The other arm keeps a short,
# flexible dark binding, leaving the cloth sleeve easy to read.
def guard(p, i):
    x, y, z = p
    u = abs(x)
    if x < 0:
        flare = smooth((z - 1.358) / 0.146)
        p.x -= 0.017 * flare * smooth((u - 0.173) / 0.09) + 0.011 * g(z, 1.393, 0.028)
        p.y *= 1.035 + 0.08 * flare
        p.z += 0.010 * flare + 0.011 * g(u, 0.21, 0.038) * g(z, 1.499, 0.044)
        p.z -= 0.009 * g(z, 1.384, 0.025) * g(y, -0.05, 0.026)
    else:
        p.x -= 0.007 * g(u, 0.284, 0.048)
        p.z -= 0.013 * smooth((z - 1.408) / 0.10)
        p.y *= 0.968
    return p


for o in arms:
    n = o.name

    def fit_lame(p, i):
        p = guard(p, i)
        if "articulated upper lame" in n:
            reveal = 1 - smooth((p.z - 1.333) / 0.058)
            p.x += (0.012 if p.x > 0 else -0.017) * reveal
            p.y *= 0.95 + 0.11 * reveal
        if "forged crown" in n:
            clearance = g(p.z, 1.382, 0.040)
            p.x += (0.008 if p.x > 0 else -0.010) * clearance
            p.y *= 1 + 0.064 * clearance
        if n == "wayfarer • R forged crown" and i >= 400:
            p.x += 0.011
            p.z -= 0.012
            p.y *= 0.93
        return p

    update(o, fit_lame)
    if " R forged crown" in n:
        if "rolled hem" in n or "fitted side edge front" in n:
            o.data.materials[0] = bpy.data.materials["Brass"]
        if n.endswith("forged crown"):
            o.data.materials[0] = bpy.data.materials["Darkleather"]
    elif " L forged crown" in n and n.endswith("forged crown"):
        o.data.materials[0] = bpy.data.materials["Cloth"]
    elif " L articulated upper lame" in n and n.endswith("upper lame"):
        o.data.materials[0] = bpy.data.materials["Darkleather"]
plate = next(o for o in arms if o.name == "wayfarer • R forged crown")
m = plate.data
m.update()
applique = Ornament("Hedgeward • beaten oak shoulder sprig", "shoulders.R")


def arm_skin(p):
    return {"upper_arm.R": 1}


def surface(u, v, offset):
    x = clamp(u) * 24
    y = clamp(v) * 15
    i = min(23, int(x))
    j = min(14, int(y))
    a = x - i
    b = y - j
    pts = [m.vertices[(j + dy) * 25 + i + dx] for dx, dy in [(0, 0), (1, 0), (0, 1), (1, 1)]]

    def fetch(prop):
        return sum(
            (
                getattr(p, prop) * w
                for p, w in zip(pts, [(1 - a) * (1 - b), a * (1 - b), (1 - a) * b, a * b])
            ),
            V(),
        )

    N = fetch("normal").normalized()
    if N.y > 0:
        N.negate()
    return fetch("co") + N * offset


def relief(path, rise=0.003):
    def shape(t, q):
        u, v, width = cat([V(p) for p in path], t)
        u += cos(2 * pi * q) * width
        return surface(u, v, 0.0027 + rise * sin(2 * pi * q))

    applique.strip(12, 8, shape, "Brass", arm_skin)


relief([(0.875, 0.80, 0.011), (0.844, 0.64, 0.013), (0.779, 0.47, 0.009), (0.724, 0.33, 0.005)])
relief(
    [
        (0.797, 0.48, 0.004),
        (0.75, 0.39, 0.042),
        (0.731, 0.29, 0.049),
        (0.704, 0.24, 0.028),
        (0.696, 0.155, 0.001),
    ]
)
relief(
    [
        (0.816, 0.562, 0.004),
        (0.85, 0.50, 0.028),
        (0.86, 0.454, 0.049),
        (0.846, 0.367, 0.019),
        (0.865, 0.306, 0.001),
    ]
)
relief(
    [
        (0.842, 0.643, 0.004),
        (0.75, 0.598, 0.023),
        (0.703, 0.545, 0.052),
        (0.665, 0.507, 0.022),
        (0.606, 0.461, 0.001),
    ]
)
relief([(0.87, 0.75, 0.006), (0.886, 0.71, 0.028), (0.893, 0.653, 0.029), (0.931, 0.609, 0.002)])
applique.finish()
# Complete the starter arm silhouette by refitting the actual elbow
# cuff and the partly occluded strap edging along the forearm axis.
for side in ("L", "R"):
    parts = {int(o.name.split("__")[3]): o for o in bracers if o["equip_slot"].endswith(side)}
    bone = rig.data.bones["forearm." + side]
    start = bone.head_local
    d = (bone.tail_local - start).normalized()

    def radial(p):
        c = start + d * (p - start).dot(d)
        return c, p - c

    def bracer(p, i):
        c, r = radial(p)
        return c + r * (1.022 + 0.077 * smooth((p.z - 1.09) / 0.112))

    def elbow(p, i):
        c, r = radial(p)
        return c + r * 1.128

    update(parts[0], elbow)
    update(parts[1], bracer)
    cuff = atlas([parts[1]])
    for k in range(2, 11):

        def band(p, i):
            center, r = radial(p)
            u = r.normalized()
            hit = cuff.ray_cast(center, u, 0.12)[0]
            if not hit:
                return p
            depth = (0.00098 if i // 32 in (0, 3) else 0.00145) if (k - 2) % 3 == 0 else 0.00213
            return hit + u * depth

        update(parts[k], band)
assert all(signature(o, o not in targets) == orig[o.name] for o in src)
assert clip_signature() == digest
assert rest == {b.name: tuple(x for row in b.matrix_local for x in row) for b in rig.data.bones}
assert slots == {
    (o.get("asset_set"), o.get("equip_slot")) for o in bpy.data.objects if o.type == "MESH"
}
for o in targets | set(sewn):
    for v in o.data.vertices:
        assert 1 <= len(v.groups) <= 4 and abs(sum(q.weight for q in v.groups) - 1) < 0.001
audit = dict(
    originalMeshes=len(src),
    oldTopologyUVExact=True,
    restBones=len(rest),
    unchangedMeshes=len(src) - len(targets),
    clips=21,
    actionDigest=digest,
    refittedMeshes=len(targets),
    added=[dict(name=o.name, vertices=len(o.data.vertices)) for o in sewn],
)
print("HEDGEWARD FIT " + json.dumps(audit), flush=True)
(out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
rig["hedgeward_v1"] = True
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Oathbound-Armory.blend"), compress=True)
