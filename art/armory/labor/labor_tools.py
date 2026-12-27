"""The Iron Vigil • original mining pick and cross-peen hammer.
+Y along the haft. +Z is the striking direction. Coordinates are local
to the rig's weapon.R socket in meters. The finished models use two
materials and share a tarnished brass / blue steel / wine leather palette.
"""

import math
from math import cos, sin, pi
from mathutils import Vector as V

IRON = "#40495c"
EDGE = "#c1d6d6"
BRONZE = "#c68842"
GOLD = "#ecd28c"
OXIDE = "#294c53"
WRAP = "#692d2a"
LEATHER = "#391d25"
HAFT = "#754130"


def linear(k):
    return tuple(((int(k[i : i + 2], 16) / 255 + 0.055) / 1.055) ** 2.4 for i in (1, 3, 5))


def color(k, f=1):
    return tuple(min(1, t * f) for t in linear(k)) + (1,)


class Tool:
    def __init__(self, kind):
        self.kind = kind
        self.pos = []
        self.colors = []
        self.faces = [[], []]
        self.tip = None
        self.grip = 0.0145

    def rings(self, sections, metal=1, sharp=False):
        # Sections have matching count and counterclockwise winding along
        # their sweep axis. End caps are centered fans so even beveled flats
        # shade properly after mobile export.
        n = len(sections[0])
        f = self.faces[metal]

        def point(q):
            p, c = q
            self.pos.append(V(p))
            self.colors.append(c)
            return len(self.pos) - 1

        if sharp:
            # Keep the bevel boundaries crisp. Adjacent cross-sections along
            # a bevel still share their normals so the blade catches one
            # continuous traveling highlight on every flat.
            for j in range(n):
                for r, row in enumerate(sections):
                    a = point(row[j])
                    b = point(row[(j + 1) % n])
                    if r:
                        f.extend([(a - 2, b - 2, b), (a - 2, b, a)])
            for i, row in enumerate((sections[0], sections[-1])):
                c = point((sum((V(w[0]) for w in row), V()) / n, row[0][1]))
                ring = [point(w) for w in row]
                for j, a in enumerate(ring):
                    b = ring[(j + 1) % n]
                    f.append((c, a, b) if i else (c, b, a))
            return
        start = len(self.pos)
        for row in sections:
            assert len(row) == n
            for q in row:
                point(q)
        for i in range(len(sections) - 1):
            for j in range(n):
                a = start + i * n + j
                b = start + i * n + (j + 1) % n
                f.extend([(a, b, b + n), (a, b + n, a + n)])
        for i, row in [(0, sections[0]), (len(sections) - 1, sections[-1])]:
            c = point((sum((V(w[0]) for w in row), V()) / n, row[0][1]))
            for j in range(n):
                a = start + i * n + j
                b = start + i * n + (j + 1) % n
                f.append((c, a, b) if i else (c, b, a))

    def shaft(self, rows, n=12, metal=0):
        sections = []
        for y, r, tone in rows:
            row = []
            for j in range(n):
                a = j * 2 * pi / n
                row.append(
                    (
                        (r * cos(a), y, -r * 0.96 * sin(a)),
                        color(tone, 0.89 + 0.11 * cos(3 * a) + 0.04 * sin(a + 0.6)),
                    )
                )
            sections.append(row)
        self.rings(sections, metal)

    def wrap(self, start, count, step, r):
        # The cord itself runs around the grip. Its raised ridge is darkened
        # toward each hand-polished edge.
        for i in range(count):
            y = start + step * i
            sections = []
            for k in range(11):
                a = 2 * pi * k / 10
                section = []
                for j in range(4):
                    t = (2 * j + 1) * pi / 4
                    radial = r + 0.0012 * cos(t)
                    p = (radial * cos(a), y + step * k / 10 - 0.0039 * sin(t), -radial * 0.96 * sin(a))
                    section.append(
                        (
                            p,
                            color(
                                "#ac6042" if i in (0, count - 1) else "#884035", 0.85 + 0.19 * cos(t)
                            ),
                        )
                    )
                sections.append(section)
            self.rings(sections, 0)

    def iron(self, rows):
        # Straight bevels turn over the high and low sides of the head.
        # Profile rows are z, radius across, lower and upper edge, hue.
        sections = []
        for z, rx, b, t, base in rows:
            bevel = (t - b) * 0.16
            row = [
                (0.74 * rx, b, 0.57),
                (rx, b + bevel, 0.80),
                (rx, t - bevel, 0.96),
                (0.72 * rx, t, 1.56),
                (-0.76 * rx, t, 1.43),
                (-rx, t - bevel, 1.06),
                (-rx, b + bevel, 0.79),
                (-0.68 * rx, b, 0.52),
            ]
            sections.append([((x, y, z), color(base, k)) for x, y, k in row])
        self.rings(sections, sharp=True)

    def chase(self, points):
        # A shallow pointed gold ridge follows the asymmetric forged face.
        # Each side has its own closed cross section, recessed by 0.4 mm.
        for sign in (-1, 1):
            rows = []
            for width, y, z, r in points:
                rows.append(
                    [
                        ((sign * (width + x), y + dy, z), color(c))
                        for x, dy, c in [
                            (-0.0004, -sign * r, "#513a2c"),
                            (0.0016, 0, "#f7cf83"),
                            (-0.0004, sign * r, "#a17f45"),
                        ]
                    ]
                )
            self.rings(rows, 1, True)

    def inlay(self, depth, y, z, h, w, metal=1, tip="#8df5d2"):
        # Raised lozenge socket with a recessed jade crown.
        rows = []
        for x, q, c in [
            (-depth - 0.008, 0.34, tip),
            (-depth - 0.006, 0.68, "#3f9384"),
            (-depth - 0.0055, 0.78, GOLD),
            (-depth, 1, BRONZE),
            (depth, 1, BRONZE),
            (depth + 0.0055, 0.78, GOLD),
            (depth + 0.006, 0.68, "#3f9384"),
            (depth + 0.008, 0.34, tip),
        ]:
            rows.append(
                [
                    ((x, y + q * dy * h, z + q * dz * w), color(c, k))
                    for dy, dz, k in [(1, 0, 1.12), (0, 1, 0.93), (-1, 0, 0.72), (0, -1, 1.03)]
                ]
            )
        self.rings(rows, metal, True)

    def crown(self, y, r):
        self.shaft(
            [
                (y - 0.017, r * 0.74, OXIDE),
                (y - 0.013, r * 0.92, BRONZE),
                (y - 0.005, r, GOLD),
                (y + 0.004, r, BRONZE),
                (y + 0.011, r * 0.83, IRON),
                (y + 0.018, r * 0.57, OXIDE),
            ],
            10,
            1,
        )


def sculpt(kind):
    tool = Tool(kind)
    mine = kind == "mine"
    h = 0.635 if mine else 0.306
    tool.shaft(
        [
            (-0.140, 0.017, LEATHER),
            (-0.127, 0.023, HAFT),
            (-0.092, 0.013, HAFT),
            (-0.064, 0.012, WRAP),
            (0.028, 0.012, WRAP),
            ((0.28 if mine else 0.129), 0.0128, HAFT),
            (h - 0.140, 0.022, "#955737"),
            (h - 0.088, 0.024, LEATHER),
            (h + 0.102, 0.026, HAFT),
        ],
        12,
    )
    tool.shaft(
        [
            (-0.157, 0.011, OXIDE),
            (-0.152, 0.022, BRONZE),
            (-0.143, 0.025, GOLD),
            (-0.134, 0.025, BRONZE),
            (-0.129, 0.022, IRON),
            (-0.123, 0.022, LEATHER),
        ],
        10,
        1,
    )
    tool.shaft(
        [
            (-0.094, 0.014, LEATHER),
            (-0.08, 0.0145, WRAP),
            (0.045, 0.0145, WRAP),
            (0.052, 0.014, LEATHER),
        ],
        10,
    )
    tool.wrap(-0.080, 5, 0.024, 0.0146)
    tool.crown(0.066, 0.019)
    if mine:
        tool.shaft(
            [
                (0.084, 0.0135, LEATHER),
                (0.104, 0.0146, WRAP),
                (0.276, 0.0146, WRAP),
                (0.282, 0.015, LEATHER),
            ],
            10,
        )
        tool.wrap(0.106, 5, 0.033, 0.0146)
        tool.shaft(
            [(0.278, 0.022, OXIDE), (0.283, 0.023, BRONZE), (0.292, 0.024, GOLD), (0.300, 0.022, IRON)],
            10,
            1,
        )
        tool.shaft(
            [(0.444, 0.020, LEATHER), (0.454, 0.023, WRAP), (0.495, 0.026, WRAP), (0.515, 0.030, HAFT)],
            10,
        )
        tool.shaft(
            [
                (0.478, 0.025, OXIDE),
                (0.486, 0.028, BRONZE),
                (0.492, 0.028, GOLD),
                (0.502, 0.029, BRONZE),
                (0.515, 0.034, OXIDE),
                (0.551, 0.041, IRON),
                (0.560, 0.045, GOLD),
                (0.581, 0.044, BRONZE),
            ],
            10,
            1,
        )
        # An asymmetric hooked tooth and broad stone-splitting adze.
        tool.iron(
            [
                (-0.198, 0.060, 0.515, 0.526, "#ede2cd"),
                (-0.191, 0.058, 0.510, 0.540, EDGE),
                (-0.159, 0.046, 0.531, 0.588, "#69788a"),
                (-0.126, 0.026, 0.561, 0.623, IRON),
                (-0.082, 0.024, 0.578, 0.647, "#26303f"),
                (-0.058, 0.034, 0.565, 0.664, IRON),
                (-0.045, 0.040, 0.560, 0.679, BRONZE),
                (-0.038, 0.040, 0.559, 0.681, GOLD),
                (-0.030, 0.040, 0.560, 0.686, OXIDE),
                (0.015, 0.040, 0.559, 0.684, "#24404c"),
                (0.035, 0.039, 0.560, 0.680, "#1f3741"),
                (0.041, 0.039, 0.560, 0.679, GOLD),
                (0.053, 0.034, 0.572, 0.668, BRONZE),
                (0.064, 0.031, 0.581, 0.658, IRON),
                (0.106, 0.028, 0.567, 0.642, "#364456"),
                (0.173, 0.020, 0.550, 0.609, "#536578"),
                (0.206, 0.014, 0.525, 0.572, "#475367"),
                (0.216, 0.012, 0.515, 0.556, "#acc4ca"),
                (0.252, 0.007, 0.475, 0.502, EDGE),
                (0.268, 0.002, 0.458, 0.463, "#e2efe6"),
            ]
        )
        tool.inlay(0.041, 0.619, 0.0, 0.047, 0.034)
        tool.chase(
            [
                (0.031, 0.613, 0.064, 0.0037),
                (0.028, 0.625, 0.106, 0.0044),
                (0.024, 0.607, 0.14, 0.003),
                (0.020, 0.598, 0.173, 0.001),
            ]
        )
        tool.chase(
            [
                (0.026, 0.607, -0.126, 0.0007),
                (0.024, 0.621, -0.082, 0.0042),
                (0.034, 0.615, -0.058, 0.003),
            ]
        )
        tool.crown(0.7, 0.033)
        tool.tip = (0, 0.458, 0.268)
    else:
        tool.shaft(
            [
                (0.135, 0.020, LEATHER),
                (0.151, 0.024, WRAP),
                (0.180, 0.025, WRAP),
                (0.191, 0.027, OXIDE),
            ],
            10,
        )
        tool.shaft(
            [
                (0.169, 0.026, IRON),
                (0.184, 0.030, GOLD),
                (0.194, 0.032, BRONZE),
                (0.214, 0.034, OXIDE),
                (0.238, 0.041, IRON),
                (0.252, 0.044, BRONZE),
            ],
            12,
            1,
        )
        # Cross-peen, forged eye and replaceable bright steel striking face.
        tool.iron(
            [
                (-0.136, 0.043, 0.301, 0.323, EDGE),
                (-0.129, 0.044, 0.297, 0.331, "#8598a3"),
                (-0.099, 0.042, 0.277, 0.344, IRON),
                (-0.081, 0.039, 0.260, 0.357, OXIDE),
                (-0.059, 0.047, 0.253, 0.365, IRON),
                (-0.051, 0.053, 0.244, 0.371, BRONZE),
                (-0.043, 0.053, 0.243, 0.373, GOLD),
                (-0.034, 0.05, 0.245, 0.370, OXIDE),
                (0.038, 0.05, 0.245, 0.370, IRON),
                (0.048, 0.054, 0.241, 0.374, GOLD),
                (0.058, 0.054, 0.240, 0.373, BRONZE),
                (0.068, 0.051, 0.246, 0.367, "#303548"),
                (0.101, 0.058, 0.242, 0.370, IRON),
                (0.111, 0.060, 0.240, 0.372, "#748895"),
                (0.123, 0.060, 0.240, 0.372, EDGE),
                (0.130, 0.054, 0.247, 0.365, "#d3e9e9"),
            ]
        )
        tool.inlay(0.051, 0.307, 0, 0.051, 0.043)
        tool.chase(
            [(0.051, 0.286, 0.068, 0.004), (0.055, 0.301, 0.086, 0.0044), (0.058, 0.286, 0.101, 0.002)]
        )
        tool.chase(
            [(0.051, 0.328, 0.068, 0.004), (0.055, 0.313, 0.086, 0.0044), (0.058, 0.328, 0.101, 0.002)]
        )
        tool.chase(
            [
                (0.042, 0.308, -0.099, 0.002),
                (0.039, 0.308, -0.081, 0.0035),
                (0.047, 0.307, -0.059, 0.003),
            ]
        )
        tool.crown(0.393, 0.033)
        tool.tip = (0, 0.306, 0.130)
    print("LABOR TOOL", kind, len(tool.pos), [len(f) for f in tool.faces])
    assert sum(len(f) for f in tool.faces) <= 2500
    return tool
