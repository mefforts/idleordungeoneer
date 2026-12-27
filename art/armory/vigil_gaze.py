"""Vigil Gaze. Refine the protagonist in the Iron Vigil master.

Preserve the fitted meshes, crease topology, rig weights, all dye and material slots,
native actions, packed images and UVs except the radial remap of each existing iris.
Apply once on the Hedgeward rig.
"""

from pathlib import Path
from math import pi, sin, cos, exp
import bpy, sys, struct, hashlib, json
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("hedgeward_v1") and not rig.get("vigil_gaze_v1")
scene = bpy.context.scene
orig = [o for o in bpy.data.objects if o.type == "MESH"]
slots = {(o.get("asset_set"), o.get("equip_slot")) for o in orig}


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
    for uv in (() if not full and "Jade iris" in o.name else m.uv_layers):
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


hair = [o for o in orig if o.name.startswith("Hair • ") and "close crown" not in o.name]
face = [
    o
    for o in orig
    if any(
        tag in o.name
        for tag in (
            "Intent brow •",
            "Carved upper lash",
            "continuous craniofacial sculpture",
            "Subtle sculpted mouth opening",
            "Soft eye reflection",
            "Lower wetline",
            "Seated corneal eye",
            "Jade iris",
            "Alar recess",
        )
    )
]
targets = set([*hair, *face])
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
before = {o.name: signature(o, o not in targets) for o in orig}
oldAct = rig.animation_data.action
oldFrame = scene.frame_current
nla = [(t, t.mute) for t in rig.animation_data.nla_tracks]
for t, _ in nla:
    t.mute = True


def reset():
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    scene.frame_set(0)
    bpy.context.view_layer.update()


reset()


def clamp(t):
    return min(1, max(0, t))


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def g(x, c, w):
    return exp(-(((x - c) / w) ** 2))


# Work in millimetres around the axis of each eyelid. Bring up the inside
# corner, ease the outer slope and arch the upper lid over the pupil.
def contour(p):
    x, y, z = p * 1000
    u = abs(x)
    h = z - 1682.63 - (0.30 if x > 0 else -0.30) - 0.231 * (u - 37.5)
    band = (
        smooth((u - 5) / 9)
        * smooth((78 - u) / 18)
        * smooth((-y - 24) / 29)
        * smooth((27 - abs(h)) / 18)
    )
    lift = 1.68 - 4.04 * smooth((u - 14) / 48)
    arch = g(u, 35, 18)
    z += band * (
        lift + 0.398 * h * (0.24 + 0.76 * arch) + 0.93 * arch + 0.26 * arch * (1 if x > 0 else -1)
    )
    return V((x, y, z)) * 0.001


skull = next(o.data for o in face if "craniofacial" in o.name)
pig = skull.color_attributes["Pigment"]
for v in skull.vertices:
    x, y, z = contour(v.co) * 1000
    u = abs(x)
    near = smooth((-y - 14) / 28)
    # A longer malar plane, less pinched jaw hinge and a rounder ledge under the lip.
    x *= (
        1
        + 0.049 * g(u, 41, 32) * g(z, 1606, 31)
        + 0.043 * g(u, 27, 18) * g(z, 1585, 20)
        + 0.036 * g(u, 65, 19) * g(z, 1630, 15)
    )
    cheek = g(u, 48, 21) * g(z, 1636, 23) * near
    y -= 1.31 * cheek + 1.75 * g(u, 26, 24) * g(z, 1590, 14) * near
    y += 0.80 * g(u, 49, 22) * g(z, 1651, 13) * near
    z += 4.5 * g(u, 0, 35) * g(z, 1566, 17) * smooth((-y - 5) / 26)
    # Bridge and alar planes flow into the cheek rather than a ball on its tip.
    wing = near * g(u, 9.7, 6) * g(z, 1638, 6)
    tip = near * g(u, 0, 7) * g(z, 1640, 6)
    y += 2.18 * tip - 1.12 * wing
    z += 1.2 * tip
    y += 1.2 * near * g(u, 0, 9) * g(z, 1660, 20)
    # Cupid's bow and lower lip. Leave the corner free to follow the side-specific bones.
    smile = 2.8 * g(x, 21, 11) + 2.0 * g(x, -21, 12) - 0.4 * g(x, 0, 9)
    z += smile * near * g(z, 1611, 10)
    y += 1.0 * g(u, 0, 10) * g(z, 1606, 5) * near
    y -= 0.97 * g(u, 9, 20) * g(z, 1617, 8) * near
    # Keep a subtle warm transition at the orbital rim and nose across all complexions.
    rim = near * g(u, 37, 22) * g(z, 1670 + 0.1 * (u - 37), 3.6)
    cheekLight = near * g(u, 36, 23) * g(z, 1655, 9)
    plane = near * g(u, 0, 23) * g(z, 1611, 3)
    r, gc, b, a = pig.data[v.index].color
    pig.data[v.index].color = (
        r * (1 + 0.050 * cheekLight - 0.16 * rim - 0.11 * plane),
        gc * (1 - 0.24 * rim - 0.15 * plane + 0.13 * wing),
        b * (1 - 0.21 * rim - 0.12 * plane + 0.09 * wing),
        a,
    )
    v.co = V((x, y, z)) * 0.001
# Relax the lateral cheek and the chin shelf. Exclude the existing scar,
# orbital rims, lip groove, helmet footprint and ear attachments.
import bmesh

bm = bmesh.new()
bm.from_mesh(skull)
mov = []
for v in bm.verts:
    x, y, z = v.co * 1000
    u = abs(x)
    jaw = (
        smooth((1652 - z) / 23)
        * smooth((z - 1566) / 18)
        * smooth((u - 22) / 19)
        * smooth((80 - u) / 14)
        * smooth((24 - y) / 27)
    )
    chin = g(u, 0, 26) * g(z, 1585, 17) * smooth((1605 - z) / 9) * smooth((-y - 9) / 20)
    if not v.is_boundary and jaw + chin > 0.013:
        mov.append((v, clamp(jaw + chin)))
for kk in range(12):
    changes = []
    for v, strength in mov:
        centroid = sum((e.other_vert(v).co for e in v.link_edges), V()) / len(v.link_edges)
        changes.append((v, v.co.lerp(centroid, 0.66 * strength)))
    for v, q in changes:
        v.co = q
bm.verts.ensure_lookup_table()
for v in bm.verts:
    skull.vertices[v.index].co = v.co
bm.free()
skull.update()
surface = BVHTree.FromPolygons(
    [v.co for v in skull.vertices], [list(p.vertices) for p in skull.polygons]
)


def seat(p, offset):
    hit = surface.ray_cast(V((p.x, -0.16, p.z)), V((0, 1, 0)), 0.16)[0]
    assert hit is not None
    p.y = hit.y - offset * 0.001


for o in face:
    m = o.data
    if "craniofacial" in o.name:
        continue
    if "Alar recess" in o.name:
        for v in m.vertices:
            p = v.co
            p.x *= 0.92
            p.z += 0.00055
            seat(p, 0.45)
    elif "mouth" in o.name:
        for i in range(0, len(m.vertices), 2):
            a, b = m.vertices[i : i + 2]
            center = (a.co + b.co) * 0.5
            t = center.x / 0.0206
            for j, v in enumerate((a, b)):
                p = v.co
                p.x *= 1.14
                p.z = 0.001 * (
                    1610.67
                    + 3.7 * t * t
                    + 1.64 * t
                    + 0.74 * g(t, 0.14, 0.19)
                    - 0.52 * g(t, -0.32, 0.25)
                    + (1 - 2 * j) * (0.11 + 0.86 * (1 - abs(t) ** 1.8))
                )
                seat(p, 0.87)
    elif "Intent brow" in o.name:
        for i in range(0, len(m.vertices), 2):
            a, b = m.vertices[i : i + 2]
            c = (a.co + b.co) * 0.5
            side = 1 if c.x > 0 else -1
            t = clamp((abs(c.x) - 0.0137) / 0.051)
            for j, v in enumerate((a, b)):
                p = v.co
                level = (
                    1700.7 + 10.0 * t + 3.6 * sin(pi * t) - 8.3 * t**6 + 2.46 * side * g(t, 0.32, 0.43)
                )
                depth = 0.19 + 3.34 * (sin(pi * t) ** 0.63) * (1.25 - 0.80 * t)
                p.z = 0.001 * (level + (1 - 2 * j) * depth)
                seat(p, 0.91)
    else:
        for v in m.vertices:
            v.co = contour(v.co)
        if "margin" in o.name:
            for i in range(0, len(m.vertices), 2):
                a, b = m.vertices[i : i + 2]
                # A continuous expressive brush line through the lateral canthus.
                t = clamp((abs(a.co.x) - 0.0148) / 0.0496)
                width = 0.19 + 4.22 * (sin(pi * t) ** 0.87) * (0.39 + 1.33 * t)
                a.co.z += 0.00275 * smooth((t - 0.76) / 0.24)
                b.co = a.co + V((0, -0.00031, width * 0.001))
                a.co.y -= 0.00029
                for p in (a.co, b.co):
                    h = surface.ray_cast(V((p.x, -0.16, p.z)), V((0, 1, 0)), 0.16)[0]
                    if h is not None:
                        p.y = min(p.y, h.y - 0.00072)
        elif "wetline" in o.name:
            for v in m.vertices:
                v.co.y -= 0.00031
        elif "Seated corneal" in o.name:
            pig = m.color_attributes["Pigment"]
            for v in m.vertices:
                x, y, z = v.co * 1000
                shade = smooth((z - 1683 - 0.12 * (abs(x) - 37)) / 11)
                r, gc, b, a = pig.data[v.index].color
                pig.data[v.index].color = (
                    r * (1 - 0.27 * shade),
                    gc * (1 - 0.23 * shade),
                    b * (1.06 - 0.09 * shade),
                    a,
                )
        elif "Jade iris" in o.name:
            # Reuse the existing painted iris. Compress the central UV rings to
            # enlarge the pupil without redrawing the packed image or altering its rim.
            for uv in m.uv_layers.active.data:
                delta = uv.uv - V((0.5, 0.5))
                radius = 2 * delta.length
                uv.uv = (
                    V((0.5, 0.5))
                    + delta * (0.61 + 0.39 * smooth((radius - 0.29) / 0.71))
                    + V((0.024 if m.vertices[0].co.x > 0 else -0.024, 0.086))
                    * (1 - smooth((radius - 0.09) / 0.82))
                )
            for v in m.vertices:
                v.co.y -= 0.00022
        elif "reflection" in o.name:
            c = sum((v.co for v in m.vertices), V()) / len(m.vertices)
            for v in m.vertices:
                p = v.co
                p.x = c.x + (p.x - c.x) * 1.51 - 0.00165
                p.y -= 0.00051
                p.z = c.z + (p.z - c.z) * 1.38 - 0.00053
    m.update()


# Break the symmetry of the hairline. Each fork has a distinct destination
# and a lift toward the tip. Keep the fitted root and all nape contacts.
tips = {
    "widow peak": ((4, -5, 3), (4, -2, -8), (-5, -3, 12)),
    "right fringe": ((-4, -5, -5), (-3, -5, 1), (-6, -7, 10)),
    "right temple": ((8, -4, 6), (-4, -6, -9), (15, -5, 1)),
    "left cheek strand": ((-1, -3, -3), (4, -4, 6), (-10, -7, 9)),
    "silver part": ((7, -5, -2), (-5, -11, 13), (-6, -7, -4)),
    "swept crest": ((-6, -7, 6), (-6, -1, 14), (-7, 2, 11)),
    "right crown": ((10, -7, -8), (-1, -11, 3), (6, -2, 7)),
    "crown sweep A": ((-5, 0, 10), (-5, -5, 0), (-4, -6, 7)),
    "loose strand 3": ((-12, -17, 8),),
    "loose strand 5": ((-14, -8, 7),),
}
for o in hair:
    name = o.name.split(" • ")[1]
    free = "loose strand" in name
    parent = name.split(" split ")[0]
    group = 0 if name == parent else (1 if int(name.split()[-1]) < 0 else 2)
    offset = V(tips[parent][group]) * 0.001 if parent in tips else V()
    m = o.data
    count = 12 if free else 32
    rows = len(m.vertices) // count
    pigment = m.color_attributes["Pigment"]
    assert rows * count == len(m.vertices)
    direction = -1 if m.polygons[0].vertices[1] == count else 1
    for i in range(rows):
        t = i / (rows - 1)
        section = m.vertices[i * count : (i + 1) * count]
        c = sum((v.co for v in section), V()) / count
        for j, v in enumerate(section):
            a = direction * j * 2 * pi / count
            x, f = cos(a), sin(a)
            edge = smooth((t - 0.43) / 0.57)
            shrink = 1 - edge * (0.34 if group else 0.135)
            v.co = c + (v.co - c) * shrink + offset * edge
            if parent == "silver part" and not group:
                v.co.y -= 0.0048 * g(t, 0.58, 0.2)
            if "nape" in parent:
                continue
            # A broken band follows the flow across the brow and high crown.
            weight = smooth((f + 0.08) / 0.67)
            ridge = g(x, -0.21 + 0.3 * sin(5 * t), 0.38)
            e = weight * (g(x, 0.67, 0.095) + 0.62 * g(x, -0.62, 0.128))
            line = 0.57 + 0.058 * x - 0.073 * ridge + 0.019 * group
            lum = (0.07 + 0.93 * ridge) * g(t, line, 0.065) + 0.4 * e * g(t, line - 0.05, 0.085)
            vcol = V(pigment.data[v.index].color[:3])
            vcol *= 1 + 0.28 * weight - 0.52 * e
            if parent == "silver part":
                vcol = vcol.lerp(
                    V((0.59, 0.73, 0.92)), weight * (0.71 * lum + 0.18 * g(t, 0.66, 0.24) * ridge)
                )
            else:
                vcol = vcol.lerp(V((0.109, 0.225, 0.351)), weight * (0.5 if group else 0.94) * lum)
            pigment.data[v.index].color = (*vcol, 1)
    m.update()


reset()
assert all(before[o.name] == signature(o, o not in targets) for o in orig)
assert rigRest == {b.name: tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
assert actionHash == curves() and sorted(a.name for a in bpy.data.actions) == poses
assert slots == {
    (o.get("asset_set"), o.get("equip_slot")) for o in bpy.data.objects if o.type == "MESH"
}
assert len(hair) == 48 and len(face) == 16
audit = dict(
    retainedLocks=len(hair),
    restBones=len(rigRest),
    otherMeshesExact=len(orig) - len(targets),
    oldTopologyWeightsExact=True,
    uvRemap=sorted(o.name for o in face if "Jade iris" in o.name),
    clips=len(poses),
    actionDigest=actionHash,
    faceMeshes=len(face),
)
print("VIGIL GAZE " + json.dumps(audit), flush=True)
(out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
rig["vigil_gaze_v1"] = True
rig.animation_data.action = oldAct
for tr, mute in nla:
    tr.mute = mute
scene.frame_set(oldFrame)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Oathbound-Armory.blend"), compress=True)
