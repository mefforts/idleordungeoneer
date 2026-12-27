"""Fit the original Burial Court garments over their animated anatomical surfaces.

Work in panel coordinates, transferring every correction to both sides of each
thick UV-identified cloth pair. Keep all existing positive weights, cuts, actions and
skeleton. The 3D cloth in the game is one skinned object, including its embroidery.
Run once on the retained native hip-clearance master in Blender 5.
"""

import bpy, math, sys, json, hashlib, struct, numpy as np
from collections import defaultdict
from math import sin, cos, exp, pi
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "overgrowth"))
import sculpt_kit as sk

scene = bpy.context.scene
out = Path(sys.argv[sys.argv.index("--") + 1])
rigs = [r for r in bpy.data.objects if r.type == "ARMATURE" and r.get("creature")]
rig = next(r for r in rigs if r["creature"] == "bone_thrall")
assert len(rigs) == 6 and len(rig.data.bones) == 44 and rig.get("hip_cloth_contact_corrective_v1")
assert not rig.get("burial_court_tailoring")
sk.COL = rig.users_collection[0]
sk.RIG = rig
sk.PREFIX = "bone_thrall"
sk.PARTS = []
parts = [o for o in rig.children_recursive if o.type == "MESH"]
apron = next(o for o in parts if "long front burial apron" in o.name.lower())
hip = next(o for o in parts if "split hip shroud" in o.name.lower())
mantle = next(o for o in parts if "over-the-shoulder funeral mantle" in o.name.lower())
belt = next(o for o in parts if "funeral belt" in o.name.lower())
panels = (apron, hip, mantle)
plate = next(o for o in parts if "broken funerary mantle plate" in o.name.lower())
clasp = next(o for o in parts if "tarnished shoulder brooch" in o.name.lower())
chase = sorted([o for o in parts if "broken plate chased line" in o.name.lower()], key=lambda o: o.name)
assert len(chase) == 2
treated = (*panels, plate, clasp, *chase)
colliders = [
    o
    for o in parts
    if any(
        s in o.name.lower()
        for s in (
            "curved femur shaft",
            "paired distal femoral condyles",
            "heavy triangular tibia",
            "independent fibula",
            "humerus with deltoid ridge",
            "separate radius",
            "separate ulna",
            "triangular shoulder blade",
            "individually curved rib",
            "scapular spine",
            "clavicle s curve",
            "patella",
            "pelvic bony ring",
            "flared iliac wing",
            "femur spherical head",
        )
    )
]
leg = [
    o
    for o in colliders
    if any(
        s in o.name.lower()
        for s in (
            "curved femur shaft",
            "paired distal femoral condyles",
            "heavy triangular tibia",
            "independent fibula",
        )
    )
]
assert len(leg) >= 8
# Original leading-row vertices inherited no group because two adjacent
# garment stations both named 'chest' and the zero-weight entry won. Keep
# every existing weight and bind only this previously unbound row.
orphan = [v.index for v in mantle.data.vertices if not v.groups]
assert len(orphan) == 40


def signature(o, full=True):
    h = hashlib.sha256()
    m = o.data
    for v in m.vertices:
        if full:
            h.update(struct.pack("<3f", *v.co))
        if o != mantle or v.index not in orphan:
            for a in v.groups:
                h.update(struct.pack("<If", a.group, a.weight))
    for p in m.polygons:
        h.update(struct.pack("<I", p.material_index))
        h.update(struct.pack("<" + "I" * len(p.vertices), *p.vertices))
    for uv in m.uv_layers:
        for d in uv.data:
            h.update(struct.pack("<2f", *d.uv))
    for g in m.materials:
        h.update(g.name.encode())
    for k in o.vertex_groups:
        h.update(k.name.encode())
    if full:
        for a in m.color_attributes:
            for v in a.data:
                h.update(struct.pack("<4f", *v.color))
    return h.digest()


orig = {
    o.name: signature(o, o not in treated)
    for r in rigs
    for o in r.children_recursive
    if o.type == "MESH"
}
allclips = sorted(
    a.name for a in bpy.data.actions if any(a.name.startswith(r["creature"] + " • ") for r in rigs)
)
clips = [bpy.data.actions[k] for k in allclips if k.startswith("bone_thrall • ")]
assert len(clips) == 3 and len(allclips) == 18
for tr in rig.animation_data.nla_tracks:
    tr.mute = True


def rest():
    rig.animation_data.action = None
    for pb in rig.pose.bones:
        pb.matrix_basis.identity()
    scene.frame_set(0)
    bpy.context.view_layer.update()


rest()


def g(x, c, w):
    return exp(-(((x - c) / w) ** 2))


def clamp(x):
    return max(0, min(1, x))


def smooth(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def weights(o, i):
    return {
        o.vertex_groups[a.group].name: a.weight for a in o.data.vertices[i].groups if a.weight > 0.00001
    }


def local(o):
    return rig.matrix_world.inverted() @ o.matrix_world


def indexed(o):
    uv = o.data.uv_layers.active.data
    v = {}
    for l in o.data.loops:
        v[l.vertex_index] = tuple(round(h, 6) for h in uv[l.index].uv)
    grid = defaultdict(list)
    for k, st in v.items():
        grid[st].append(k)
    assert all(len(v) == 2 for v in grid.values()), (
        o.name,
        len(grid),
        [(a, len(b)) for a, b in grid.items() if len(b) != 2][:5],
    )
    return {k: tuple(sorted(v)) for k, v in sorted(grid.items())}


grid = {o: indexed(o) for o in panels}
assert set(orphan) == {i for (u, t), pair in grid[mantle].items() for i in pair if t == 0.0}
initial = {o: [v.co.copy() for v in o.data.vertices] for o in panels}


def mean(o, k):
    i, j = grid[o][k]
    return local(o) @ ((o.data.vertices[i].co + o.data.vertices[j].co) * 0.5)


def move(o, k, dp):
    q = local(o).to_3x3().inverted() @ dp
    for i in grid[o][k]:
        o.data.vertices[i].co += q


def bv(o, dep=None):
    e = o.evaluated_get(dep) if dep else o
    A = rig.matrix_world.inverted() @ e.matrix_world
    vs = [A @ v.co for v in e.data.vertices]
    return (
        BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in e.data.polygons]),
        [min(v[i] for v in vs) for i in range(3)],
        [max(v[i] for v in vs) for i in range(3)],
    )


def frames():
    for action in clips:
        rig.animation_data.action = action
        if getattr(action, "slots", None):
            rig.animation_data.action_slot = action.slots[0]
        fr0, fr1 = map(round, action.frame_range)
        f = range(fr0, fr1 + 1)
        for frame in f:
            scene.frame_set(frame)
            dep = bpy.context.evaluated_depsgraph_get()
            dep.update()
            yield action, frame, dep


# A denser contact sweep complements the small fixed test used for the
# comparison between masters. All free panel vertices, not just every third.
def sweep(traces=()):
    total = deep = 0
    peak = 0.0
    poses = 0
    thread_samples = 0
    maxThreadGap = 0.0
    hits = defaultdict(int)
    nearBody = defaultdict(list)
    for a, fr, dep in frames():
        poses += 1
        R = rig.matrix_world.inverted()
        surfaces = [bv(o, dep) for o in colliders]
        for o in panels:
            e = o.evaluated_get(dep)
            A = R @ e.matrix_world
            for k, ids in grid[o].items():
                if o != mantle and k[1] < 0.15:
                    continue
                for i in ids:
                    total += 1
                    p = A @ e.data.vertices[i].co
                    d = 0.0
                    for (tree, lo, hi), body in zip(surfaces, colliders):
                        if (
                            p.x < lo[0] - 0.003
                            or p.x > hi[0] + 0.003
                            or p.y < lo[1] - 0.003
                            or p.y > hi[1] + 0.003
                            or p.z < lo[2] - 0.003
                            or p.z > hi[2] + 0.003
                        ):
                            continue
                        q, n, _, dist = tree.find_nearest(p)
                        if q is not None and (p - q).dot(n) < -0.0007:
                            d = max(d, dist)
                            if dist > 0.0007:
                                nearBody[(o.name, body.name)].append((dist, k, fr, a.name))
                    peak = max(peak, d)
                    if d > 0.004:
                        deep += 1
                        hits[o.name] += 1
        if not traces:
            continue
        meshes = {o: bv(o, dep)[0] for o in (apron, mantle)}
        for tr, samples, owner in traces:
            mesh = meshes[owner]
            e = tr.evaluated_get(dep)
            T = R @ e.matrix_world
            for j in range(len(samples)):
                center = sum((T @ e.data.vertices[j * 5 + i].co for i in range(5)), Vector()) * 0.2
                d = mesh.find_nearest(center)[3]
                thread_samples += 1
                maxThreadGap = max(maxThreadGap, d)
    rest()
    for key, pool in nearBody.items():
        print(
            "BODY CONTACT", key, len(pool), max(pool), min(r[1] for r in pool), max(r[1] for r in pool)
        )
    return dict(
        eligibleSamples=total,
        deepSamples=deep,
        deepByPanel=dict(hits),
        maxDepth=peak,
        threshold=0.004,
        fullPoseCount=poses,
        threadSamples=thread_samples,
        maxThreadGap=maxThreadGap,
    )


before = sweep()
print("NATIVE DENSE BASELINE " + json.dumps(before), flush=True)
mantle.vertex_groups["bone_thrall_chest"].add(orphan, 1.0, "REPLACE")
mantle.data.update()
assert all(
    abs(1 - sum(weights(o, v.index).values())) < 0.00011 for o in treated for v in o.data.vertices
)
beltmesh = bv(belt)[0]
# Re-seat both top edges several millimeters inside the existing belt. The
# stitched line wraps around the pelvis; the center buckle stays unobscured.
for o in (apron, hip):
    anchors = {u: mean(o, (u, t)) for u, t in grid[o] if t == 0}
    for (u, t), ids in grid[o].items():
        if t >= 0.315:
            continue
        if o == apron:
            x = 0.129 * (1 - 2 * u) - 0.004
            ray = Vector((x, -0.5, 0.960))
            q, n, ix, d = beltmesh.ray_cast(ray, Vector((0, 1, 0)), 1.0)
            if q is None or q.y > -0.052:
                q, n, ix, d = beltmesh.find_nearest(
                    Vector((x, -0.18 + 0.082 * ((x / 0.15) ** 2), 0.960))
                )
            q += Vector((0, 0.009, -0.003))
        else:
            y = 0.014 + 0.097 * (1 - u)
            q, n, ix, d = beltmesh.ray_cast(Vector((0.45, y, 0.963)), Vector((-1, 0, 0)), 1.0)
            if q is None or q.x < 0.05:
                q, n, ix, d = beltmesh.find_nearest(Vector((0.18, y, 0.960)))
            q += Vector((-0.008, 0, -0.002))
        anchor = anchors[u]
        move(o, (u, t), (q - anchor) * (1 - smooth(t / 0.315)))
    o.data.update()
# Soft rolling fabric bunched under the strap. Broad irregular pleats remain
# visible at gameplay distance. Keep the open tears and handheld broken edge.
for o in panels:
    for (u, t), ids in grid[o].items():
        p = mean(o, (u, t))
        v = 2 * u - 1
        if o == apron:
            raised = (
                g(u, 0.29 + 0.13 * t, 0.073)
                - 0.74 * g(u, 0.43 - 0.02 * t, 0.070)
                + 0.90 * g(u, 0.70 - 0.10 * t, 0.066)
                - 0.53 * g(u, 0.78 - 0.08 * t, 0.038)
            )
            skirt_sweep = 0.039 * smooth((t - 0.20) / 0.78)
            d = Vector(
                (
                    0.006 * sin(t * 5.6) * v,
                    -(0.009 * raised + 0.0035 * g(t, 0.135, 0.09)) - 0.019 * smooth((t - 0.38) / 0.44),
                    0.009 * g(u, 0.08, 0.26) * smooth((t - 0.46) / 0.47) - 0.004 * g(u, 0.50, 0.17) * t,
                )
            )
            d.x += skirt_sweep * (0.15 + 0.38 * t)
            # The leading selvage gathers inward between the knees as it falls.
            # This leaves the garment free of the knee swept volume on a long step.
            d.x -= 0.049 * g(u, 0, 0.272) * g(t, 0.461, 0.34) - 0.017 * g(u, 1, 0.23) * g(
                t, 0.675, 0.325
            )
        elif o == hip:
            raised = (
                g(u, 0.27 + 0.134 * t, 0.079)
                - 0.68 * g(u, 0.51, 0.081)
                + 0.73 * g(u, 0.76 - 0.129 * t, 0.061)
            )
            d = Vector(
                (
                    0.006 + 0.008 * raised - 0.021 * g(u, 0.04, 0.34),
                    0.015 + 0.008 * sin(3.6 * t) - 0.008 * v,
                    0.011 * v * g(t, 0.81, 0.26),
                )
            )
        else:
            raised = g(u, 0.26, 0.11) - 0.67 * g(u, 0.52, 0.13) + 0.72 * g(u, 0.68 + 0.075 * t, 0.08)
            d = Vector((-0.012 * raised, 0.011 * sin(t * 6.8) - 0.006 * raised, 0.010 * v * t))
        move(
            o,
            (u, t),
            d * smooth((t - (0.50 if o == mantle else 0.01)) / (0.42 if o == mantle else 0.25)),
        )
    o.data.update()


# Keep the original shoulder cut. Shape its upper half over the actual collar,
# acromion and scapular spine. Five longitudinal folds twist around the arm
# before gathering toward the original hanging tail. Stations are millimeters
# from the center of the rig, advancing from the brooch over the shoulder.
def mm(v):
    return Vector(v) * 0.001


shoulder = [
    [(-109, -149, 1343), (-145, -132, 1327), (-182, -122, 1319), (-219, -100, 1310), (-262, -85, 1304)],
    [(-101, -146, 1400), (-146, -126, 1392), (-190, -112, 1385), (-238, -88, 1372), (-286, -64, 1353)],
    [(-91, -78, 1461), (-134, -73, 1466), (-196, -65, 1454), (-248, -50, 1431), (-281, -37, 1394)],
    [(-86, -8, 1478), (-128, -4, 1480), (-183, -6, 1469), (-243, -3, 1453), (-281, 6, 1413)],
    [(-82, 70, 1456), (-123, 76, 1455), (-172, 78, 1453), (-236, 79, 1442), (-280, 73, 1403)],
    [(-72, 133, 1409), (-120, 139, 1410), (-170, 144, 1402), (-220, 134, 1396), (-257, 125, 1376)],
    [(-71, 158, 1349), (-114, 162, 1344), (-169, 164, 1341), (-207, 157, 1330), (-242, 148, 1318)],
    [(-77, 173, 1282), (-126, 171, 1272), (-170, 178, 1268), (-205, 168, 1255), (-228, 155, 1236)],
    [(-92, 191, 1209), (-139, 185, 1203), (-172, 189, 1195), (-202, 169, 1181), (-222, 146, 1160)],
    [(-116, 218, 1143), (-153, 201, 1136), (-193, 199, 1127), (-205, 163, 1117), (-217, 134, 1090)],
    [(-140, 253, 1086), (-178, 215, 1085), (-204, 203, 1066), (-207, 160, 1056), (-209, 112, 1032)],
]


def fall(u, t):
    rows = [sk.cat([mm(p) for p in r], u) for r in shoulder]
    pt = sk.cat(rows, t / 0.68)
    # Tension from the circular clasp softens into deeper, uneven fluting
    # below the shoulder. The two broad ridges leave a seat for the plate.
    f = (
        0.83 * g(u, 0.16 + 0.11 * t, 0.082)
        - 0.70 * g(u, 0.34 + 0.044 * t, 0.064)
        + 1.10 * g(u, 0.675 + 0.074 * t, 0.060)
        - 0.71 * g(u, 0.84 - 0.09 * t, 0.075)
    )
    crest = g(t, 0.21, 0.12)
    normal = Vector((-0.50 * u * u, 2 * smooth((t - 0.09) / 0.237) - 1, crest)).normalized()
    pt += normal * (
        f * (0.0048 + 0.010 * smooth((t - 0.245) / 0.34)) - 0.004 * g(u, 0.22, 0.14) * g(t, 0.034, 0.08)
    )
    # Turn under the loose front corner toward the brooch. The diagonal
    # break avoids a boxy sleeve where the folded panel meets the bare arm.
    pt.y -= (0.023 + 0.026 * g(u, 0.82, 0.34)) * g(t, 0.0, 0.089)
    pt.x += 0.009 * g(u, 0.94, 0.18) * g(t, 0.0, 0.095)
    pt.z += (0.023 * u - 0.027 * g(u, 0.33, 0.21) + 0.010 * g(u, 0.92, 0.08)) * g(t, 0.0, 0.102)
    pt.z -= 0.008 * g(u, 0.74, 0.11) * g(t, 0.123, 0.070)
    pt.x -= 0.007 * g(u, 0.94, 0.135) * g(t, 0.185, 0.074)
    pt.y += 0.021 * g(u, 0.33, 0.3) * g(t, 0.423, 0.12)
    pt.z += 0.017 * g(u, 0.09, 0.25) * g(t, 0.118, 0.090) + 0.013 * g(u, 0.8, 0.24) * g(t, 0, 0.064)
    return pt


for u, t in grid[mantle]:
    if t < 0.68:
        move(mantle, (u, t), (fall(u, t) - mean(mantle, (u, t))) * (1 - smooth((t - 0.534) / 0.146)))
mantle.data.update()


# Reorient the two sides to follow the new bend, retaining each individual
# original thickness. Use only front quads to avoid averaging in hem normals.
def line(o):
    pos = {ids[0]: mean(o, k) for k, ids in grid[o].items()}
    norm = {i: Vector() for i in pos}
    for face in o.data.polygons:
        if not all(i in pos for i in face.vertices):
            continue
        corners = [pos[i] for i in face.vertices]
        for j, i in enumerate(face.vertices):
            p = corners[j]
            norm[i] += (corners[(j + 1) % len(corners)] - p).cross(corners[j - 1] - p)
    inv = local(o).inverted()
    for i, j in grid[o].values():
        if norm[i].length < 1e-8:
            continue
        d = 0.5 * (initial[o][i] - initial[o][j]).length * norm[i].normalized()
        o.data.vertices[i].co = inv @ (pos[i] + d)
        o.data.vertices[j].co = inv @ (pos[i] - d)
    o.data.update()


for o in panels:
    line(o)


# Broad-phase leg tests use posed geometry. Solve rays in the vertex's posed
# bind direction, backprojecting the skin rotation exactly for the rigid
# action skeleton. The outward UV envelope then spreads each required fit
# over adjacent vertices, preventing isolated dents or spikes.
def pulled_dir(o, index, Q):
    vec = (
        Vector((1, 0.34, 0.02)).normalized() if o == hip else Vector((-0.62, -0.85, 0.035)).normalized()
    )
    ws = weights(o, index)
    qq = [Q[k] for k in ws]
    if len(qq) == 1:
        return qq[0] @ vec
    vals = list(ws.values())
    return (
        Quaternion(
            tuple(
                sum((1 if q.dot(qq[0]) >= 0 else -1) * w * q[i] for q, w in zip(qq, vals))
                for i in range(4)
            )
        ).normalized()
        @ vec
    )


def envelope(o, targets):
    if not targets:
        return
    # cap the slope of a panel correction instead of averaging out the largest
    # collision. The result remains a connected broad fold with a smooth crown.
    keys = list(grid[o])
    g0 = np.asarray(keys, float)
    b = np.asarray(list(targets), float)
    mag = np.asarray(list(targets.values()))
    dx = (g0[:, None, :] - b[None, :, :]) / np.asarray((0.19, 0.224) if o == hip else (0.142, 0.17))
    fall = np.exp(-0.74 * np.sum(dx * dx, axis=2))
    strength = np.max(mag[None, :] * fall, axis=1)
    for k, s in zip(keys, strength):
        if s < 0.00003:
            continue
        d = (
            Vector((1, 0.34, 0.02)).normalized()
            if o == hip
            else Vector((-0.62, -0.85, 0.035)).normalized()
        )
        move(o, k, d * min(0.058, float(s)) * smooth((k[1] - 0.035) / 0.216))
    o.data.update()


for iteration in range(4):
    need = {o: {} for o in (hip, apron)}
    for a, fr, dep in frames():
        surfaces = [bv(o, dep) for o in leg]
        Q = {
            b.name: (b.matrix @ b.bone.matrix_local.inverted()).to_quaternion() for b in rig.pose.bones
        }
        R = rig.matrix_world.inverted()
        for o in (hip, apron):
            e = o.evaluated_get(dep)
            A = R @ e.matrix_world
            for k, ids in grid[o].items():
                if k[1] < 0.15:
                    continue
                for i in ids:
                    p = A @ e.data.vertices[i].co
                    for tree, lo, hi in surfaces:
                        if (
                            p.x < lo[0] - 0.003
                            or p.x > hi[0] + 0.003
                            or p.y < lo[1] - 0.003
                            or p.y > hi[1] + 0.003
                            or p.z < lo[2] - 0.003
                            or p.z > hi[2] + 0.003
                        ):
                            continue
                        q, n, _, d = tree.find_nearest(p)
                        if q is None or (p - q).dot(n) > -0.0004:
                            continue
                        direction = pulled_dir(o, i, Q)
                        outside = p + direction * 0.16
                        hit = tree.ray_cast(outside, -direction, 0.17)[0]
                        depth = max(d, (hit - p).dot(direction)) if hit is not None else d
                        need[o][k] = max(need[o].get(k, 0), depth + 0.0042)
    print(
        "NATIVE CLOTH FIT",
        iteration,
        [(o.name, len(d), max(d.values(), default=0)) for o, d in need.items()],
        flush=True,
    )
    rest()
    if not any(need.values()):
        break
    for o, target in need.items():
        envelope(o, target)
        line(o)
# Dye shift into black mulberry and tarnished ochre. The hand-guided threads
# added below sit on top of this mapped pigment, never a substituted sprite.
for o in panels:
    c = o.data.color_attributes["Pigment"]
    assert c.domain == "POINT"
    for (u, t), ids in grid[o].items():
        edge = min(u, 1 - u)
        band = g(edge, 0.072, 0.029)
        seam = g(edge, 0.015, 0.030)
        hem = smooth((t - 0.74) / 0.23)
        dust = g(t, 0.93, 0.125)
        folds = (
            0.97
            + 0.08 * cos(12.4 * u + t * 2.26)
            + 0.12 * g(u, 0.29 + 0.12 * t, 0.067)
            - 0.17 * g(u, 0.45 - 0.08 * t, 0.071)
        )
        for i in ids:
            old = c.data[i].color[:3]
            dye = sk.mix("#30192f" if o == hip else "#421d33", "#732f3c", 0.23 + 0.30 * t)
            base = sk.mix(old, dye, 0.57)
            base = sk.mix(base, "#92734c", 0.41 * seam + 0.25 * band)
            base = sk.mix(base, "#292231", 0.32 * hem)
            if o == mantle:
                ridge = g(u, 0.20 + 0.07 * t, 0.080) + 0.55 * g(u, 0.69 + 0.10 * t, 0.071)
                turn = g(u, 0.30, 0.10) * g(t, 0.06, 0.09)
                base = sk.mix(base, "#303555", 0.16 + 0.31 * ridge)
                base = sk.mix(
                    base,
                    "#b58959",
                    0.47 * g(u, 0.054, 0.028) + 0.57 * g(u, 0.956, 0.021) + 0.50 * g(t, 0.015, 0.029),
                )
                base = sk.grade(base, 0.91 + 0.21 * ridge - 0.37 * turn + 0.10 * g(t, 0.19, 0.051))
            if o == hip:
                base = sk.mix(base, "#987047", 0.40 * g(u, 0.132, 0.031) + 0.25 * g(u, 0.864, 0.030))
            c.data[i].color = (*sk.grade(base, folds * (1 - 0.19 * dust)), 1)
    o.data.update()
# Every set of UV coordinates belongs to both faces of the original cloth.
# Interpolate only the outside face. The existing wear, holes and seams remain.
mat = next(m for m in bpy.data.materials if "hand burnished bronze" in m.name.lower())


def outer_surface(o, desired, force=None):
    uv = {i: k for k, ids in grid[o].items() for i in ids}
    A = local(o)
    coord = {v.index: A @ v.co for v in o.data.vertices}
    order = (
        1 if sum((coord[ids[1]] - coord[ids[0]]).dot(desired) for ids in grid[o].values()) > 0 else 0
    )
    if force is not None:
        order = force
    selected = {v[order] for v in grid[o].values()}
    opposite = {v[order]: v[1 - order] for v in grid[o].values()}
    m = o.data
    m.calc_loop_triangles()
    triangles = []
    for tri in m.loop_triangles:
        a, b, c = tri.vertices
        if a not in selected or b not in selected or c not in selected:
            continue
        x, y = uv[a]
        bx, by = uv[b][0] - x, uv[b][1] - y
        cx, cy = uv[c][0] - x, uv[c][1] - y
        det = bx * cy - by * cx
        if abs(det) > 1e-10:
            triangles.append((x, y, bx, by, cx, cy, det, (a, b, c)))

    def sample(u, t):
        for x, y, bx, by, cx, cy, det, ids in triangles:
            if abs(x - u) > 0.11 or abs(y - t) > 0.07:
                continue
            B = ((u - x) * cy - (t - y) * cx) / det
            C = ((t - y) * bx - (u - x) * by) / det
            if min(B, C, 1 - B - C) < -1e-5:
                continue
            p = Vector()
            n = Vector()
            skin = defaultdict(float)
            for idx, w in zip(ids, (1 - B - C, B, C)):
                p += coord[idx] * w
                n += (coord[idx] - coord[opposite[idx]]) * w
                for key, value in weights(o, idx).items():
                    skin[key.removeprefix("bone_thrall_")] += w * value
            n.normalize()
            return p, n, dict(skin)
        return None

    return sample


# Refit the retained bronze parts to the cloth. The nine-sided broken plate,
# both original chased paths and the circular clasp keep their mesh layout
# and vertex weights. Wrap them around the new convex shoulder seat.
seat = outer_surface(mantle, Vector((0, 0, 1)), 1)
# The drop-shaped fastening follows the two radii of the cloth so
# both sides of the gold rim remain above the rolled edge. Its back lip
# sits against the mantle with the same chest binding.
for v in clasp.data.vertices:
    d = local(clasp) @ v.co - Vector((-0.151, -0.109, 1.365))
    p, n, _ = seat(0.282 - d.x * 4.69, 0.054 + d.z * 0.82)
    v.co = local(clasp).inverted() @ (p + n * (0.0075 - d.y))
clasp.data.update()
outline = [
    (-0.28, 0.04),
    (-0.21, 0.18),
    (0.06, 0.23),
    (0.26, 0.10),
    (0.25, -0.13),
    (0.07, -0.19),
    (-0.03, -0.10),
    (-0.19, -0.24),
    (-0.29, -0.10),
]


def mount(a, b, h):
    p, n, _ = seat(0.656 + a, 0.165 + b * 0.395)
    return p + n * h, n


assert len(plate.data.vertices) == 108
for k, v in enumerate(plate.data.vertices):
    layer = k // 54
    ring = k % 54 // 9
    f = 0.02 + 0.98 * ring / 5
    x, y = outline[k % 9]
    h = 0.0010 if layer else 0.008 + 0.009 * (1 - f * f)
    v.co = local(plate).inverted() @ mount(x * f, y * f, h)[0]
    # A dark lacquered shell, a worn bronze lip and asymmetric oxidation on
    # the broken tip. The original raised chasing stays warm against it.
    rim = clamp(0.93 * g(f, 1, 0.127) + 0.21 * g(f, 0.77, 0.10))
    c = sk.mix("#332633", "#3c5253", 0.38 + 0.30 * sin((k % 9) * 1.3))
    c = sk.mix(c, "#bd9257", rim)
    c = sk.mix(c, "#73a993", (0.46 if k % 9 in (3, 7) else 0.0) * f * f)
    plate.data.color_attributes["Pigment"].data[k].color = (*sk.grade(c, 0.75 if layer else 1.03), 1)
plate.data.update()
for ob, route in zip(
    chase,
    [
        [(-0.14, 0.09), (0, 0.14), (0.14, 0.05)],
        [(-0.16, 0.015), (-0.06, -0.06), (0.04, 0.025), (0.13, -0.04)],
    ],
):
    points = []
    for p, q in zip(route[:-1], route[1:]):
        for j in range(8):
            a, b = [(x * (8 - j) + y * j) / 8 for x, y in zip(p, q)]
            points.append(mount(a, b, 0.018 - 0.009 * ((a / 0.27) ** 2 + (b / 0.22) ** 2)))
    assert len(ob.data.vertices) == 7 * len(points)
    for i, (p, n) in enumerate(points):
        v = (points[min(i + 1, len(points) - 1)][0] - points[max(i - 1, 0)][0]).normalized()
        lateral = v.cross(n).normalized()
        outer = lateral.cross(v).normalized()
        for j in range(7):
            a = j * 2 * pi / 7
            ob.data.vertices[i * 7 + j].co = local(ob).inverted() @ (
                p
                + (0.00175 if i in (0, len(points) - 1) else 0.00275)
                * (lateral * sin(a) + outer * cos(a))
            )
    ob.data.update()
sample = outer_surface(apron, Vector((0, -1, 0)))
traces = []


def braid(name, xy, rad, color, lining="#52342a", owner=apron):
    # Gilt wrapped cord with a slightly flattened cross section. Taper the
    # tips and wrap around corners through successive surface samples.
    sampler = sample if owner == apron else seat
    uv = []
    for p, q in zip(xy[:-1], xy[1:]):
        length = math.hypot(
            (p[0] - q[0]) * (0.31 if owner == apron else 0.20),
            (p[1] - q[1]) * (0.45 if owner == apron else 1.16),
        )
        n = max(1, math.ceil(length / 0.009))
        for i in range(n):
            u = p[0] + (q[0] - p[0]) * (i / n)
            t = p[1] + (q[1] - p[1]) * (i / n)
            uv.append((u, t))
    uv.append(xy[-1])
    samples = [sampler(*q) for q in uv]
    assert all(s is not None for s in samples), (name, [q for q, s in zip(uv, samples) if s is None])
    vs = []
    ws = []
    cs = []
    uvs = []
    fs = []
    npart = 5
    for i, (p, n, w) in enumerate(samples):
        v = (samples[min(i + 1, len(samples) - 1)][0] - samples[max(i - 1, 0)][0]).normalized()
        cross = n.cross(v).normalized()
        normal = v.cross(cross).normalized()
        assert cross.length > 0.95
        length = min(i, len(samples) - 1 - i)
        f = 0.46 + 0.54 * smooth(length / 1.8)
        center = p + normal * 0.00085
        for j in range(npart):
            a = 2 * pi * j / npart
            vs.append(tuple(center + cross * (rad * f * sin(a)) + normal * (rad * 0.58 * f * cos(a))))
            ws.append(w)
            cs.append(sk.mix(lining, color, clamp(0.64 + 0.40 * cos(a))))
            uvs.append((j / npart, i / (len(samples) - 1)))
        if i > 0:
            for j in range(npart):
                a = (i - 1) * npart + j
                b = (i - 1) * npart + (j + 1) % npart
                fs.append((a, b, b + npart, a + npart))
    fs.extend([tuple(reversed(range(npart))), tuple(range(len(vs) - npart, len(vs)))])
    ob = sk.mesh("Warden burial thread " + name, vs, fs, mat, ws, cs, uvs, closed=True)
    ob["fitted_finish"] = True
    traces.append((ob, samples, owner))


# A broken-wing censer. Its reversed taper echoes the skull, with offset
# forked plumes and a jade drop visually tied to the re-seated soul eyes.
for sign in (-1, 1):

    def pair(key, path, r, col):
        braid(key + (" east" if sign > 0 else " west"), [(0.5 + sign * x, y) for x, y in path], r, col)

    pair(
        "censer frame",
        [
            (0.015, 0.125),
            (0.053, 0.190),
            (0.154, 0.240),
            (0.106, 0.314),
            (0.062, 0.330),
            (0.006, 0.461),
        ],
        0.00305,
        "#d1a05d",
    )
    pair(
        "split pinion",
        [
            (0.047, 0.296),
            (0.069, 0.221),
            (0.183, 0.186),
            (0.248, 0.125),
            (0.219, 0.235),
            (0.168, 0.292),
        ],
        0.00265,
        "#b38b50",
    )
    pair(
        "torn feather",
        [
            (0.136, 0.337),
            (0.198, 0.316),
            (0.256, 0.250),
            (0.231, 0.356),
            (0.135, 0.415),
            (0.076, 0.533),
        ],
        0.0022,
        "#98703e",
    )
    pair(
        "outer woven seam",
        [(0.380, 0.108), (0.380, 0.232), (0.389, 0.406), (0.379, 0.549), (0.35, 0.648)],
        0.00155,
        "#8d6646",
    )
braid(
    "soul shard",
    [(0.500, 0.194), (0.468, 0.253), (0.495, 0.318), (0.541, 0.252), (0.504, 0.207)],
    0.0034,
    "#80c5a7",
    "#264a43",
)
braid(
    "falling shard",
    [(0.493, 0.466), (0.48, 0.526), (0.502, 0.582), (0.521, 0.523), (0.505, 0.483)],
    0.0023,
    "#b69357",
)
braid(
    "mantle inner piping",
    [(0.01, 0.030), (0.085, 0.024), (0.102, 0.130), (0.12, 0.232), (0.106, 0.32)],
    0.0024,
    "#ca9d61",
    owner=mantle,
)
braid(
    "mantle turned corner",
    [(0.497, 0.019), (0.65, 0.019), (0.83, 0.067), (0.936, 0.042), (0.912, 0.142)],
    0.0026,
    "#ba864e",
    owner=mantle,
)
after = sweep(traces)
maxThreadGap = after["maxThreadGap"]
assert (
    before["eligibleSamples"] == after["eligibleSamples"]
    and before["fullPoseCount"] == after["fullPoseCount"]
)
assert after["deepSamples"] < before["deepSamples"] * 0.01
for r in rigs:
    for o in r.children_recursive:
        if o.type != "MESH" or o in sk.PARTS:
            continue
        assert o.name in orig and orig[o.name] == signature(o, o not in treated), o.name
assert all(len(r.animation_data.nla_tracks) == 3 for r in rigs)
anchors = [beltmesh.find_nearest(mean(o, k))[3] for o in (hip, apron) for k in grid[o] if k[1] == 0.0]
displacement = {
    o.name: max((v.co - initial[o][v.index]).length for v in o.data.vertices) for o in panels
}
thickness = max(
    abs((o.data.vertices[i].co - o.data.vertices[j].co).length - (initial[o][i] - initial[o][j]).length)
    for o in panels
    for i, j in grid[o].values()
)
print("THICKNESS & GAP", thickness, maxThreadGap, flush=True)
assert thickness < 1e-6 and maxThreadGap < 0.005
assert all(weights(mantle, i) == {"bone_thrall_chest": 1.0} for i in orphan)
audit = dict(
    comparisonSource="9567e5dde4738eaed022097dae2b4c1118202e4c",
    before=before,
    **after,
    frontAndReverseThicknessError=thickness,
    otherMeshesExact=len(orig) - len(treated),
    otherCreaturesExact=5,
    retainedClips=len(allclips),
    bones=len(rig.data.bones),
    originalTopologyUVExact=True,
    existingPositiveWeightsExact=True,
    orphanLeadingRowBoundToChest=len(orphan),
    refittedFastenings=len(treated) - 3,
    threadMeshes=len(traces),
    threePanelVertices=sum(len(o.data.vertices) for o in panels),
    maxDisplacement=displacement,
    anchorSamples=len(anchors),
    maxAnchorSurfaceDistance=max(anchors)
)
print("NATIVE BURIAL COURT AUDIT " + json.dumps(audit), flush=True)
rig["burial_court_tailoring"] = True
bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=True)
