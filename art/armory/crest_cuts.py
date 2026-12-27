"""Five additional, independently guided haircuts for the Vigil Gaze adventurer.

Run inside Blender on the reviewed master. Hair occupies the existing head slot.
Each rendered variant is also an actual Blender mesh with the original pigment
material and full head binding. The standalone catalog carries the same sculpt
positions, smooth normals and colors, using the repeated ring topology.
"""

import bpy, sys, os, json, base64, struct, hashlib
from math import pi, sqrt, exp, sin, cos
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("vigil_gaze_v1")
cap = next(o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Hair • close crown"))
assert len(cap.data.vertices) == 72 * 27
names = ["Tousled crop", "Side swept", "Cropped", "Swept back", "Soft curls", "Topknot"]
styles = {i: [] for i in range(1, 6)}


def strand(style, guides, tone="ink", roll=0):
    styles[style].append((guides, tone, roll))


def pair(style, guides, tone="ink", roll=0):
    strand(style, guides, tone, roll)
    strand(style, [(-x, y, z, w, r) for x, y, z, w, r in guides], tone, -roll)


def g(x, c, w):
    return exp(-(((x - c) / w) ** 2))


def clamp(x):
    return min(1, max(0, x))


def ease(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def cat(seq, t):
    t = clamp(t) * (len(seq) - 1)
    i = min(len(seq) - 2, int(t))
    f = t - i
    a, b, c, d = [seq[max(0, min(len(seq) - 1, j))] for j in [i - 1, i, i + 1, i + 2]]
    return 0.5 * (
        2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f * f * f
    )


def pigment(t, x, f, tone, order):
    # A blue-black shadow, an offset brush of cool reflected sky and split
    # lacquer planes. The light counterlock is woven through each design.
    u = ease((f + 0.34) / 1.14)
    phase = sin(order * 1.52)
    seam = g(x, 0.57, 0.143) + 0.69 * g(x, -0.72, 0.134)
    ridge = g(x, -0.12 + 0.19 * sin(5 * t + phase), 0.28)
    lift = g(t, 0.45 + phase * 0.048, 0.24)
    ribbon = g(t, 0.52 + 0.07 * x + 0.024 * phase - 0.029 * ridge, 0.068)
    line = g(x, 0.31, 0.10) * g(t, 0.58, 0.23)
    color = V((0.003, 0.006, 0.014)).lerp(V((0.010, 0.021, 0.040)), 0.26 + 0.72 * u)
    color = color.lerp(
        V((0.056, 0.132, 0.217)),
        u * clamp(0.57 * ridge * lift + 0.58 * line + 0.67 * ribbon * (ridge + 0.23)),
    )
    if tone in ("silver", "mist"):
        level = (0.84 if tone == "silver" else 0.43) * u * ease((t - 0.08) / 0.31) * g(x, -0.05, 0.76)
        color = color.lerp(V((0.39, 0.55, 0.74)), level)
    if tone == "shade":
        color *= 0.58
    if tone == "filament":
        color *= 1.5
    return color * (
        (1 - 0.69 * seam) * (0.48 + 0.52 * ease(t / 0.24)) * (1 - 0.26 * ease((t - 0.77) / 0.23))
    )


def shape(style, low):
    points = []
    colors = []
    faces = []
    groups = []

    def surface(rows, cols, reverse=False):
        start = len(points) - rows * cols
        assert 2 <= rows < 128 and 3 <= cols < 128
        groups.append((rows, cols + (128 if reverse else 0)))
        for i in range(rows - 1):
            for j in range(cols):
                a = start + i * cols + j
                b = start + i * cols + (j + 1) % cols
                triangles = [(a, b, b + cols), (a, b + cols, a + cols)]
                faces.extend(tuple(reversed(f)) if reverse else f for f in triangles)
        # The fitted crown's lowest loop is the hairline. Close only its pole.
        for end in [0, 1]:
            if reverse and not end:
                continue
            q = start + (rows - 1) * cols * end
            for j in range(1, cols - 1):
                tr = (q, q + j, q + j + 1)
                faces.append(tr if bool(end) != reverse else tuple(reversed(tr)))

    rows, cols = (8, 18) if low else (14, 36)
    for i in range(rows):
        for j in range(cols):
            v = cap.data.vertices[round(i * 26 / (rows - 1)) * 72 + j * (72 // cols)]
            p = v.co.copy()
            p.x *= 1.036
            p.y = 0.012 + (p.y - 0.012) * 1.037
            p.z += 0.0013 * i / (rows - 1)
            points.append(p)
            colors.append(V((0.006, 0.011, 0.027)))
    surface(rows, cols, True)
    for order, (path, tone, angle) in enumerate(styles[style]):
        centers = [V(p[:3]) * 0.001 for p in path]
        widths = [p[3] * 0.001 for p in path]
        depths = [p[4] * 0.001 for p in path]
        size = max(widths)
        major = size >= 0.021
        fine = size < 0.011
        if low:
            rows, cols = (
                (6, 4) if fine else (7, 6) if major and style == 4 else (8, 7) if major else (7, 5)
            )
            if len(path) >= 7:
                rows += 2
        else:
            rows, cols = (14, 10) if fine else (21, 20) if major else (18, 16)
            if len(path) >= 7:
                rows += 5
        last = None
        for i in range(rows):
            t = i / (rows - 1)
            center = cat(centers, t)
            tangent = (cat(centers, t + 0.001) - cat(centers, t - 0.001)).normalized()
            radial = center - V((0, 0.014, 1.718))
            radial -= tangent * radial.dot(tangent)
            if radial.length < 0.001:
                radial = V((0, -1, 0))
                radial -= tangent * radial.dot(tangent)
            normal = radial.normalized()
            if last is not None:
                transported = previous.rotation_difference(tangent) @ last
                if normal.dot(transported) < 0:
                    normal.negate()
                normal = transported.lerp(normal, 0.29).normalized()
            last = normal
            previous = tangent
            normal = Q(tangent, angle + 0.23 * sin(4 * t - 0.75)) @ normal
            side = normal.cross(tangent).normalized()
            width = max(0.00038, cat(widths, t)) * (0.44 + 0.56 * ease(t / 0.18))
            depth = max(0.00031, cat(depths, t)) * (0.39 + 0.61 * ease(t / 0.19))
            for j in range(cols):
                a = j * 2 * pi / cols
                x = cos(a)
                f = sin(a)
                z = (
                    f * 0.75
                    if f <= 0
                    else f**0.69
                    * (
                        0.90
                        + 0.28 * g(x, -0.16 + 0.2 * sin(4 * t), 0.167)
                        - 0.22 * g(x, 0.57, 0.122)
                        - 0.18 * g(x, -0.72, 0.104)
                    )
                )
                points.append(center + side * width * x + normal * depth * z)
                colors.append(pigment(t, x, f, tone, order))
        surface(rows, cols)
    mesh = bpy.data.meshes.new(names[style] + (" • combat" if low else " • portrait"))
    mesh.from_pydata(points, [], faces)
    mesh.update()
    mesh.materials.append(cap.data.materials[0])
    layers = mesh.color_attributes.new(name="Pigment", type="FLOAT_COLOR", domain="POINT")
    mesh.color_attributes.active_color = layers
    for v, c in zip(layers.data, colors):
        v.color = (*c, 1)
    for f in mesh.polygons:
        f.use_smooth = True
    mesh.update()
    return mesh, groups, colors


def pack(mesh, groups, colors):
    # Two bytes per ring grid followed by fixed-grid XYZ, octahedral normals
    # and square-root encoded pigment. No new texture or skin is necessary.
    n = len(mesh.vertices)
    count = len(mesh.polygons)
    data = bytearray(struct.pack("<3H", len(groups), n, count))
    for g in groups:
        data.extend(struct.pack("<2B", *g))

    def sign(x):
        return -1 if x < 0 else 1

    for v, c in zip(mesh.vertices, colors):
        p = V((v.co.x, v.co.z - 1.75, -v.co.y))
        a, b, nz = v.normal.x, v.normal.z, -v.normal.y
        l = abs(a) + abs(b) + abs(nz)
        assert l > 0
        a /= l
        b /= l
        if nz < 0:
            a, b = (1 - abs(b)) * sign(a), (1 - abs(a)) * sign(b)
        data.extend(
            struct.pack(
                "<3h2b3B",
                *[round(x * 65536) for x in p],
                round(a * 127),
                round(b * 127),
                *[round(sqrt(clamp(x)) * 255) for x in c]
            )
        )
    return base64.b64encode(data).decode("ascii")


# fmt: off
# Each path travels in millimetres from the root to the cut end.
# Width and depth are the half-axes of that knot's section.
# Folded nape shared by the longer loose cuts. Keep the roots behind the ear.
for s in [1,4]:
    strand(s,[(0,52,1796,11,9),(3,100,1777,44,22),(-13,119,1720,51,19),(0,121,1662,41,15),(-24,109,1610,1,.5)],'shade')
    pair(s,[(32,48,1793,15,10),(65,85,1770,40,23),(87,85,1717,42,20),(87,59,1665,30,14),(109,49,1637,.8,.55)])
    pair(s,[(11,88,1762,11,10),(44,117,1733,27,18),(44,119,1688,37,18),(60,106,1640,20,11),(82,79,1627,1,.5)])
    pair(s,[(46,42,1785,11,10),(86,49,1755,26,17),(99,35,1703,21,13),(95,21,1673,10,7),(104,10,1658,.7,.5)],'shade')

# Side swept. A low left curtain balanced by a high cut over the opposite ear.
s=1
strand(s,[(22,17,1813,9,6),(-33,25,1840,32,17),(-82,3,1814,45,24),(-112,-19,1762,32,18),(-124,-34,1692,22,12),(-112,-41,1652,9,5),(-122,-48,1637,.6,.45)])
strand(s,[(48,8,1805,10,8),(21,-32,1827,31,16),(-23,-67,1804,46,21),(-69,-86,1762,45,20),(-88,-79,1709,25,12),(-85,-70,1662,12,6),(-99,-62,1639,.6,.45)])
strand(s,[(38,16,1815,8,7),(14,-36,1846,27,15),(-44,-63,1822,30,15),(-88,-77,1779,35,17),(-117,-69,1731,19,8),(-132,-58,1705,.5,.4)],'mist',.23)
strand(s,[(44,-12,1809,7,6),(26,-59,1828,16,12),(-9,-108,1790,22,11),(-47,-117,1756,22,13),(-73,-104,1721,13,8),(-84,-94,1669,.7,.5)],'silver',-.15)
strand(s,[(40,-20,1785,11,7),(36,-54,1792,20,12),(11,-78,1754,28,12),(-32,-87,1733,21,10),(-62,-84,1700,.8,.5)])
strand(s,[(41,-26,1790,5,4),(22,-69,1772,15,10),(-10,-84,1734,15,9),(-31,-75,1704,1,.5)],'shade')
strand(s,[(54,6,1807,7,6),(70,-19,1801,24,12),(79,-52,1751,21,12),(87,-43,1706,13,9),(76,-45,1673,.5,.4)])
strand(s,[(43,-20,1794,12,7),(59,-54,1784,18,10),(61,-70,1753,14,9),(52,-69,1728,9,5),(57,-65,1712,.5,.4)])
strand(s,[(46,12,1812,8,6),(77,13,1818,22,13),(101,36,1782,27,14),(102,43,1743,21,11),(119,57,1716,1,.6)])
strand(s,[(4,8,1793,15,7),(-40,32,1836,35,23),(-83,67,1805,35,22),(-107,82,1753,25,14),(-113,84,1716,.4,.5)])
strand(s,[(28,15,1801,15,10),(33,65,1825,41,20),(31,113,1790,40,19),(54,132,1755,25,12),(70,121,1734,.7,.4)])
strand(s,[(52,-21,1793,4,4),(30,-79,1810,8,5),(-15,-104,1766,9,4),(-56,-106,1734,5,3),(-76,-114,1724,.36,.29)],'filament')
strand(s,[(-36,-7,1822,6,4),(-97,-22,1820,10,6),(-135,-36,1769,7,5),(-142,-49,1720,.5,.4)],'filament')
strand(s,[(46,-16,1803,4,4),(25,-51,1855,9,5),(-26,-67,1852,7,4),(-59,-59,1830,.5,.3)],'filament')

# Cropped. Low nape, short broken brow and an irregular lifted cowlick.
s=2
pair(s,[(16,32,1792,21,9),(37,92,1771,36,13),(48,99,1719,30,11),(51,88,1670,19,8),(59,79,1641,.6,.4)],'shade')
strand(s,[(11,66,1784,10,8),(-3,108,1746,35,14),(7,109,1700,29,13),(-6,105,1634,.5,.35)])
pair(s,[(18,38,1796,11,8),(63,33,1788,27,10),(89,23,1742,26,10),(90,28,1692,14,7),(92,35,1677,.6,.4)])
pair(s,[(18,-10,1797,10,9),(58,-34,1778,26,13),(78,-39,1748,18,8),(83,-32,1712,9,5),(77,-27,1685,.6,.45)],'shade')
pair(s,[(3,10,1806,13,8),(52,5,1810,23,13),(83,-12,1784,22,12),(94,-15,1754,12,6),(100,-19,1733,.6,.5)])
pair(s,[(9,10,1788,12,9),(49,44,1812,24,13),(69,74,1786,23,11),(79,90,1768,.8,.5)])
strand(s,[(0,64,1795,10,7),(13,32,1823,27,12),(23,-19,1818,25,11),(30,-56,1774,24,11),(10,-77,1740,14,6),(12,-78,1720,.7,.45)])
strand(s,[(-9,65,1790,8,7),(-39,21,1819,26,12),(-37,-34,1807,28,13),(-51,-60,1775,21,9),(-49,-74,1738,15,7),(-62,-63,1716,.6,.45)])
strand(s,[(-12,34,1808,5,4),(-11,-5,1831,17,9),(-20,-53,1805,21,12),(-36,-81,1764,17,9),(-34,-87,1742,11,5),(-25,-83,1720,.6,.4)],'silver')
strand(s,[(21,35,1802,6,5),(48,0,1819,18,11),(52,-37,1789,27,13),(47,-66,1753,16,8),(42,-69,1733,.8,.5)])
strand(s,[(1,24,1804,7,6),(5,-27,1813,16,11),(6,-64,1778,17,8),(-12,-84,1741,.7,.45)])
strand(s,[(-27,-24,1798,7,5),(-31,-60,1799,13,9),(-49,-88,1768,12,7),(-55,-91,1746,.7,.5)])
strand(s,[(7,-24,1799,11,8),(25,-25,1833,19,9),(46,-30,1852,11,6),(73,-24,1853,.6,.4)],'filament')
strand(s,[(-6,-16,1803,6,5),(-31,-40,1844,13,7),(-55,-41,1839,9,5),(-71,-44,1817,.5,.35)])
strand(s,[(22,-35,1791,6,5),(37,-58,1804,9,5),(51,-81,1785,8,4),(67,-81,1761,.4,.3)],'filament')

# Swept back. Exposed hairline, broad blade-shaped crest and two escaping tendrils.
s=3
strand(s,[(6,21,1790,12,10),(-4,95,1791,48,23),(3,115,1737,49,17),(7,115,1665,38,15),(-4,108,1614,.8,.5)],'shade')
pair(s,[(31,41,1782,18,10),(65,80,1759,39,19),(83,74,1700,42,17),(83,58,1655,24,11),(100,31,1627,.8,.45)],'shade')
pair(s,[(36,20,1791,14,8),(91,27,1765,27,13),(98,55,1739,29,14),(119,95,1721,17,9),(138,123,1739,.6,.5)])
pair(s,[(55,-23,1762,7,7),(76,-43,1753,17,11),(92,-18,1721,22,10),(97,29,1708,22,12),(120,76,1703,.7,.45)])
pair(s,[(27,-49,1750,11,8),(59,-58,1784,23,14),(92,-16,1791,34,17),(110,48,1775,31,16),(130,94,1762,16,8),(145,118,1774,.8,.5)])
pair(s,[(12,-55,1759,12,7),(37,-53,1809,28,17),(56,-1,1828,31,18),(82,63,1818,35,18),(103,113,1816,23,11),(124,148,1837,.6,.5)])
pair(s,[(7,7,1813,15,9),(27,53,1838,37,20),(51,113,1806,42,22),(58,147,1767,30,17),(70,162,1750,.8,.5)])
pair(s,[(19,77,1785,13,9),(47,105,1756,31,17),(63,123,1714,26,12),(84,127,1683,20,9),(97,132,1686,.5,.4)])
strand(s,[(-5,-60,1748,10,7),(-7,-73,1795,32,19),(-12,-34,1843,36,20),(-17,26,1856,33,19),(-10,85,1862,19,11),(5,111,1884,.7,.45)])
strand(s,[(3,-49,1760,6,6),(13,-88,1803,15,11),(15,-54,1849,19,13),(32,11,1865,17,10),(59,44,1860,8,6),(81,78,1869,.7,.45)],'silver')
strand(s,[(-24,-56,1759,7,8),(-46,-80,1791,23,13),(-70,-50,1829,23,14),(-89,4,1844,22,11),(-110,72,1840,.6,.45)])
strand(s,[(-20,-47,1771,6,5),(-34,-83,1782,14,10),(-42,-97,1746,12,7),(-28,-88,1710,6,5),(-36,-81,1694,.5,.33)],'mist')
strand(s,[(48,-25,1770,7,6),(68,-60,1754,12,8),(81,-58,1713,11,6),(72,-53,1670,.8,.45)])
strand(s,[(0,-57,1766,6,5),(1,-86,1813,8,4),(-27,-38,1869,9,6),(-42,34,1885,6,4),(-47,69,1900,.7,.4)],'filament')


# Soft curls. Each ribbon turns over, with nested volumes and open hooked ends.
s=4
pair(s,[(16,22,1807,11,10),(56,61,1820,36,19),(95,62,1793,37,19),(121,72,1759,29,16),(107,90,1722,23,13),(80,104,1724,12,7),(74,110,1743,.6,.4)])
pair(s,[(34,-3,1785,13,8),(77,-41,1798,33,17),(113,-31,1770,33,17),(114,-36,1735,26,14),(96,-56,1706,22,14),(98,-63,1678,14,9),(118,-60,1678,9,5),(116,-63,1694,.6,.42)])
pair(s,[(8,34,1803,9,7),(48,10,1839,40,24),(83,16,1833,36,19),(114,-5,1809,31,18),(126,-13,1770,22,12),(145,-24,1765,11,7),(153,-30,1783,.6,.4)])
pair(s,[(21,3,1798,10,6),(47,-44,1820,31,17),(83,-71,1791,28,17),(79,-85,1755,25,13),(61,-80,1730,16,9),(68,-72,1707,.5,.45)])
pair(s,[(17,56,1784,9,8),(30,114,1808,33,21),(26,130,1770,31,18),(50,133,1741,23,12),(70,133,1754,12,7),(62,136,1771,.6,.4)])
pair(s,[(70,6,1748,10,7),(91,-24,1721,23,13),(90,-53,1686,17,9),(66,-60,1655,14,8),(77,-68,1638,9,6),(90,-66,1647,.7,.45)])
strand(s,[(8,52,1802,18,8),(15,4,1841,49,22),(-21,-42,1836,43,20),(-31,-80,1797,36,19),(-11,-91,1760,25,14),(-22,-77,1737,18,9),(-42,-78,1745,.5,.4)])
strand(s,[(29,-28,1793,11,7),(39,-69,1820,26,16),(31,-91,1789,28,17),(14,-97,1751,21,13),(38,-87,1728,17,9),(48,-86,1746,9,6),(39,-85,1755,.7,.4)])
strand(s,[(-11,-24,1812,8,7),(-53,-48,1836,24,12),(-76,-81,1811,25,16),(-68,-101,1785,22,12),(-42,-99,1753,18,11),(-50,-95,1721,13,7),(-76,-94,1714,.7,.45)],'silver')
strand(s,[(-23,-31,1806,10,7),(-12,-82,1793,25,15),(-7,-98,1768,21,11),(-18,-98,1746,15,9),(-13,-89,1722,9,5),(1,-87,1723,.4,.3)])
strand(s,[(12,-3,1817,8,5),(34,-47,1857,19,12),(67,-54,1841,14,9),(69,-70,1810,12,7),(47,-73,1800,.6,.4)],'filament')
strand(s,[(-13,-11,1814,6,6),(-21,-4,1868,14,9),(-57,-22,1872,11,7),(-64,-38,1847,7,5),(-48,-46,1842,.6,.4)],'filament')
strand(s,[(-3,27,1810,10,7),(-23,70,1831,34,18),(-13,104,1823,28,16),(4,109,1798,23,13),(-6,134,1783,.7,.5)])

# Topknot. Gather the temples up to a wrapped crossing, with loose tails
# behind the knot and two face-framing tendrils.
s=5
pair(s,[(24,72,1642,9,6),(50,92,1692,26,11),(44,103,1747,32,16),(27,95,1790,26,12),(11,71,1825,.8,.5)])
pair(s,[(73,30,1668,8,5),(88,42,1712,24,13),(80,61,1765,28,13),(48,73,1804,29,15),(9,64,1822,10,8)])
pair(s,[(58,-29,1728,7,6),(76,-33,1758,23,13),(82,7,1786,27,14),(57,39,1803,22,11),(14,62,1834,.7,.5)])
pair(s,[(16,-57,1746,10,8),(41,-47,1791,30,16),(41,-8,1818,28,16),(18,34,1831,25,13),(3,57,1839,9,5)])
strand(s,[(0,-52,1747,7,7),(-8,-73,1778,22,13),(-21,-41,1814,21,11),(-7,6,1827,22,12),(5,65,1833,.6,.45)])
strand(s,[(-22,-40,1761,5,4),(-34,-83,1795,12,9),(-71,-44,1801,15,11),(-78,8,1799,13,9),(-25,53,1821,.6,.45)],'silver')
strand(s,[(5,92,1631,10,7),(-7,109,1694,36,12),(12,109,1782,30,16),(-7,64,1830,13,9)])
strand(s,[(-28,-39,1760,6,6),(-62,-72,1758,18,11),(-74,-66,1704,16,9),(-64,-60,1669,9,6),(-78,-62,1638,.6,.4)],'mist')
strand(s,[(1,-42,1771,6,5),(-12,-83,1773,12,9),(-30,-88,1739,9,6),(-29,-76,1713,.7,.45)])
strand(s,[(56,-28,1757,6,5),(76,-52,1744,14,8),(85,-46,1693,13,7),(69,-57,1649,8,4),(74,-54,1627,.5,.4)])
# Outer crossings, dark wrap and escaping tips.
strand(s,[(4,49,1800,13,9),(-13,72,1831,31,22),(-36,88,1884,37,21),(-26,55,1909,33,19),(6,29,1902,30,17),(26,27,1867,27,14),(11,61,1838,10,8)])
strand(s,[(11,71,1822,16,9),(32,104,1853,33,21),(30,98,1894,32,23),(5,70,1918,28,17),(-31,50,1909,18,11),(-58,56,1896,.6,.4)])
strand(s,[(-28,59,1844,6,5),(-54,73,1876,15,11),(-29,65,1901,17,12),(3,43,1906,20,10),(31,42,1887,13,9),(39,26,1865,.5,.4)],'mist')
strand(s,[(-2,88,1849,9,6),(13,122,1867,24,14),(47,137,1854,28,16),(81,127,1823,23,12),(110,118,1826,.6,.45)])
strand(s,[(4,94,1852,12,8),(-38,119,1857,21,13),(-61,141,1818,21,12),(-94,128,1803,.7,.45)])
strand(s,[(31,60,1875,5,4),(50,69,1903,11,7),(67,73,1908,7,5),(86,76,1892,.5,.4)],'filament')
strand(s,[(-23,35,1828,11,7),(11,26,1836,16,10),(39,50,1837,13,8),(29,88,1834,13,9),(-4,104,1844,13,8),(-34,86,1838,14,10),(-39,53,1833,15,9),(-10,26,1827,9,6)],'shade')

# Counterflows at the roots, wind-catching tips and leaner temple breaks.
strand(1,[(57,-12,1796,5,4),(51,-40,1818,10,6),(53,-70,1791,8,6),(36,-80,1752,6,4),(42,-84,1737,.5,.36)],'filament')
strand(1,[(4,-56,1768,6,5),(-5,-108,1778,10,6),(-55,-118,1740,10,6),(-95,-104,1714,6,4),(-104,-89,1675,.5,.35)],'filament')
strand(1,[(34,19,1811,7,5),(63,54,1821,17,11),(88,68,1800,15,9),(114,91,1760,10,6),(123,107,1750,.4,.35)])
strand(1,[(-49,58,1781,7,4),(-77,93,1788,10,6),(-78,123,1746,8,5),(-67,120,1698,.4,.3)],'filament')
strand(1,[(-2,-49,1763,7,5),(14,-79,1771,12,7),(-4,-92,1740,10,5),(-42,-92,1714,.5,.3)])
strand(1,[(-62,-38,1758,5,4),(-95,-80,1751,10,6),(-106,-75,1691,10,6),(-94,-71,1640,.5,.3)],'filament')
strand(2,[(16,-34,1778,9,6),(12,-64,1788,13,9),(19,-82,1750,14,7),(9,-80,1715,.6,.4)])
strand(2,[(-6,26,1798,7,4),(-9,75,1824,18,11),(-8,97,1796,20,10),(3,121,1766,.75,.5)])
strand(2,[(18,58,1786,6,5),(-10,28,1830,10,6),(-26,-19,1841,10,6),(-50,-65,1810,.7,.5)],'filament')
pair(2,[(35,41,1785,7,4),(73,64,1783,10,5),(90,71,1746,10,5),(84,82,1695,.6,.5)],'filament')
strand(3,[(2,-48,1772,6,4),(-15,-79,1809,9,6),(-44,-41,1851,9,6),(-55,36,1873,.6,.45)],'filament')
strand(3,[(0,-51,1761,6,5),(10,-73,1749,8,6),(13,-77,1731,6,4),(4,-76,1721,.4,.3)])
strand(3,[(36,-27,1754,4,4),(63,-75,1764,8,5),(107,-49,1781,9,5),(132,17,1773,7,5),(156,69,1765,.5,.4)],'filament')
strand(3,[(-7,46,1810,7,4),(0,95,1823,18,11),(-9,134,1797,20,11),(-27,164,1769,.7,.5)])
strand(3,[(-37,-26,1764,4,4),(-62,-87,1808,9,5),(-99,-67,1847,10,6),(-118,-4,1859,.7,.4)],'filament')
strand(4,[(-8,34,1803,8,6),(-47,54,1838,26,15),(-29,95,1820,25,14),(11,104,1814,19,10),(27,136,1799,.7,.5)])
strand(4,[(19,-26,1788,6,5),(34,-82,1785,12,8),(24,-107,1758,12,6),(38,-101,1741,7,5),(48,-100,1750,.6,.4)])
strand(4,[(35,43,1783,8,6),(87,43,1814,21,14),(106,32,1781,24,13),(106,3,1756,15,8),(123,-1,1746,.7,.4)])
strand(4,[(-38,-40,1787,4,4),(-52,-101,1811,10,6),(-64,-115,1782,10,5),(-43,-103,1746,.7,.5)],'filament')
strand(5,[(3,38,1815,15,8),(-13,61,1845,45,28),(-2,76,1872,49,34),(33,83,1891,25,17),(32,94,1871,9,7)],'shade')
strand(5,[(-24,65,1840,5,4),(-22,43,1867,10,6),(6,39,1902,10,6),(53,71,1891,7,4),(66,83,1859,.7,.4)],'filament')
strand(5,[(19,-47,1748,9,7),(15,-64,1770,17,10),(7,-39,1819,20,13),(14,8,1832,17,10),(1,54,1826,.6,.45)])
strand(5,[(19,-39,1754,6,6),(52,-57,1794,10,6),(69,-6,1818,10,6),(40,44,1820,.6,.45)],'filament')
pair(5,[(46,70,1644,5,4),(50,92,1689,12,7),(46,104,1741,15,8),(35,95,1804,.7,.5)])
strand(5,[(22,93,1651,7,5),(12,114,1696,10,5),(-19,125,1764,10,5),(-44,108,1794,.6,.4)],'filament')

strand(5,[(-23,52,1841,7,5),(-43,36,1853,17,11),(-18,27,1876,18,10),(22,34,1888,16,9),(44,62,1870,10,6),(43,84,1856,.7,.5)],'mist')
strand(5,[(-33,53,1831,4,3),(0,22,1835,7,5),(27,28,1842,10,6),(44,47,1836,8,4),(31,88,1827,.5,.4)],'silver')
pair(5,[(10,90,1630,4,4),(31,111,1662,10,6),(34,112,1712,10,5),(15,101,1767,.7,.5)],'shade')
strand(2,[(-33,-53,1749,5,4),(-44,-79,1775,10,6),(-71,-62,1763,10,5),(-79,-48,1716,.7,.5)],'filament')
strand(2,[(14,86,1779,7,5),(32,106,1747,13,8),(28,111,1707,14,7),(37,104,1654,.6,.45)])
strand(3,[(74,6,1733,5,4),(95,6,1761,10,5),(112,25,1746,9,5),(135,73,1735,.7,.4)],'filament')


# fmt: on
catalog = {}
audit = {}
for style in styles:
    audit[names[style]] = {}
    catalog[style] = []
    for low in (False, True):
        m, groups, colors = shape(style, low)
        assert len(m.polygons) <= (2982 if low else 29810)
        assert not m.validate(verbose=False, clean_customdata=False)
        content = pack(m, groups, colors)
        catalog[style].append(content)
        o = bpy.data.objects.new("Vigil • " + m.name, m)
        scene.collection.objects.link(o)
        o.matrix_world = cap.matrix_world
        o.parent = rig
        o.vertex_groups.new(name="head").add(list(range(len(m.vertices))), 1, "REPLACE")
        o.modifiers.new(name="Hair binding", type="ARMATURE").object = rig
        o.hide_render = True
        o.hide_viewport = True
        o["style"] = style
        o["combat"] = low
        audit[names[style]]["combat" if low else "inspection"] = dict(
            triangles=len(m.polygons),
            locks=len(groups) - 1,
            vertices=len(m.vertices),
            bytes=len(content),
            hash=hashlib.sha256(content.encode("ascii")).hexdigest(),
            height=max(v.co.z for v in m.vertices),
        )
        print("CUT", names[style], low, len(m.polygons), len(m.vertices), len(content), flush=True)
code = (
    "// Original fitted Vigil locks. Regenerate with art/armory/crest_cuts.py.\nconst D3_CREST_CUTS="
    + json.dumps(catalog, separators=(",", ":"))
    + ";\n"
)
assert len(code.encode("utf8")) < 900000
(out / "hair-catalog.js").write_text(code)
(out / "hair-audit.json").write_text(json.dumps(audit, indent=2) + "\n")
if os.environ.get("VIGIL_KEEP_NATIVE"):
    bpy.ops.wm.save_as_mainfile(filepath=str(out / "Vigil-Locks.blend"), compress=True)
