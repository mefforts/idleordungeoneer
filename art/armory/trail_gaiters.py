"""Refit the Wayfarer belt, tassets and gaiters over the articulated native body."""

from pathlib import Path
from math import pi, sin, cos, exp, sqrt
from mathutils import Vector as V, Quaternion as Q
from mathutils.bvhtree import BVHTree
import bpy, sys, json, os, runpy

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("starling_v1") and not rig.get("trail_gaiters_v1")
kit = [o for o in bpy.data.objects if o.type == "MESH" and o.get("asset_set") == "wayfarer"]
rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}


def piece(text):
    return next(o for o in kit if text in o.name)


waist = {int(o.name.split("__")[3]): o for o in kit if o.get("equip_slot") == "waist"}
assert len(waist) == 62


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


# The four old plates were held rigidly by the pelvis. Curl each around
# its own thigh and give the upper rim a flexible leather hinge below the sash.
def belt(p, i):
    x, y, z = p
    p.x *= 1.048
    p.y *= 1.10
    p.z += 0.085 * x + 0.007 * g(x, -0.105, 0.047)
    return p


def sash(p, i):
    x, y, z = p
    p.x *= 1.12
    p.y = (y - 0.008) * 1.31
    p.z += 0.013 - 0.123 * x - 0.006 * g(x, 0.039, 0.045)
    return p


for i in range(8):
    update(waist[i], belt if i < 5 else sash)


def thigh_skin(q, p, layer):
    side = "L" if q > 0 else "R"
    if layer:
        w = 0.964 + 0.036 * smooth((0.919 - p.z) / 0.12)
    else:
        w = 0.49 + 0.495 * smooth((1.022 - p.z) / 0.153)
    return {"pelvis": 1 - w, "thigh." + side: w}


def shape(q, lower):
    def wrap(p, i):
        x, y, z = p
        u = (q * x - 0.102) / 0.07
        t = ((0.905 if lower else 0.985) - z) / 0.11
        depth = -y - (0.105 - 0.035 * u * u - 0.012 * (1 - t) ** 4 - 0.007 * t**4)
        width = 1.12 if lower else 0.89
        turn = 0.18 + 0.12 * t - 0.015 * q + 0.028 * sin(3.4 * t)
        phi = turn + width * u
        ease = sin(pi * t)
        edge = 0.0018 * g(abs(u), 0.85, 0.15)
        ripple = 0.0042 * g(u, t * 0.38 - 0.42, 0.22) * ease - 0.003 * g(u, 0.24, 0.14) * ease
        if lower:
            rad = 0.113 - 0.014 * t + 0.004 * ease
            h = 0.896 - (0.208 - 0.021 * q) * t + 0.013 * u + 0.022 * q * u * t
            phi += 0.13
        else:
            rad = 0.119 + 0.019 * t + 0.013 * ease
            h = 0.976 - 0.151 * t + 0.017 * u - 0.007 * q
        r = rad + depth + edge + ripple
        p.x = q * (0.102 + (r - 0.008) * sin(phi))
        p.y = -r * cos(phi) + 0.002 * t - 0.009 * g(t, 0.08, 0.18)
        p.z = h
        return p

    return wrap


from mathutils.geometry import barycentric_transform


def reengrave(o, index, q, lower):
    # Use one flat paper pattern for the leather and all of its chased
    # decorations. Seat each thread on a triangle of the bent plate.
    def plane(p):
        return V((p.x, p.z, 0.0))

    original = [v.co.copy() for v in o.data.vertices]
    pattern = [plane(p) for p in original]
    o.data.calc_loop_triangles()
    tris = [tuple(t.vertices) for t in o.data.loop_triangles if max(t.vertices) < 105]
    tree = BVHTree.FromPolygons(pattern, tris, all_triangles=True)
    update(o, shape(q, lower), lambda p: thigh_skin(q, p, lower))
    turned = [v.co.copy() for v in o.data.vertices]

    def cut(p, i):
        hit, _, face, _ = tree.find_nearest(plane(p))
        ids = tris[face]

        def project(coords):
            return barycentric_transform(hit, *[pattern[j] for j in ids], *[coords[j] for j in ids])

        old = project(original)
        point = project(turned)
        radial = V((point.x - 0.102 * q, point.y, 0)).normalized()
        height = 0.00145
        if stud:
            height = 0.0036 + (old.y - p.y) * 0.74
        return point + radial * height

    for j in range(1, 12):
        stud = j >= 8
        trim = waist[index + j]
        update(trim, cut, lambda p: thigh_skin(q, p, lower))


for q, start in ((-1, 8), (1, 35)):
    for layer in (0, 1):
        i = start + layer * 12
        reengrave(waist[i], i, q, layer)


# Hang two different satchel sizes at the side of the belt.
def pouch(q):
    def wrap(p, i):
        x, y, z = p
        d = smooth((1.035 - z) / 0.091)
        small = q < 0
        p.x = q * (0.188 + (q * x - 0.162) * (0.89 if small else 1.14) + 0.008 * d)
        p.y = (y + 0.024) * 1.15 - 0.01
        p.z = 1.013 + (z - 1) * (0.86 if small else 1.04) + 0.126 * (q * x - 0.172)
        return p

    return wrap


for q, j in [(-1, 32), (1, 59)]:
    for i in range(j, j + 3):
        update(waist[i], pouch(q))
# Preserve the four tassets as the only Leather faces of the waist set.
# This lets the legs swatch distinguish them from the belt and two bags.
for j in (32, 59):
    assert waist[j].data.materials[0].name == "Leather"
    waist[j].data.materials[0] = bpy.data.materials["Darkleather"]


# Flared asymmetric boot tops with a fold above each strap and a soft
# compression crease over the ankle. Keep the heel, sole and toe untouched.
def gaiter(q, strap):
    def wrap(p, i):
        x, y, z = p
        u = (q * x - 0.104) / 0.062
        f = (-y + 0.008) / 0.062
        top = smooth((z - 0.333) / 0.095)
        mid = smooth((z - 0.16) / 0.163)
        heel = smooth((z - 0.106) / 0.071)
        turn = 0.013 * u - 0.009 * f
        gather = 0.006 * g(z, 0.303 + turn, 0.02) - 0.003 * g(z, 0.349 - turn, 0.027)
        gather += 0.009 * g(z, 0.166 - turn, 0.018) + 0.004 * g(z, 0.195 + turn, 0.024)
        gather -= 0.0031 * g(z, 0.18 + 0.5 * turn, 0.011)
        radius = 0.006 * mid + 0.021 * top + gather
        extra = u * heel * radius
        p.x += q * (extra + 0.005 * top)
        p.y -= f * heel * (radius * 0.71)
        p.z += top * (0.012 + 0.019 * u - 0.012 * f + 0.004 * q)
        p.z += 0.009 * g(z, 0.182, 0.032) * u
        if strap is not None:
            p.z += 0.48 * (z - strap) + 0.026 * u * (1 if strap < 0.3 else -0.91)
            p.x += q * 0.004 * u
            p.y -= f * 0.004
        return p

    return wrap


for q, side in ((-1, "R"), (1, "L")):
    for o in kit:
        if o.get("equip_slot") != "boots." + side or "shin." + side not in o.vertex_groups:
            continue
        strap = None
        if any(k in o.name for k in ("calf strap", "chased strap buckle", "buckle pin")):
            strap = 0.34 if min(v.co.z for v in o.data.vertices) > 0.28 else 0.23
        update(o, gaiter(q, strap))

    def patella(p, i):
        x, y, z = p
        u = (q * x - 0.106) / 0.047
        t = (z - 0.5) / 0.055
        p.x = q * (0.106 + 1.17 * (q * x - 0.106))
        p.y -= 0.016 + 0.008 * (1 - u * u) + 0.006 * g(t, -0.34, 0.35)
        p.z = 0.498 + 0.076 * t + 0.011 * u - 0.009 * g(t, 0.95, 0.18) * g(u, -0.4, 0.48)
        return p

    def knee_skin(p):
        w = 0.12 + 0.55 * smooth((p.z - 0.457) / 0.103)
        return {"thigh." + side: w, "shin." + side: 1 - w}

    for o in kit:
        if o.get("equip_slot") == "legs." + side:
            update(o, patella, knee_skin)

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
                if weights is None:
                    p, skin = p
                else:
                    skin = weights(p)
                self.coords.append(p)
                self.uv.append((q * 0.19 + 0.14, t * 0.24 + 0.21))
                self.skins.append(skin)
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


# The pouch lids sit on the actual bulging side bags. Turn their lower
# lips back under the flap, with a low spot directly beneath the buckle.
lids = Ornament("Trail • hand-cut satchel flaps", "waist")


def hang(p):
    return {"pelvis": 1}


for q, j in [(-1, 32), (1, 59)]:
    bag = waist[j]
    tree = atlas([bag])
    scale = 0.86 if q < 0 else 1.06

    def center(u, t):
        x = q * (0.185 + scale * 0.034 * u + 0.004 * t)
        z = 1.01 + (0.029 - 0.05 * t + 0.009 * u * u * t) * scale + 0.004 * u
        hit = tree.ray_cast(V((x, -0.24, z)), V((0, 1, 0)), 0.29)[0]
        if hit is None:
            hit = tree.find_nearest(V((x, -0.051, z)))[0]
        return hit

    def lid(t, a):
        u = t * 2 - 1
        h = (1 - cos(2 * pi * a)) * 0.5
        v = center(u, h)
        v.y -= 0.002 + 0.0041 * sin(2 * pi * a) + 0.0013 * cos(4 * pi * a) - 0.0022 * u * u
        return v

    def lip(t, a):
        u = t * 2 - 1
        v = center(u, 0.82)
        v.y -= 0.006 + 0.0012 * sin(2 * pi * a)
        v.z += 0.0016 * cos(2 * pi * a)
        return v

    lids.strip(16, 12, lid, "Darkleather", hang)
    lids.strip(24, 5, lip, "Brass", hang)
    for i in (j + 1, j + 2):
        for v in waist[i].data.vertices:
            v.co.y -= 0.012
        waist[i].data.update()
lids.finish()

# A continuous wrapped strap supports each knee piece over flexion.
for q, side in ((-1, "R"), (1, "L")):
    band = Ornament("Trail • knee keeper " + side, "legs." + side)

    def keeper(t, a):
        phi = t * 2 * pi
        taut = 0.0024 * cos(2 * pi * a)
        z = 0.474 + 0.014 * sin(phi + 0.33) + q * 0.006 * cos(phi)
        return V(
            (
                q * (0.106 + (0.064 + taut) * sin(phi)),
                -0.006 - (0.069 + taut) * cos(phi),
                z + 0.013 * sin(2 * pi * a),
            )
        )

    def follow(p):
        w = 0.12 + 0.55 * smooth((p.z - 0.457) / 0.103)
        return {"thigh." + side: w, "shin." + side: 1 - w}

    band.strip(29, 6, keeper, "Leather", follow, cap=False)
    # A small peaked binding follows the patella shell instead of cutting
    # a straight line across the moving joint.
    guard = piece("Patella guard " + side)
    shield = guard.data.vertices

    def tipped(t, a):
        # The 15-by-9 outer patch has a pointed upper profile.
        row = 8
        idx = 1 + 12 * t
        r0 = [v.co.copy() for v in shield[(row - 1) * 15 : row * 15]]
        r1 = [v.co.copy() for v in shield[row * 15 : (row + 1) * 15]]
        axis = sin(2 * pi * a)
        edge = cat(r0, idx / 14).lerp(cat(r1, idx / 14), 0.64 + 0.31 * axis)
        return edge + V((0, -0.001 - 0.00185 * cos(2 * pi * a), 0))

    band.strip(17, 5, tipped, "Brass", follow)
    band.finish()

# Bridge each pair of plates at two short overlapping points. Deliberately
# tuck the ends of the handcut joint into the existing inside faces.
hinges = Ornament("Trail • folded thigh hinges", "waist")
for q, start in ((-1, 8), (1, 35)):
    upper = waist[start]
    lower = waist[start + 12]

    def surface(o, row, col):
        points = [v.co.copy() for v in o.data.vertices[row * 15 : (row + 1) * 15]]
        return cat(points, col / 14)

    for column in (3.6, 10.4):

        def joint(t, a):
            turn = 2 * pi * a
            raw = column + 0.98 * cos(turn)
            # Hand-weight around a leather curl, with both ends going behind a rivet.
            p = surface(upper, 8, raw)
            r = surface(lower, 5, raw)
            normal = V((r.x - 0.102 * q, r.y, 0)).normalized()
            u = smooth(t)
            start_weight = thigh_skin(q, p, 0)
            end_weight = thigh_skin(q, r, 1)
            bend = {k: (1 - u) * w + u * end_weight[k] for k, w in start_weight.items()}
            point = p.lerp(r, u) + normal * (0.0045 * sin(turn) - 0.006 * sin(pi * t))
            return point, bend

        hinges.strip(6, 8, joint, "Darkleather", None)
hinges.finish()

# The refit is confined to the named Wayfarer items. No raw clip data,
# armor bind transforms, non-target surfaces or equipment names may drift.
added = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in before_all]
assert {o.name for o in added} == {
    "Trail • hand-cut satchel flaps",
    "Trail • folded thigh hinges",
    "Trail • knee keeper L",
    "Trail • knee keeper R",
}
dyeTargets = {
    o
    for o in kit + added
    if o.get("equip_slot") == "waist" and o.data.materials.find("Leather") >= 0
}
assert dyeTargets == {waist[i] for i in (8, 20, 35, 47)}
changed = [o for o in orig if before_all[o.name] != signature(o)]
slots = {"waist", "legs.L", "legs.R", "boots.L", "boots.R"}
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
    waistLeather=sorted(o.name for o in dyeTargets),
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
print("TRAIL GAITERS", json.dumps(audit), flush=True)
assert rig.animation_data.action == oldAct and scene.frame_current == oldFrame
rig["trail_gaiters_v1"] = True
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Oathbound-Armory.blend"), compress=True)
