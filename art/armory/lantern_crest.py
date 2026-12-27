"""Lantern Crest. Refit Oathbound's complete hair and face rig in-place.
Native locks, their split meshes and all expression bindings are retained.
Run once on the d471718 Ashen Recurve master, inside Blender."""

from pathlib import Path
from collections import defaultdict
from math import pi, sin, cos, exp, sqrt, atan2
import bpy, sys, math, struct, hashlib, json
from mathutils import Vector as V, Quaternion as Q

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("ashen_recurve_v1") and not rig.get("lantern_crest_v1")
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


hair = [o for o in orig if o.name.startswith("Hair • ") and "close crown" not in o.name]
crown = next(o for o in orig if "Hair • close crown" in o.name)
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
            "Pinna •",
            "Alar recess",
        )
    )
]
targets = set([*hair, crown, *face])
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


def cat(pts, t):
    t = clamp(t) * (len(pts) - 1)
    i = min(len(pts) - 2, int(t))
    f = t - i
    a, b, c, d = [pts[max(0, min(len(pts) - 1, k))] for k in (i - 1, i, i + 1, i + 2)]
    return 0.5 * (
        2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f**3
    )


def rgb(hex):
    return V([((int(hex[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in [0, 2, 4]])


# Crown-to-tip contours in millimeters. Each crest has an independently
# authored fall, lateral width and ridge thickness. Shorter volumes preserve
# the offset part and frame the free ear. Longer locks carry the silhouette.
P = {
    "widow peak": [
        (16, 8, 1810, 7, 9),
        (13, -26, 1824, 23, 14),
        (6, -66, 1796, 29, 16),
        (-3, -91, 1758, 32, 15),
        (-17, -92, 1732, 17, 8),
        (-44, -84, 1703, 0.8, 0.65),
    ],
    "silver part": [
        (22, 8, 1812, 8, 8),
        (-5, -24, 1834, 18, 13),
        (-34, -63, 1806, 26, 14),
        (-53, -99, 1770, 27, 14),
        (-74, -96, 1734, 15, 8),
        (-87, -77, 1691, 0.7, 0.45),
    ],
    "silver underside": [
        (12, -2, 1808, 11, 7),
        (-8, -49, 1817, 17, 9),
        (-30, -77, 1789, 23, 11),
        (-37, -84, 1748, 21, 9),
        (-64, -84, 1709, 0.6, 0.5),
    ],
    "swept crest": [
        (15, 11, 1811, 6, 8),
        (-22, -6, 1845, 29, 18),
        (-66, -31, 1825, 35, 21),
        (-105, -52, 1788, 30, 15),
        (-127, -52, 1754, 14, 8),
        (-139, -38, 1735, 0.5, 0.6),
    ],
    "left temple": [
        (-24, 11, 1808, 7, 7),
        (-69, -11, 1816, 22, 14),
        (-90, -35, 1779, 25, 13),
        (-101, -46, 1733, 18, 10),
        (-96, -55, 1706, 10, 6),
        (-101, -60, 1685, 0.6, 0.5),
    ],
    "left cheek strand": [
        (-58, 14, 1780, 8, 9),
        (-85, -10, 1753, 24, 13),
        (-85, -31, 1714, 18, 11),
        (-80, -40, 1678, 11, 6),
        (-67, -49, 1659, 0.5, 0.4),
    ],
    "right fringe": [
        (17, 1, 1813, 8, 10),
        (41, -32, 1827, 26, 16),
        (53, -62, 1795, 25, 14),
        (51, -77, 1759, 22, 11),
        (36, -82, 1733, 14, 8),
        (13, -78, 1717, 0.6, 0.5),
    ],
    "right temple": [
        (30, 14, 1812, 10, 8),
        (65, -11, 1825, 21, 13),
        (81, -42, 1791, 27, 17),
        (87, -52, 1754, 24, 13),
        (79, -55, 1708, 14, 10),
        (54, -63, 1678, 0.7, 0.55),
    ],
    "right crown": [
        (17, 14, 1817, 10, 8),
        (66, 15, 1840, 26, 17),
        (105, 9, 1818, 32, 17),
        (121, 10, 1786, 28, 15),
        (121, 31, 1753, 14, 8),
        (131, 59, 1746, 0.9, 0.5),
    ],
    "crown sweep A": [
        (17, 16, 1810, 7, 10),
        (-19, 33, 1848, 25, 16),
        (-71, 44, 1834, 35, 21),
        (-103, 40, 1793, 34, 20),
        (-121, 21, 1764, 15, 10),
        (-141, 35, 1754, 0.7, 0.6),
    ],
    "crown sweep B": [
        (14, 20, 1819, 8, 10),
        (48, 56, 1831, 22, 13),
        (82, 87, 1809, 26, 17),
        (102, 79, 1772, 23, 15),
        (119, 57, 1758, 13, 9),
        (128, 62, 1766, 0.6, 0.5),
    ],
    "left nape": [
        (-21, 42, 1786, 18, 16),
        (-58, 82, 1780, 38, 22),
        (-84, 79, 1727, 42, 23),
        (-87, 63, 1680, 36, 17),
        (-105, 27, 1651, 0.7, 0.5),
    ],
    "right nape": [
        (42, 55, 1795, 12, 10),
        (69, 78, 1784, 36, 20),
        (85, 75, 1731, 44, 22),
        (92, 63, 1686, 38, 16),
        (103, 43, 1659, 0.6, 0.5),
    ],
    "center nape": [
        (8, 78, 1784, 11, 8),
        (-1, 112, 1769, 48, 22),
        (-9, 116, 1726, 51, 19),
        (12, 118, 1680, 44, 16),
        (3, 107, 1640, 23, 9),
        (-17, 95, 1616, 0.7, 0.45),
    ],
}
# The secondary shapes leave the parent crest in independent directions,
# opening narrow notches between tips at the outline.
ends = {
    "widow peak": [(-14, -90, 1716), (-54, -87, 1717)],
    "silver part": [(-62, -87, 1704), (-108, -67, 1719)],
    "silver underside": [(-37, -89, 1726), (-54, -81, 1709)],
    "swept crest": [(-110, -73, 1713), (-143, -31, 1755)],
    "left temple": [(-116, -34, 1697), (-84, -46, 1689)],
    "left cheek strand": [(-74, -30, 1646), (-89, -22, 1661)],
    "right fringe": [(25, -81, 1730), (59, -69, 1701)],
    "right temple": [(75, -25, 1664), (86, -25, 1680)],
    "right crown": [(119, -11, 1711), (136, 46, 1751)],
    "crown sweep A": [(-131, 52, 1724), (-113, 4, 1775)],
    "crown sweep B": [(115, 94, 1730), (77, 108, 1700)],
    "center nape": [(-46, 98, 1624), (52, 91, 1628)],
    "left nape": [(-94, 43, 1640), (-49, 89, 1622)],
    "right nape": [(104, 33, 1649), (66, 85, 1631)],
}
whisps = [
    [
        (14, 4, 1813, 5, 5),
        (-6, 17, 1861, 8, 5),
        (-54, 11, 1881, 6, 4),
        (-99, -1, 1864, 4.3, 2.5),
        (-117, 3, 1837, 0.35, 0.28),
    ],
    [
        (23, 20, 1813, 5, 6),
        (55, 31, 1864, 9, 6),
        (98, 47, 1850, 6.2, 4),
        (139, 37, 1834, 4, 2.2),
        (153, 31, 1846, 0.42, 0.29),
    ],
    [
        (15, -8, 1816, 6, 4),
        (29, -44, 1844, 9, 6),
        (49, -80, 1811, 9, 5),
        (44, -96, 1763, 5, 3),
        (17, -90, 1736, 0.33, 0.28),
    ],
    [
        (-44, -28, 1805, 5, 6),
        (-98, -25, 1817, 8, 6),
        (-137, -24, 1781, 6, 4),
        (-143, -31, 1747, 3, 2),
        (-132, -43, 1738, 0.4, 0.25),
    ],
    [(24, 16, 1810, 4, 5), (32, 1, 1850, 8, 5), (26, -6, 1871, 4, 3), (14, -12, 1879, 0.4, 0.3)],
    [
        (3, 53, 1804, 6, 5),
        (12, 99, 1827, 13, 9),
        (53, 129, 1793, 12, 8),
        (66, 142, 1740, 7, 4),
        (92, 133, 1725, 0.4, 0.3),
    ],
]
axes = {}
nChanged = 0
extent = []


def crown_frame(path, t):
    pts = [V(a[:3]) * 0.001 for a in path]
    c = cat(pts, t)
    tangent = (cat(pts, t + 0.001) - cat(pts, t - 0.001)).normalized()
    n = c - V((0, 0.012, 1.717))
    n -= tangent * tangent.dot(n)
    if n.length < 0.001:
        n = V((0, -1, 0))
        n -= tangent * tangent.dot(n)
    n.normalize()
    side = n.cross(tangent).normalized()
    return c, tangent, n, side


for o in sorted(hair, key=lambda ob: ob.name):
    name = o.name.split(" • ")[1]
    free = "loose strand" in name
    split = " split " in name
    parent = name.split(" split ")[0]
    path = whisps[int(name[-1]) - 1] if free else P[parent]
    m = o.data
    pig = m.color_attributes["Pigment"]
    count = 12 if free else 32
    rows = len(m.vertices) // count
    assert len(m.vertices) == rows * count
    direction = -1 if m.polygons[0].vertices[1] == count else 1
    sign = int(name.split()[-1]) if split else 0
    oldNormal = None
    for i in range(rows):
        t = i / (rows - 1)
        c, tangent, n, side = crown_frame(path, t)
        if oldNormal is not None:
            # Parallel transport through any inflection where a radial frame alone
            # could turn inside out near the whorl.
            transport = last.rotation_difference(tangent) @ oldNormal
            if n.dot(transport) < 0:
                n.negate()
            n = transport.lerp(n, 0.34).normalized()
            side = n.cross(tangent).normalized()
        oldNormal = n
        last = tangent
        width = max(0.0003, 0.001 * cat([q[3] for q in path], t))
        depth = max(0.00024, 0.001 * cat([q[4] for q in path], t))
        roll = 0.29 * sin(3.85 * t - 0.4) + 0.21 * sign
        side = Q(tangent, roll) @ side
        n = Q(tangent, roll) @ n
        if split:
            finish = V(ends[parent][(sign + 1) // 2]) * 0.001
            drift = finish - V(path[-1][:3]) * 0.001
            extension = smooth((t - 0.45) / 0.55)
            c += side * sign * width * (0.48 - 0.14 * extension) + n * depth * 0.19 + drift * extension
            width = width * (0.57 if sign < 0 else 0.63)
            depth = depth * 0.65
        silver = "silver part" == parent
        # Split graphite shadows, steel-blue planes and a narrow bouncing edge.
        # Tinting in the runtime remains multiplicative using the same material.
        for j in range(count):
            a = direction * j * 2 * pi / count
            x = cos(a)
            f = sin(a)
            ridgeline = -0.21 + 0.22 * sin(pi * t)
            edge = abs(x)
            cut = 1 - 0.19 * g(x, 0.52, 0.072) - 0.102 * g(x, -0.67, 0.10)
            z = (f**0.7) * (0.89 + 0.25 * g(x, ridgeline, 0.16)) * cut if f > 0 else f * 0.76
            p = c + side * (width * x) + n * (depth * z)
            m.vertices[i * count + j].co = p
            extent.append(p)
            nChanged += 1
            broad = (0.91 + 0.14 * sin(6.5 * t + sign * 0.55)) * (
                0.36 + 0.64 * smooth((f + 0.48) / 1.25)
            )
            high = 0.10 + 0.83 * g(x, ridgeline, 0.35) * g(t, 0.48 + 0.05 * sign, 0.23)
            trace = g(x, 0.34, 0.074) * g(t, 0.56, 0.21)
            ink = 0.30 * g(edge, 0.99, 0.09) + 0.50 * g(x, 0.53, 0.075) + 0.26 * g(x, -0.70, 0.065)
            sat = 0.94 * smooth((f + 0.18) / 0.79)
            tone = rgb("080e1c").lerp(rgb("162337"), clamp(broad * (1 - 0.78 * ink)))
            tone = tone.lerp(rgb("406885"), sat * clamp(0.37 * high + 0.62 * trace))
            if silver:
                pale = (
                    g(x, -0.16, 0.68)
                    * smooth((t - 0.19) / 0.30)
                    * (1 - 0.48 * smooth((t - 0.84) / 0.16))
                )
                tone = tone.lerp(rgb("92afca"), sat * pale * (0.37 if split else 0.86))
            if free:
                tone *= 1.31
            if split:
                tone *= 0.79
            pigment = (
                tone * (0.58 + 0.42 * smooth((t - 0.035) / 0.2)) * (1 - 0.29 * smooth((t - 0.79) / 0.2))
            )
            pig.data[i * count + j].color = (*pigment, 1)
    m.update()
assert len(hair) == 48 and nChanged == 36440
for i, v in enumerate(crown.data.vertices):
    p = v.co
    p.x *= 1 + 0.038 * smooth((p.z - 1.68) / 0.10)
    p.z += 0.006 * smooth((p.z - 1.72) / 0.09)
    p.z -= 0.040 * smooth((p.y - 0.026) / 0.061) * (1 - smooth((p.z - 1.662) / 0.075))
    attr = crown.data.color_attributes["Pigment"]
    attr.data[i].color = (*rgb("111a2b"), 1)
crown.data.update()
# Retain the live eye and mouth controls. Strengthen the upper ink line,
# outer flick, and slightly asymmetric expression at playing distance.
for o in face:
    m = o.data
    if "lash margin" in o.name or "Intent brow" in o.name:
        brow = "Intent brow" in o.name
        for i in range(0, len(m.vertices), 2):
            a, b = m.vertices[i : i + 2]
            c = (a.co + b.co) * 0.5
            u = clamp((abs(c.x) - 0.014) / 0.046)
            edge = smooth((u - 0.77) / 0.23)
            side = -1 if c.x < 0 else 1
            if brow:
                offset = V((0, -0.00066, -0.0019 + 0.0018 * u + 0.00075 * side))
                thick = 1.17 + 0.14 * g(u, 0.32, 0.18)
            else:
                offset = V(
                    (
                        side * 0.0042 * edge,
                        -0.00051 + 0.00018 * edge,
                        0.0031 * edge - 0.00067 * g(u, 0.38, 0.31),
                    )
                )
                thick = 1.34 + 0.32 * g(u, 0.69, 0.32)
            for v in (a, b):
                v.co = c + offset + (v.co - c) * thick
    elif "reflection" in o.name:
        center = sum((v.co for v in m.vertices), V()) / len(m.vertices)
        for v in m.vertices:
            v.co = center + (v.co - center) * 1.27
    elif "Pinna" in o.name:
        pig = m.color_attributes.get("Pigment")
        if pig:
            for i, v in enumerate(m.vertices):
                c = pig.data[i].color
                warmth = 0.28 + 0.34 * g(v.co.z, 1.648, 0.011)
                pig.data[i].color = (
                    c[0] * (1 - 0.11 * warmth),
                    c[1] * (1 - 0.52 * warmth),
                    c[2] * (1 - 0.56 * warmth),
                    1,
                )
    elif "mouth" in o.name or "Alar recess" in o.name:
        continue
    else:
        for v in m.vertices:
            p = v.co
            x, y, z = p
            u = abs(x)
            cheek = g(u, 0.049, 0.021) * g(z, 1.648, 0.016) * smooth((-y - 0.018) / 0.046)
            chin = g(u, 0, 0.029) * g(z, 1.582, 0.020) * smooth((-y - 0.014) / 0.038)
            jaw = g(u, 0.052, 0.033) * g(z, 1.604, 0.028)
            p.x *= 1 - 0.073 * jaw
            p.y -= 0.00153 * cheek + 0.00271 * chin
            p.y += 0.0026 * g(u, 0, 0.015) * g(z, 1.612, 0.009) * smooth((-y - 0.025) / 0.022)
            p.z += 0.00165 * chin
            nose = g(u, 0, 0.019) * g(z, 1.638, 0.015) * smooth((-y - 0.025) / 0.025)
            p.x *= 1 - 0.19 * nose
            p.y += 0.0028 * nose * g(u, 0.011, 0.006) - 0.001 * g(u, 0, 0.004) * g(
                z, 1.640, 0.005
            ) * smooth((-y - 0.025) / 0.025)
            p.z += 0.0018 * nose * g(u, 0.012, 0.009)
            p.y -= 0.00085 * cheek
            pig = m.color_attributes.get("Pigment")
            if pig:
                color = pig.data[v.index].color
                dusk = g(z, 1.692, 0.025) * g(u, 0.038, 0.033) * smooth((-y - 0.021) / 0.044)
                blush = g(z, 1.654, 0.019) * g(u, 0.046, 0.023) * smooth((-y - 0.021) / 0.041)
                under = g(z, 1.635, 0.0065) * g(u, 0, 0.014) * smooth((-y - 0.026) / 0.04)
                lip = g(z, 1.611, 0.006) * g(u, 0, 0.019) * smooth((-y - 0.025) / 0.03)
                pig.data[v.index].color = (
                    color[0] * (1 - 0.08 * dusk - 0.11 * under + 0.039 * blush - 0.08 * lip),
                    color[1] * (1 - 0.19 * dusk - 0.165 * blush - 0.35 * under - 0.24 * lip),
                    color[2] * (1 - 0.16 * dusk - 0.151 * blush - 0.34 * under - 0.22 * lip),
                    color[3],
                )
    m.update()

# Re-seat the fine vermilion seam and two nasal arcs onto the finished
# face, preserving the hand-weighted mouth corners and narrow taper.
from mathutils.bvhtree import BVHTree

skull = next(o for o in face if "craniofacial" in o.name).data
surface = BVHTree.FromPolygons(
    [v.co for v in skull.vertices], [list(p.vertices) for p in skull.polygons]
)


def seat(p, clearance):
    hit = surface.ray_cast(V((p.x, -0.16, p.z)), V((0, 1, 0)), 0.16)[0]
    assert hit is not None
    p.y = hit.y - clearance


for o in face:
    m = o.data
    if "mouth" in o.name:
        for i in range(0, len(m.vertices), 2):
            a, b = m.vertices[i : i + 2]
            c = (a.co + b.co) * 0.5
            u = c.x / 0.019
            thickness = 1.8 + 0.56 * g(u, 0, 0.6)
            for v in (a, b):
                p = c + (v.co - c) * thickness
                p.x *= 1.09
                p.z += 0.00138 * g(u, 0.84, 0.48) - 0.0004 * g(u, -0.7, 0.46) - 0.00082 * g(u, 0, 0.22)
                seat(p, 0.00064)
                v.co = p
        mat = m.materials[0]
        assert mat.users == 1
        pigment = (*rgb("512727"), 1)
        mat.diffuse_color = pigment
        mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = pigment
        m.update()
    elif "Alar recess" in o.name:
        for v in m.vertices:
            p = v.co
            p.x *= 0.85
            p.z += 0.0012
            seat(p, 0.00041)
        m.update()
# The original Wayfarer kit has a short pinned collar, but the same
# rig already carries two physical cloth ribbons for the dressier kits.
# A wide interleaved mantle uses the existing dyer's weave, followed by
# a pair of asymmetric split tails bound to those cloth tracks.
import bmesh

sewn = []


def sew(name, slot, verts, faces, uv, weights, smoothUV=False):
    m = bpy.data.meshes.new(name)
    m.from_pydata(verts, [], faces)
    m.update()
    bm = bmesh.new()
    bm.from_mesh(m)
    assert all(e.is_manifold for e in bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.to_mesh(m)
    bm.free()
    uvl = m.uv_layers.new(name="UVMap")
    for poly in m.polygons:
        poly.use_smooth = True
        seam = smoothUV and any(uv[v][0] > 0.9 for v in poly.vertices)
        for k in poly.loop_indices:
            u, v = uv[m.loops[k].vertex_index]
            uvl.data[k].uv = ((u + 1 if seam and u < 0.1 else u) * 2.7, v * 2.7)
    o = bpy.data.objects.new(name, m)
    bpy.context.collection.objects.link(o)
    o.parent = rig
    o["asset_set"] = o["set"] = "wayfarer"
    o["equip_slot"] = o["slot"] = slot
    m.materials.append(bpy.data.materials["Wine"])
    groups = {b: o.vertex_groups.new(name=b) for b in sorted({b for row in weights for b in row})}
    assert set(groups) <= rigRest.keys()
    for i, row in enumerate(weights):
        assert len(row) <= 4 and abs(sum(row.values()) - 1) < 1e-5
        for b, w in row.items():
            groups[b].add([i], w, "REPLACE")
    mod = o.modifiers.new("Oathbound deform", "ARMATURE")
    mod.object = rig
    m.update()
    sewn.append(o)
    return o


def mantle():
    verts = []
    uv = []
    faces = []
    weights = []
    N = 88
    # Profile is traced from underside at the shoulder across the visible
    # pleated silk to the inside of the throat.
    section = [
        (0.00, -0.018),
        (-0.025, -0.01),
        (0.01, -0.003),
        (0.08, 0.004),
        (0.15, 0.006),
        (0.21, 0.005),
        (0.27, 0.001),
        (0.31, -0.003),
        (0.34, 0.002),
        (0.39, 0.005),
        (0.48, 0.009),
        (0.55, 0.007),
        (0.59, 0.001),
        (0.62, -0.006),
        (0.66, -0.003),
        (0.71, 0.005),
        (0.81, 0.005),
        (0.87, 0.002),
        (0.92, 0.004),
        (0.98, 0.002),
        (1, -0.004),
        (0.985, -0.010),
        (0.93, -0.017),
        (0.60, -0.024),
        (0.23, -0.023),
    ]
    D = len(section)
    for i in range(N):
        u = i / N
        a = 2 * pi * (u - 0.5)
        x = sin(a)
        front = cos(a)
        drop = smooth((front + 0.38) / 1.25)
        fold = sin(a * 2 - 0.17)
        crease = 0.013 * sin(3 * a - 0.4) + 0.013 * x
        for j, (t, edge) in enumerate(section):
            ztop = 1.553 + 0.009 * sin(a * 2 + 0.60) - 0.009 * drop - 0.005 * x
            zbase = 1.474 - 0.058 * drop + 0.006 * fold + 0.013 * x * x
            depth = 0.007 * sin(3 * a - 1.9 * t) + 0.003 * sin(5 * a + t)
            rx = 0.135 - 0.05 * t + edge + depth
            ry = 0.102 - 0.034 * t + edge + depth + drop * (0.042 - 0.018 * t)
            dz = (
                0.007 * sin(2 * a + 1.3) * sin(3.0 * t)
                + 0.39 * crease * sin(pi * t)
                - 0.013 * x * sin(pi * t)
            )
            p = V((x * rx, -front * ry - 0.005, zbase + (ztop - zbase) * t + dz))
            verts.append(p)
            uv.append((u, 0.12 + 0.21 * t))
            follow = 0.18 + 0.64 * smooth(t)
            weights.append({"neck": follow, "chest": 1 - follow})
            k = i * D + j
            kn = ((i + 1) % N) * D + j
            jn = 0 if j == D - 1 else j + 1
            faces.append((k, kn, kn - j + jn, k - j + jn))
    return sew("Wayfarer • stormfold mantle", "neck", verts, faces, uv, weights, True)


mantle()


def stream(letter, arc):
    # Four weighted rows follow the existing baked hanging-cloth skeleton.
    # Winding the weft through the air presents different front / rear edges.
    left = letter == "L"
    verts = []
    uv = []
    faces = []
    weights = []
    R, C = 46, 17
    page = R * C
    center = [V(p[:3]) * 0.001 for p in arc]
    widths = [p[3] * 0.001 for p in arc]
    rolls = [p[4] for p in arc]
    for sheet in range(2):
        for j in range(R):
            along = j / (R - 1)
            for i in range(C):
                across = i / (C - 1)
                u = 2 * across - 1
                # Asymmetric split points, a short bite and a long broken selvage.
                if left:
                    bite = (
                        0.136 * g(u, 0.18, 0.13)
                        + 0.063 * g(u, -0.61, 0.105)
                        + 0.037 * g(u, 0.72, 0.081)
                        + 0.051 * (1 - u)
                    )
                else:
                    bite = 0.175 * g(u, -0.38, 0.14) + 0.052 * g(u, 0.46, 0.13) + 0.045 * (1 + u)
                t = along * (1 - bite * smooth((along - 0.69) / 0.31))
                c = cat(center, t)
                tangent = (cat(center, t + 0.001) - cat(center, t - 0.001)).normalized()
                side = tangent.cross(V((0, 0, 1))).normalized()
                side = Q(tangent, cat(rolls, t)) @ side
                n = tangent.cross(side).normalized()
                width = cat(widths, t)
                fold = 0.009 * g(u, -0.31 + 0.48 * t, 0.23) - 0.006 * g(u, 0.35 - 0.18 * t, 0.21)
                fold += 0.0045 * sin(u * 5 + 5.45 * t) + 0.0028 * g(abs(u), 0.96, 0.09)
                p = c + side * (width * u) + n * (fold + (0.00175 if sheet else -0.00175))
                verts.append(p)
                uv.append((0.23 + 0.17 * across, 0.91 - 0.78 * t))
                row = t * (2.50 if left else 2.04)
                a = min(2, int(row))
                blend = smooth(row - a)
                col = across
                # Barycentric weights on the control lattice leave one influence
                # for the woven shoulder binding. This puts tension in the free ends
                # during rapid direction changes without changing any baked key.
                stick = 0.71 - (0.155 if left else 0.08) * smooth(t)
                knot = (
                    {(0, 0): 1 - col - blend, (1, 0): col, (0, 1): blend}
                    if col + blend <= 1
                    else {(1, 1): col + blend - 1, (1, 0): 1 - blend, (0, 1): 1 - col}
                )
                influence = {
                    f"cloth.streamL.{a+y:02}.{x:02}": w * (1 - stick)
                    for (x, y), w in knot.items()
                    if w > 1e-7
                }
                influence["chest"] = stick
                weights.append(influence)
                k = sheet * page + j * C + i
                if j < R - 1 and i < C - 1:
                    faces.append((k, k + 1, k + C + 1, k + C))
                if not sheet:
                    if i in (0, C - 1) and j < R - 1:
                        faces.append((k, k + C, k + C + page, k + page))
                    if j in (0, R - 1) and i < C - 1:
                        faces.append((k, k + 1, k + 1 + page, k + page))
    return sew(
        "Wayfarer scarf " + letter + " • double-sided tailored textile",
        "cloak",
        verts,
        faces,
        uv,
        weights,
    )


stream(
    "L",
    [
        (49, 59, 1509, 24, -0.30),
        (96, 106, 1510, 46, -0.43),
        (147, 192, 1462, 65, -0.76),
        (231, 262, 1392, 83, -1.12),
        (297, 350, 1394, 78, -1.33),
        (366, 439, 1338, 71, -0.78),
        (407, 541, 1274, 51, -0.37),
    ],
)
stream(
    "R",
    [
        (43, 62, 1506, 22, 0.09),
        (66, 143, 1518, 36, -0.38),
        (92, 222, 1541, 45, -0.88),
        (138, 289, 1511, 50, -1.28),
        (189, 338, 1489, 39, -0.96),
        (230, 398, 1505, 25, -0.75),
    ],
)
reset()
assert all(before[o.name] == signature(o, o not in targets) for o in orig)
assert rigRest == {b.name: tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
assert actionHash == curves() and sorted(a.name for a in bpy.data.actions) == poses
assert slots == {
    (o.get("asset_set"), o.get("equip_slot")) for o in bpy.data.objects if o.type == "MESH"
}
audit = dict(
    retainedLocks=len(hair),
    reshapedVertices=nChanged,
    restBones=len(rigRest),
    otherMeshesExact=len(orig) - len(targets),
    oldTopologyUVWeightsExact=True,
    clips=len(poses),
    actionDigest=actionHash,
    hairBounds=[[min(v[j] for v in extent), max(v[j] for v in extent)] for j in range(3)],
    faceMeshes=len(face),
    addedTailoring=[
        dict(name=o.name, slot=o["equip_slot"], vertices=len(o.data.vertices)) for o in sewn
    ],
)
print("LANTERN CREST " + json.dumps(audit), flush=True)
(out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
rig["lantern_crest_v1"] = True
rig.animation_data.action = oldAct
for tr, mute in nla:
    tr.mute = mute
scene.frame_set(oldFrame)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Oathbound-Armory.blend"), compress=True)
