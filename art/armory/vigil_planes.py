"""Vigil. Plane, pigment and line pass on the same native adventurer."""

import bpy, sys, json
from pathlib import Path
from math import exp, sin, pi
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("vigil_gaze_v1") and len(rig.data.bones) == 213
assert not rig.get("vigil_portrait_v2")
heads = [
    o
    for o in bpy.data.objects
    if o.type == "MESH" and o.get("asset_set") == "base" and o.get("equip_slot") == "head"
]
skull = next(o for o in heads if "craniofacial" in o.name)
mouth = next(o for o in heads if "mouth opening" in o.name)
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
before = {o.name: signature(o, o not in heads) for o in orig}
original_head = len(heads)
materials = {o.name: tuple(o.data.materials) for o in orig}
oldAct = rig.animation_data.action
oldFrame = scene.frame_current


def clamp(t):
    return max(0, min(1, t))


def soft(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def mix(a, b, t):
    return a + (b - a) * t


def g(x, c, w):
    return exp(-(((x - c) / w) ** 2))


def w2(x, z, h, v, a, b):
    return g(x, h, a) * g(z, v, b)


def smile(t):
    return (
        1612.39
        + (1.93) * t * t
        + 1.48 * t
        - 0.74 * g(t, -0.35, 0.28)
        + 0.63 * g(t, 0.15, 0.21)
        + 0.54 * g(t, 0.91, 0.12)
    )


def opener(t):
    return 0.18 + 0.71 * (1 - abs(t) ** 2.31) + 0.28 * g(t, -0.14, 0.31) - 0.38 * g(t, 0.33, 0.20)


def tint(a, b, t):
    return V(a).lerp(V(b), clamp(t))


def bvh(m):
    return BVHTree.FromPolygons([v.co for v in m.vertices], [p.vertices for p in m.polygons])


# Model the transition between the jaw hinge, chin ledge and zygomatic arch.
# Keep peripheral vertices at the ears, tonsure and neck where the collars fit.
m = skull.data
pig = m.color_attributes["Pigment"]
for p in m.vertices:
    x, y, z = p.co * 1000
    u = abs(x)
    near = soft((22 - y) / 34)
    cheek = near * w2(u, z, 51, 1624, 23, 22)
    jaw = near * w2(u, z, 49, 1608, 20, 19)
    point = near * w2(u, z, 0, 1587, 28, 14)
    x *= 1 + 0.046 * jaw - 0.018 * near * w2(u, z, 55, 1656, 25, 17)
    x += 0.48 * near * g(z, 1613, 21)
    y -= 4.4 * cheek + 2.16 * jaw + 2.23 * point
    y += 1.72 * near * w2(u, z, 37, 1648, 11, 12)
    z += 3.06 * soft((39 - y) / 61) * w2(u, z, 0, 1572, 47, 27) + 3.92 * w2(y, z, -17, 1571, 19, 11)
    # Separate the small alar lobes from the bridge with a soft plane,
    # then round the angle that turns under the tip.
    near = soft((-y - 25) / 31)
    tip = near * w2(u, z, 0, 1641, 6.3, 7.7)
    wing = near * w2(u, z, 10.9, 1639, 5.3, 5.1)
    bridge = near * w2(u, z, 1, 1658, 7.5, 17.3)
    y += 1.2 * bridge - 0.71 * tip - 1.63 * wing + 0.75 * near * w2(u, z, 7, 1641, 2.9, 6)
    z -= 0.94 * tip - 0.55 * wing
    lip = near * g(u, 0, 22)
    cy = smile(max(-1, min(1, x / 22)))
    groove = lip * g(z, cy, 2.8)
    y += 0.89 * groove - 0.83 * lip * g(z, cy + 3.1, 3.1) - 0.56 * lip * g(z, cy - 4.1, 3.1)
    y += 0.62 * near * w2(u, z, 22.5, 1614, 4.4, 4.0)
    y -= 0.78 * near * w2(u, z, 5.5, 1624, 2.6, 5.5)
    # Pale temples under a cool hairline, warm circulation around the
    # upper cheeks and lids. Work in linear pigment before the player tint.
    color = V(pig.data[p.index].color[:3])
    level = 1710 - 9 * g(x, -12, 17) + 4 * sin(x * 0.108)
    shadow = soft((z - level) / 27) * soft((1793 - z) / 40)
    shadow += 0.41 * w2(u, z, 63, 1694, 17, 34)
    shadow *= near
    lid = near * g(z, 1697.71 - 0.012 * (u - 40) ** 2, 4.12) * g(u, 36, 22)
    lower = near * g(z, 1670.12 + 0.006 * (u - 32) ** 2, 5.2) * g(u, 39, 22)
    warmth = near * w2(u, z, 45 + 2 * sin(x * 0.14), 1651.4, 17.7, 9.2)
    hollow = near * w2(u, z, 47, 1621, 11, 14)
    shade = near * g(z, 1633.6 + 0.026 * u * u, 3.3) * g(u, 0, 13)
    plane = near * w2(x, z, -3.6, 1658, 2.1, 19)
    cove = near * w2(u, z, 12, 1646, 3.7, 9)
    bounce = near * w2(x, z, -3.4, 1645, 6.1, 3.48)
    under = near * w2(u, z, 7, 1603, 13, 3.7)
    color = tint(color, (0.27, 0.151, 0.158), shadow * 0.61 + lid * 0.38 + lower * 0.18)
    color = tint(color, (0.71, 0.301, 0.205), warmth * 0.406 + wing * 0.37)
    color = tint(color, (0.37, 0.184, 0.17), shade * 0.74 + under * 0.56 + cove * 0.29 + hollow * 0.12)
    color = tint(color, (0.807, 0.524, 0.376), plane * 0.47 + bounce * 0.55)
    color = tint(color, (0.704, 0.316, 0.259), lip * g(z, cy, 6) * 0.29)
    color = tint(color, (0.69, 0.421, 0.262), near * w2(x, z, -9, 1592, 14, 6) * 0.26)
    chin = soft((1601 - z) / 31) * soft((z - 1559) / 15)
    color = tint(color, (0.30, 0.186, 0.168), chin * 0.34)
    # A broken sun-kissed band, independent of the iris and skin tint.
    for h, v, r, d in [
        (-48, 1653, 1.51, 0.39),
        (-53, 1649, 1.6, 0.54),
        (-38, 1650, 1.14, 0.33),
        (-43, 1656, 1.26, 0.34),
        (44, 1651, 1.41, 0.28),
        (48, 1653, 1.27, 0.29),
        (37, 1654, 1.48, 0.34),
        (57, 1647, 1.19, 0.38),
        (-6, 1649, 1.09, 0.23),
        (11, 1654, 1.17, 0.25),
        (29, 1646, 1.26, 0.24),
    ]:
        color = tint(color, (0.34, 0.107, 0.067), w2(x, z, h, v, r, r * 0.89) * d * near * 1.43)
    pig.data[p.index].color = (*color, 1)
    p.co = V((x, y, z)) * 0.001

# Smooth only the lateral turning planes, leaving the silhouette of the lips,
# nostrils and moving eyelids under direct control.
import bmesh

bm = bmesh.new()
bm.from_mesh(m)
moving = []
for v in bm.verts:
    x, y, z = v.co * 1000
    u = abs(x)
    amount = (
        soft((u - 25) / 20)
        * soft((81 - u) / 14)
        * soft((1665 - z) / 27)
        * soft((z - 1572) / 27)
        * soft((34 - y) / 27)
    )
    amount = max(amount, 0.69 * soft((-y - 25) / 28) * w2(u, z, 0, 1589, 25, 9))
    amount = max(amount, 0.69 * soft((-y - 30) / 27) * w2(u, z, 4, 1642, 14, 10))
    amount = max(amount, 0.96 * soft((42 - y) / 53) * w2(u, z, 0, 1571, 46, 13))
    if amount > 0.014 and not v.is_boundary:
        moving.append((v, amount))
for n in range(11):
    changes = []
    for v, amount in moving:
        c = sum((e.other_vert(v).co for e in v.link_edges), V()) / len(v.link_edges)
        changes.append((v, v.co.lerp(c, 0.67 * amount)))
    for v, c in changes:
        v.co = c
for v in bm.verts:
    m.vertices[v.index].co = v.co
bm.free()
m.update()
skin = bvh(m)


def surface(x, z, depth=0, tree=None):
    p, n, face, t = (tree or skin).ray_cast(V((x * 0.001, -0.159, z * 0.001)), V((0, 1, 0)), 0.16)
    if p is None:
        return None
    p.y -= 0.001 * depth
    return p


def seat(p, depth):
    target = surface(p.x * 1000, p.z * 1000, depth)
    if target is not None:
        p.y = target.y


# Seat the old recesses in their reshaped alar wings. Retain the weight of
# every original mouth corner and the fold below the colored lip.
for o in heads:
    if "Alar recess" in o.name:
        for v in o.data.vertices:
            p = v.co
            p.x *= 1.12
            p.z += 0.00034
            seat(p, 0.26)
        o.data.update()
for i in range(0, len(mouth.data.vertices), 2):
    pair = mouth.data.vertices[i : i + 2]
    t = (pair[0].co.x + pair[1].co.x) / 0.04687
    for j, v in enumerate(pair):
        x = t * 22.2
        z = smile(t) + (1 - 2 * j) * opener(t)
        v.co = surface(x, z, 1.22)
mouth.data.update()


# The vermilion changes plane at the bow and lower roll. Sample the actual
# sculpt behind each point and retain the original corner controls.
def patch(name, source, mat, nx, ny, panel, flip=False, paint=True):
    points = []
    colors = []
    weights = []
    faces = []
    for j in range(ny):
        v = j / (ny - 1)
        for i in range(nx):
            u = i / (nx - 1)
            p, c, w = panel(u, v)
            assert p is not None, name
            points.append(p)
            colors.append(c)
            weights.append(w)
            if i and j:
                k = j * nx + i
                face = (k - nx - 1, k - nx, k, k - 1)
                faces.append(tuple(reversed(face)) if flip else face)
    m = bpy.data.meshes.new(name)
    m.from_pydata(points, [], faces)
    m.update()
    m.materials.append(mat)
    if paint:
        layer = m.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
        for v, c in zip(layer.data, colors):
            v.color = (*c, 1)
        m.color_attributes.active_color = layer
    for f in m.polygons:
        f.use_smooth = True
    m.update()
    assert not m.validate(verbose=False, clean_customdata=False)
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    o.parent = rig
    o.matrix_world = source.matrix_world
    o["equip_slot"] = "head"
    o["asset_set"] = "base"
    for label in sorted({k for row in weights for k in row.keys()}):
        group = o.vertex_groups.new(name=label)
        for i, row in enumerate(weights):
            if row.get(label, 0) > 0:
                group.add([i], row[label], "REPLACE")
    o.modifiers.new(name="Visage", type="ARMATURE").object = rig
    return o


lipwidth = 22.2
for side in [1, -1]:

    def vermilion(u, v):
        t = 2 * u - 1
        x = lipwidth * t
        arch = max(0, 1 - abs(t) ** 1.76)
        width = (
            5.25 + 2.61 * g(abs(t), 0.313, 0.18) - 1.07 * g(t, 0.03, 0.16)
            if side > 0
            else 5.76 + 0.61 * g(t, -0.31, 0.23)
        )
        span = arch * width
        z = smile(t) + side * (0.55 * opener(t) + v * (0.19 + span))
        h = 0.67 + (0.69 if side > 0 else 0.84) * sin(pi * v) * arch
        depth = h * (0.48 + 0.52 * arch) * (1 - soft((v - 0.72) / 0.28)) - 0.496 * v**5
        p = surface(x, z, depth)
        shade = V((0.404, 0.157, 0.13) if side > 0 else (0.563, 0.228, 0.164))
        shade = tint(shade, (0.47, 0.195, 0.148) if side > 0 else (0.63, 0.317, 0.242), v * 0.75)
        shade = tint(shade, (0.607, 0.348, 0.252), soft((v - 0.58) / 0.42) * 0.83)
        shade = tint(shade, (0.307, 0.084, 0.077), g(abs(t), 0.844, 0.15) * 0.44)
        if side < 0:
            glint = (
                0.8 * w2(t, v, -0.26, 0.45, 0.218, 0.12) + 0.47 * w2(t, v, 0.209, 0.42, 0.102, 0.111)
            ) * arch
            shade = tint(shade, (0.823, 0.461, 0.356), glint * 0.66)
        action = soft((abs(t) - 0.087) / 0.72) * (0.994 - 0.15 * v)
        return p, shade, {"head": 1 - action, "face.mouth." + ("R" if t > 0 else "L"): action}

    patch(
        "Carved lip roll " + ("upper" if side > 0 else "lower"),
        skull,
        m.materials[0],
        45,
        9,
        vermilion,
        side < 0,
    )

# Inked upper contour, cool scleral shadow, painted canthi and a small
# second light next to the corneal catch. Bind both reflections to the
# existing eyelid control so they vanish naturally during a blink.
for o in heads:
    name = o.name
    mesh = o.data
    s = 1 if mesh.vertices[0].co.x > 0 else -1
    side = "R" if s > 0 else "L"
    if "Intent brow" in name:
        for v in mesh.vertices:
            x, y, z = v.co * 1000
            t = clamp((abs(x) - 13.7) / 51)
            v.co.z += 0.001 * (-2.41 + 5.42 * t + 0.64 * s * g(t, 0.22, 0.34))
            seat(v.co, 0.93)
        mesh.update()
    elif "Seated corneal" in name:
        layer = mesh.color_attributes["Pigment"]
        for v in mesh.vertices:
            x, y, z = v.co * 1000
            u = abs(x)
            top = soft((z - 1683 - 0.134 * (u - 35)) / 10)
            shade = V(layer.data[v.index].color[:3])
            shade = tint(shade, (0.32, 0.346, 0.396), top * 0.46)
            shade = tint(shade, (0.657, 0.343, 0.341), 0.62 * g(u, 16, 6) + 0.33 * g(u, 57, 6))
            layer.data[v.index].color = (*shade, 1)
        mesh.update()
    elif "Carved upper lash" in name:
        for i in range(0, len(mesh.vertices), 2):
            a, b = mesh.vertices[i : i + 2]
            x, y, z = a.co * 1000
            t = clamp((abs(x) - 14.8) / 49.6)
            lift = soft((t - 0.81) / 0.19)
            a.co.x += s * 0.00214 * lift
            a.co.z += 0.00151 * lift - 0.00037 * g(t, 0.26, 0.23)
            b.co.x = a.co.x
            b.co.z += 0.00167 * lift - 0.00045 * g(t, 0.27, 0.23)
        mesh.update()

        # Keep a tapered thickness when the lid rolls shut. At full aperture
        # this lies in the original lash, while the outer hairs relax during
        # the last part of the blink instead of folding into a hairline.
        def lashes(u, v):
            j = round(u * 42) * 2
            a, b = mesh.vertices[j : j + 2]
            p = a.co.lerp(b.co, 0.16 + 0.73 * v)
            pin = 0.183 * sin(pi * u) ** 0.78 * v * (0.74 + 0.46 * u)
            p.y -= 0.00039
            return p, None, {"head": pin, "face.eye." + side: 1 - pin}

        patch("Outer eyelash fold " + side, o, mesh.materials[0], 43, 3, lashes, s < 0, False)

        # One fine, warm fold above the outer third of the socket. Its
        # taper is small enough to read as shadow instead of a second brow.
        def fold(u, v):
            x = 21.8 + 33.4 * u
            z = 1693.98 + 6.6 * sin(pi * u * 0.802) + 0.37 * s + 2 * u
            z += 0.153 * (2 * v - 1) + 1.17 * v * sin(pi * u)
            p = surface(s * x, z, 0.332)
            if p is None:
                p = surface(s * x, z + 2, 0.332)
            color = tint((0.514, 0.295, 0.211), (0.172, 0.06, 0.045), 0.74 * sin(pi * u) ** 0.6)
            return p, color, {"head": 0.73, "face.eye." + side: 0.27}

        patch("Upper lid crease " + side, skull, m.materials[0], 19, 3, fold, s < 0)
    elif "Lower wetline" in name:
        for i in range(0, len(mesh.vertices), 2):
            a, b = mesh.vertices[i : i + 2]
            u = clamp((abs(a.co.x) * 1000 - 14.8) / 45.4)
            c = (a.co + b.co) * 0.5
            a.co.z = c.z + (0.00014 + 0.00049 * g(u, 0.82, 0.19))
            b.co.z = c.z - (0.00014 + 0.00049 * g(u, 0.82, 0.19))
        mesh.update()
    elif "Soft eye reflection" in name:
        target = next(b for b in heads if "Jade iris" in b.name and b.data.vertices[0].co.x * s > 0)
        eye = bvh(target.data)
        center = sum((p.co for p in mesh.vertices), V()) / len(mesh.vertices)
        for p in mesh.vertices:
            diff = p.co - center
            x = 35.83 * s - 5.27 + diff.x * 940
            z = 1687.76 + 0.31 * s + diff.z * 714 + diff.x * 181
            hit = surface(x, z, 0.72, eye)
            if hit is None:
                hit = V((x, -67.8, z)) * 0.001
            p.co = hit
        mesh.update()

        def glint(u, v):
            x = 35.83 * s + 6.25 + (u - 0.5) * 3.28
            z = 1681.27 + 0.28 * s + 0.97 * u + (0.14 + 1.79 * sin(pi * u) ** 0.76) * (v - 0.5)
            p = surface(x, z, 0.53, eye)
            return p, None, {"face.eye." + side: 1}

        patch("Eye reflection split " + side, o, mesh.materials[0], 10, 4, glint, False, False)

# Keep the new details attached to the original bones and the existing
# materials. Verify preserved topology, skin, UVs, non-head surfaces and
# every keyframe before writing the review master.
added = [o for o in bpy.data.objects if o.type == "MESH" and o.name not in before]
assert len(added) == 8
assert all(before[o.name] == signature(o, o not in heads) for o in orig)
assert all(materials[o.name] == tuple(o.data.materials) for o in orig)
assert all(p in {m for row in materials.values() for m in row} for o in added for p in o.data.materials)
assert slot_pairs == {
    (o.get("asset_set"), o.get("equip_slot")) for o in bpy.data.objects if o.type == "MESH"
}
assert rigRest == {b.name: tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
assert sorted(a.name for a in bpy.data.actions) == poses and actionHash == curves()
for o in added:
    assert o.parent == rig and o.get("asset_set") == "base" and o.get("equip_slot") == "head"
    assert all(g.name in rig.data.bones for g in o.vertex_groups)
    for v in o.data.vertices:
        assert len(v.groups) <= 4 and abs(sum(g.weight for g in v.groups) - 1) < 0.001
audit = dict(
    oldMeshes=len(orig),
    modifiedSlot="base/head",
    otherMeshesExact=len(orig) - original_head,
    oldHeadMeshes=original_head,
    oldTopologyWeightsExact=True,
    addedSurfaces={o.name: len(o.data.vertices) for o in added},
    restBones=len(rigRest),
    clips=len(poses),
    actionDigest=actionHash,
)
(out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
print("VIGIL PLANES", json.dumps(audit), flush=True)
assert rig.animation_data.action == oldAct and scene.frame_current == oldFrame
rig["vigil_portrait_v2"] = True
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Oathbound-Armory.blend"), compress=True)
