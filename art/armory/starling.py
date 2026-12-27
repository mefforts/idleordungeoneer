"""Starling. Redraw the original adventurer's ink-blue crest on the existing native hair shells."""

from pathlib import Path
from math import pi, sin, cos, exp
from mathutils import Vector as V, Quaternion as Q

import bpy, sys, json

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("vigil_portrait_v2") and rig.get("lantern_vow_v1") and not rig.get("starling_v1")
hair = [o for o in bpy.data.objects if o.name.startswith("Hair • ") and "close crown" not in o.name]
assert len(hair) == 48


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


def rgb(hex):
    return V([((int(hex[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (0, 2, 4)])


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
before = {o.name: signature(o, o not in hair) for o in orig}
earring = next(o for o in orig if "moon-ring earring" in o.name)
cap = next(o for o in orig if "close crown and irregular hairline" in o.name)
assert cap not in hair and earring not in hair
materials = {o.name: tuple(o.data.materials) for o in orig}
oldAct = rig.animation_data.action
oldFrame = scene.frame_current

# Lock center in millimeters, breadth, depth and torsion in radians.
# The part is above the left eye. The forelock crosses the older silver
# growth, the temple hooks turn inward, and the back curls toward the knot.
locks = {
    "widow peak": [
        (26, 4, 1814, 9, 8, 0.13),
        (11, -32, 1821, 21, 15, 0.28),
        (7, -72, 1799, 35, 16, 0.13),
        (6, -94, 1764, 34, 12, 0.16),
        (-9, -94, 1731, 23, 9, 0.04),
        (-37, -83, 1701, 0.57, 0.36, -0.28),
    ],
    "silver part": [
        (20, 5, 1812, 11, 9, -0.04),
        (-15, -27, 1830, 21, 16, -0.07),
        (-38, -66, 1800, 33, 14, 0.26),
        (-59, -91, 1764, 35, 14, 0.1),
        (-78, -99, 1731, 23, 9, 0.09),
        (-91, -94, 1705, 11, 5, -0.09),
        (-88, -72, 1680, 0.41, 0.37, -0.22),
    ],
    "silver underside": [
        (14, 3, 1816, 8, 9, -0.1),
        (-18, -50, 1810, 16, 11, 0.1),
        (-43, -82, 1779, 19, 9, 0.17),
        (-48, -92, 1741, 16, 7, 0.08),
        (-66, -90, 1719, 9, 6, -0.13),
        (-67, -82, 1697, 0.55, 0.36, -0.04),
    ],
    "swept crest": [
        (21, 9, 1814, 7, 9, -0.33),
        (-8, -15, 1840, 22, 15, -0.16),
        (-44, -37, 1832, 34, 17, 0.03),
        (-88, -49, 1808, 33, 16, 0.09),
        (-119, -66, 1770, 16, 8, 0.06),
        (-141, -65, 1750, 0.48, 0.36, 0.04),
    ],
    "left temple": [
        (-32, 18, 1804, 9, 8, 0.1),
        (-71, -12, 1813, 24, 15, 0.11),
        (-96, -36, 1780, 26, 12, 0.19),
        (-111, -63, 1743, 22, 13, 0.19),
        (-116, -61, 1711, 14, 9, 0.08),
        (-109, -47, 1686, 0.5, 0.41, -0.42),
    ],
    "left cheek strand": [
        (-61, 17, 1780, 8, 9, 0.11),
        (-84, -15, 1748, 21, 13, 0),
        (-86, -39, 1716, 19, 11, -0.15),
        (-82, -40, 1684, 9, 8, -0.32),
        (-61, -58, 1655, 0.4, 0.3, -0.38),
    ],
    "right fringe": [
        (20, 0, 1811, 9, 10, -0.2),
        (47, -29, 1822, 22, 13, 0.09),
        (58, -59, 1794, 32, 17, -0.04),
        (53, -77, 1766, 25, 11, 0.22),
        (32, -90, 1732, 14, 8, 0.52),
        (7, -85, 1713, 0.42, 0.28, 0.2),
    ],
    "right temple": [
        (28, 21, 1813, 7, 8, 0.14),
        (66, -7, 1819, 24, 12, 0.26),
        (86, -39, 1791, 26, 13, 0.24),
        (88, -47, 1758, 22, 10, 0.26),
        (83, -58, 1713, 15, 7, 0.36),
        (60, -52, 1684, 0.49, 0.35, 0.16),
    ],
    "right crown": [
        (20, 16, 1818, 9, 9, 0.08),
        (59, 31, 1837, 24, 14, 0.04),
        (86, 27, 1812, 24, 12, 0.24),
        (104, 15, 1779, 29, 14, 0.21),
        (103, 38, 1751, 18, 8, 0.34),
        (127, 70, 1723, 0.44, 0.3, 0.3),
    ],
    "crown sweep A": [
        (18, 21, 1816, 8, 8, 0.07),
        (-19, 41, 1844, 25, 15, 0.13),
        (-59, 50, 1831, 34, 17, 0.18),
        (-98, 40, 1807, 30, 17, 0.12),
        (-117, 13, 1781, 21, 12, -0.22),
        (-151, 15, 1763, 0.45, 0.36, -0.08),
    ],
    "crown sweep B": [
        (16, 26, 1814, 7, 9, 0.13),
        (39, 58, 1828, 21, 14, 0.21),
        (68, 95, 1808, 27, 13, 0.17),
        (89, 99, 1773, 25, 11, 0.23),
        (110, 95, 1752, 14, 8, 0.11),
        (120, 79, 1741, 0.5, 0.41, 0.05),
    ],
    "left nape": [
        (-18, 42, 1801, 14, 13, 0.18),
        (-36, 82, 1777, 29, 19, 0.26),
        (-65, 96, 1741, 33, 15, 0.16),
        (-83, 79, 1698, 38, 13, 0.14),
        (-84, 51, 1666, 22, 8, 0.31),
        (-116, 31, 1656, 0.45, 0.3, 0.15),
    ],
    "right nape": [
        (32, 50, 1812, 12, 10, -0.15),
        (60, 82, 1777, 28, 16, 0.17),
        (70, 89, 1737, 36, 17, 0.02),
        (75, 74, 1698, 32, 13, -0.21),
        (89, 64, 1665, 15, 7, -0.44),
        (102, 47, 1646, 0.46, 0.3, -0.13),
    ],
    "center nape": [
        (14, 60, 1802, 9, 7, 0.13),
        (9, 91, 1808, 31, 14, 0.12),
        (4, 117, 1774, 45, 16, 0.06),
        (-10, 122, 1734, 47, 16, 0.04),
        (-16, 116, 1696, 38, 12, 0.13),
        (-7, 108, 1653, 18, 8, 0.24),
        (10, 85, 1621, 0.45, 0.3, 0.28),
    ],
}
# The fork points intentionally vary. Each smaller lock has its own
# taper, break into the silhouette and angle after leaving its neighbor.
tips = {
    "widow peak": [(-15, -100, 1709, 0.51), (-52, -88, 1717, 0.67)],
    "silver part": [(-65, -86, 1695, 0.51), (-107, -93, 1704, 0.39)],
    "silver underside": [(-39, -88, 1726, 0.58), (-76, -78, 1702, 0.41)],
    "swept crest": [(-119, -88, 1728, 0.48), (-152, -38, 1776, 0.62)],
    "left temple": [(-129, -43, 1725, 0.55), (-89, -56, 1681, 0.48)],
    "left cheek strand": [(-84, -26, 1650, 0.58), (-97, -16, 1667, 0.42)],
    "right fringe": [(36, -88, 1723, 0.52), (56, -76, 1706, 0.42)],
    "right temple": [(66, -29, 1668, 0.61), (82, -28, 1680, 0.68)],
    "right crown": [(111, -5, 1716, 0.38), (140, 53, 1758, 0.44)],
    "crown sweep A": [(-140, 58, 1737, 0.57), (-107, -13, 1804, 0.52)],
    "crown sweep B": [(112, 103, 1712, 0.52), (52, 107, 1687, 0.50)],
    "center nape": [(-49, 91, 1628, 0.58), (36, 96, 1628, 0.49)],
    "left nape": [(-85, 41, 1637, 0.42), (-41, 91, 1640, 0.38)],
    "right nape": [(109, 57, 1666, 0.47), (59, 91, 1623, 0.38)],
}
quills = [
    [
        (8, 12, 1810, 7, 7, 0),
        (-27, 21, 1856, 13, 9, -0.14),
        (-79, 17, 1869, 12, 6, 0.18),
        (-117, 14, 1849, 5, 3, -0.3),
        (-126, 13, 1831, 0.34, 0.3, -0.12),
    ],
    [
        (25, 7, 1814, 6, 7, 0.13),
        (54, 23, 1850, 13, 8, 0.09),
        (94, 49, 1826, 11, 6, -0.18),
        (124, 72, 1806, 8, 4, 0.1),
        (145, 92, 1802, 0.35, 0.3, 0.08),
    ],
    [
        (22, -11, 1818, 7, 5, 0.07),
        (27, -47, 1836, 12, 5, 0.13),
        (39, -87, 1798, 9, 5, 0.2),
        (33, -104, 1764, 5, 3, 0.15),
        (12, -99, 1746, 0.33, 0.25, -0.14),
    ],
    [
        (-44, -22, 1809, 6, 6, -0.05),
        (-103, -24, 1817, 12, 7, 0.11),
        (-140, -33, 1789, 7, 5, -0.07),
        (-153, -47, 1758, 4, 2, -0.19),
        (-139, -66, 1733, 0.46, 0.25, -0.29),
    ],
    [
        (19, 28, 1815, 6, 6, 0.05),
        (18, 29, 1851, 16, 8, 0.16),
        (-3, 32, 1861, 15, 6, 0.12),
        (-27, 37, 1859, 0.4, 0.33, 0.26),
    ],
    [
        (14, 38, 1805, 5, 6, 0.2),
        (1, 84, 1821, 19, 11, 0.1),
        (-18, 111, 1803, 25, 12, 0.06),
        (-29, 129, 1765, 24, 11, 0.15),
        (-35, 135, 1717, 16, 7, 0.26),
        (-59, 116, 1664, 0.46, 0.3, 0.3),
    ],
]


# Cut the section as an asymmetric bevelled leaf. Long sections turn
# through the light rather than repeating a semicircular barrel.
def frame(path):
    points = [V(p[:3]) * 0.001 for p in path]
    widths = [v[3] * 0.001 for v in path]
    depths = [v[4] * 0.001 for v in path]
    rolls = [v[5] for v in path]

    def sample(t):
        t = clamp(t)
        c = cat(points, t)
        tangent = (cat(points, t + 0.001) - cat(points, t - 0.001)).normalized()
        n = c - V((0, 0.012, 1.715))
        n -= tangent * tangent.dot(n)
        if n.length < 0.001:
            n = V((0, -1, 0))
            n -= tangent * tangent.dot(n)
        n.normalize()
        return (
            c,
            tangent,
            n,
            max(0.0003, cat(widths, t)),
            max(0.0003, cat(depths, t)),
            cat(rolls, t),
        )

    return sample


# Sparse brush marks follow the flow of individual locks. Their narrow
# broken highlights and the darker neighboring cuts break up the lit side.
# Offsets are in columns from the high ridge of each 32-point profile.
hatch = {
    "widow peak": [(-1, 0.36, 0.58, 0.27), (1, 0.42, 0.49, 0.36), (2, 0.44, 0.54, 0.16)],
    "swept crest": [(-2, 0.29, 0.48, 0.24), (0, 0.3, 0.42, 0.35), (1, 0.36, 0.54, 0.16)],
    "right temple": [(-1, 0.36, 0.49, 0.22), (0, 0.40, 0.57, 0.12), (3, 0.32, 0.41, 0.18)],
    "right fringe": [(0, 0.29, 0.46, 0.31), (1, 0.37, 0.51, 0.16), (-2, 0.31, 0.36, 0.28)],
    "right crown": [(1, 0.18, 0.38, 0.21), (2, 0.2, 0.43, 0.12), (-2, 0.27, 0.31, 0.16)],
    "crown sweep A": [(-1, 0.32, 0.64, 0.28), (1, 0.4, 0.55, 0.24), (2, 0.42, 0.51, 0.16)],
    "crown sweep B": [(-2, 0.33, 0.44, 0.26), (-1, 0.36, 0.63, 0.16), (3, 0.31, 0.47, 0.28)],
    "center nape": [(0, 0.37, 0.66, 0.32), (-2, 0.4, 0.64, 0.17), (1, 0.39, 0.56, 0.16)],
    "left nape": [(-3, 0.47, 0.6, 0.19), (-1, 0.39, 0.63, 0.3)],
    "right nape": [(0, 0.45, 0.57, 0.16), (2, 0.39, 0.61, 0.25)],
}
frames = {k: frame(v) for k, v in locks.items()}
count = 0
bounds = []
for o in hair:
    name = o.name.split(" • ")[1]
    stem = name.split(" split ")[0]
    sign = int(name.split()[-1]) if stem != name else 0
    loose = "loose strand" in stem
    sample = frame(quills[int(name[-1]) - 1]) if loose else frames[stem]
    silver = stem == "silver part"
    ink_slot = list(locks).index(stem) if not loose else int(name[-1]) + 15
    m = o.data
    pigment = m.color_attributes["Pigment"]
    C = 12 if loose else 32
    R = len(m.vertices) // C
    assert len(m.vertices) == R * C
    direction = -1 if m.polygons[0].vertices[1] == C else 1
    previous = None
    if sign:
        final = tips[stem][(sign + 1) // 2]
        bend = final[3]
        offset = V(final[:3]) * 0.001 - sample(1)[0]
    for i in range(R):
        t = i / (R - 1)
        p, forward, n, w, d, angle = sample(t)
        if previous is not None:
            # Transport the previous frame through each inflection.
            carried = old.rotation_difference(forward) @ previous
            if n.dot(carried) < 0:
                n.negate()
            n = carried.lerp(n, 0.34).normalized()
        previous = n
        old = forward
        side = n.cross(forward).normalized()
        twist = angle + sign * 0.14
        side = Q(forward, twist) @ side
        n = Q(forward, twist) @ n
        if sign:
            fork = smooth((t - bend) / (1 - bend))
            layer = (
                (0.34 + 0.15 * fork + 0.036 * sign)
                if stem != "silver part"
                else -0.31 + 0.07 * fork
            )
            p += offset * fork + side * (w * sign * (0.715 - 0.32 * fork)) + n * d * layer
            w *= 0.45 + 0.04 * sign - 0.072 * fork
            d *= 0.39 + 0.046 * sign
        # The crown has broad planes, little dark cuts along its lower edge,
        # a broken sky reflection, and distinct cooler glints at the ridges.
        peak = -0.18 + 0.175 * sin(1.3 * pi * t + 0.34 * ink_slot) - sign * 0.18
        cut = 0.57 + 0.085 * sin(3.26 * t + 0.74 * ink_slot)
        for j in range(C):
            a = direction * (j / C) * 2 * pi
            x, h = cos(a), sin(a)
            tip = smooth((t - 0.71) / 0.29)
            ridge = min((x + 1) / (1 + peak), (1 - x) / (1 - peak))
            valley = 1 - 0.14 * g(x, cut, 0.105) - 0.082 * g(x, -0.79, 0.11)
            top = (0.17 * h + 0.94 * ridge**0.94) * valley if h > 0 else h * 0.68
            co = p + side * (w * x) + n * (d * top)
            m.vertices[i * C + j].co = co
            bounds.append(co)
            count += 1
            light = smooth((h + 0.12) / 0.76)
            backlock = "nape" in stem or "crown sweep" in stem or (loose and stem[-1] == "6")
            band = 0.39 + 0.088 * sin(0.84 * ink_slot) + 0.088 * x + 0.022 * sign
            # Narrow highlights follow paired locks. Stagger their starts, stagger
            # their tips and leave a dark incision between the two catches of light.
            dark = rgb("050a18")
            body = rgb("112036") if backlock else rgb("16263f")
            hue = dark.lerp(body, 0.1 + 0.8 * light * ridge)
            drift = 0.075 * sin(3.46 * t + 0.53 * ink_slot)
            lean = 0.20 if ink_slot in (0, 1, 6, 8, 10, 13, 21) else -0.19
            glint = g(x, lean + drift, 0.102) * g(t, band + 0.008, 0.164)
            fine = g(x, lean - 0.396 + drift, 0.094) * g(t, band + 0.079, 0.091)
            undertone = g(t, band + 0.035 * g(x, peak, 0.19), 0.069) * (
                0.09 + 0.34 * g(x, peak - 0.18, 0.41)
            )
            sky = 0.12 * g(x, peak, 0.3) * g(t, 0.5, 0.3) + 0.21 * undertone
            if not sign and not silver:
                sky += glint * 0.32 + fine * 0.21
            if sign == 1:
                sky += 0.17 * g(x, -0.23, 0.106) * g(t, 0.54, 0.18)
            if backlock:
                sky *= 0.74
            hue = hue.lerp(rgb("355777") if backlock else rgb("3c6387"), clamp(sky) * light)
            hue *= 1 - 0.44 * g(x, lean - 0.194 + drift, 0.089) * g(t, band + 0.08, 0.19)
            hue *= 0.42 + 0.58 * smooth((t - 0.11) / 0.29)
            if (
                stem in hatch
                and h > 0
                and (
                    not sign
                    or stem in ("center nape", "crown sweep B", "swept crest", "right nape")
                )
            ):
                col = ((j * direction) % C) - 8
                for line, start, end, stroke in hatch[stem]:
                    q = clamp((t - start + 0.073 * sign) / (end - start))
                    k = sin(pi * q) ** 0.8
                    if col == line:
                        hue = hue.lerp(rgb("688caa"), (1.16 if sign == 0 else 0.69) * stroke * k)
                    elif col == line + 1:
                        hue *= 1 - 0.34 * k
            if silver:
                white = g(x, -0.04, 0.82) * smooth((t - 0.16) / 0.28)
                white *= 1 - 0.37 * tip
                hue = hue.lerp(
                    rgb("c1d2df"),
                    light * white * (0.72 if sign == 0 else (0.44 if sign == 1 else 0.28)),
                )
            shade = 0.46 * g(x, cut, 0.093) + 0.29 * g(x, -0.79, 0.073) + 0.57 * g(abs(x), 1, 0.09)
            hue *= 1 - 0.76 * shade
            hue *= 0.58 + 0.42 * smooth((t - 0.04) / 0.22)
            hue *= 0.89 if sign else 1
            hue *= 0.72 if backlock else 1
            hue *= 1 - 0.32 * tip
            pigment.data[i * C + j].color = (*hue, 1)
    # A broken ridge catches the sky while its lower plane stays in shade.
    if not sign and not loose:
        j = (direction * 9) % C
        for e in m.edges:
            a, b = e.vertices
            if a % C == b % C == j and 0.21 < min(a, b) / (C * R) < 0.82:
                e.use_edge_sharp = True
    m.update()
assert count == 36440
print(
    "STARLING",
    count,
    [round(min(v[k] for v in bounds), 4) for k in range(3)],
    [round(max(v[k] for v in bounds), 4) for k in range(3)],
    flush=True,
)

# Keep both irises free of hair in the straight and three-quarter views.
from mathutils.bvhtree import BVHTree

all_faces = []
k = 0
for o in hair:
    all_faces.extend([k + i for i in p.vertices] for p in o.data.polygons)
    k += len(o.data.vertices)
assert k == len(bounds)
tree = BVHTree.FromPolygons(bounds, all_faces)
sight = []
for eye in (o for o in orig if "Jade iris" in o.name):
    mid = sum((v.co for v in eye.data.vertices), V()) / len(eye.data.vertices)
    for yaw in (-0.72, -0.36, 0, 0.36, 0.72):
        for rise in (0.04, 0.19):
            for dx, dz in ((0, 0), (-0.002, 0.001), (0.002, -0.001)):
                p = mid + V((dx, 0, dz))
                hit = tree.ray_cast(p, V((sin(yaw), -cos(yaw), rise)).normalized(), 0.16)[0]
                sight.append(hit is None)
                if hit:
                    print("IRIS", eye.name, yaw, rise, dx, dz, hit, flush=True)
print("HAIR CLEARANCE", sum(sight), len(sight), flush=True)
assert len(sight) == 60 and all(sight)
# The shared foundation cap is also worn beneath the other five cuts.
# Keep all vertices, pigment and topology there exactly as received.
assert len(orig) == len([o for o in bpy.data.objects if o.type == "MESH"])
assert all(before[o.name] == signature(o, o not in hair) for o in orig)
assert all(materials[o.name] == tuple(o.data.materials) for o in orig)
assert slot_pairs == {
    (o.get("asset_set"), o.get("equip_slot")) for o in bpy.data.objects if o.type == "MESH"
}
assert rigRest == {b.name: tuple(v for x in b.matrix_local for v in x) for b in rig.data.bones}
assert sorted(a.name for a in bpy.data.actions) == poses and actionHash == curves()
assert rig.animation_data.action == oldAct and scene.frame_current == oldFrame
assert all(o.get("asset_set") == "base" and o.get("equip_slot") == "hair" for o in hair)
assert all(-0.17 < p.x < 0.17 and -0.15 < p.y < 0.16 and 1.605 < p.z < 1.895 for p in bounds)
audit = dict(
    oldMeshes=len(orig),
    slot="base/hair",
    unaffected=len(orig) - len(hair),
    locks=len(hair),
    gazeRays=sum(sight),
    vertices=count,
    oldTopologyWeightsExact=True,
    cap=before[cap.name].hex(),
    earring=before[earring.name].hex(),
    restBones=len(rigRest),
    clips=len(poses),
    actionDigest=actionHash,
)
(out / "audit.json").write_text(json.dumps(audit, indent=2) + "\n")
print("STARLING", json.dumps(audit), flush=True)
rig["starling_v1"] = True
bpy.ops.wm.save_as_mainfile(filepath=str(out / "Oathbound-Armory.blend"), compress=True)
