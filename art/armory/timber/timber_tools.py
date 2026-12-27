"""The coppice axe and fletcher's knife on the native Iron Vigil grip.

+Y runs along the grip. The cutting face turns toward +Z.
Pigments and the contoured grip share the existing labor material groups.
"""

import sys, math
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "labor"))
from labor_tools import Tool, color, GOLD, BRONZE, HAFT, OXIDE, IRON, LEATHER, WRAP

TURQUOISE = "#47aca2"
LAGOON = "#1b5455"
BARK = "#9b643e"
ASH = "#d59761"
BLACK = "#20293b"
BAND = "#455a73"
GLASS = "#89a6bf"
LIGHT = "#e2f5f5"
AXE_EDGE = (0, 0.603, 0.199)
KNIFE_EDGE = (0, 0.142, 0.038)


def edge(tool, path):
    """A fullered blade swept from heel to toe, with a continuous honed bevel."""
    rows = []
    for y, back, top, r in path:
        # Counterclockwise in the section perpendicular to the tool's +Y.
        h = top - back

        def at(x, t, c):
            return ((r * x, y, back + h * t), color(c))

        terms = [
            (0.82, 0.055, BLACK),
            (0.55, 0, GLASS),
            (-0.55, 0, GLASS),
            (-0.82, 0.055, BLACK),
            (-1, 0.275, BAND),
            (-0.86, 0.52, "#495672"),
            (-0.67, 0.765, BLACK),
            (-0.59, 0.805, GLASS),
            (-0.1, 0.978, "#c9e4ed"),
            (0, 1, LIGHT),
            (0.1, 0.978, "#aed7e4"),
            (0.59, 0.805, GLASS),
            (0.67, 0.765, BLACK),
            (0.86, 0.52, "#3b4a65"),
            (1, 0.275, BAND),
        ]
        rows.append([at(*v) for v in terms])
    tool.rings(rows, 1, True)


def haft(tool):
    # Grip diameter at the leading glove stays constant even as the hand
    # slides. The carved ash flares and curves only beyond that span.
    rows = [
        (-0.129, 0.019, 0.002, HAFT),
        (-0.112, 0.024, 0.001, BARK),
        (-0.087, 0.018, 0, HAFT),
        (-0.065, 0.014, 0, LEATHER),
        (0.063, 0.0142, 0, LEATHER),
        (0.111, 0.0147, 0, BARK),
        (0.253, 0.0148, 0, HAFT),
        (0.318, 0.016, -0.002, BARK),
        (0.405, 0.019, -0.006, ASH),
        (0.465, 0.021, -0.004, BARK),
        (0.535, 0.022, 0.001, HAFT),
        (0.619, 0.023, 0, BARK),
        (0.679, 0.024, 0, HAFT),
    ]
    sections = []
    for y, r, z, tone in rows:
        ring = []
        for j in range(14):
            a = j * math.pi / 7
            # A light run of grain runs over the broad faces of the ash.
            fleck = (
                0.75 + 0.17 * math.cos(3 * a + y) + 0.12 * math.sin(8 * a - 0.67 * math.sin(y * 7))
            )
            ring.append(
                (
                    (math.cos(a) * r * 0.964, y, z - math.sin(a) * r * (1 if y < 0.28 else 1.16)),
                    color(tone, fleck),
                )
            )
        sections.append(ring)
    tool.rings(sections, 0)
    tool.shaft(
        [
            (-0.143, 0.010, OXIDE),
            (-0.139, 0.019, BRONZE),
            (-0.131, 0.023, GOLD),
            (-0.120, 0.023, BRONZE),
            (-0.116, 0.022, LEATHER),
        ],
        10,
        1,
    )
    tool.wrap(-0.067, 6, 0.021, 0.0148)
    tool.shaft(
        [
            (0.078, 0.0155, LEATHER),
            (0.085, 0.016, BARK),
            (0.233, 0.016, HAFT),
            (0.255, 0.0161, LEATHER),
        ],
        10,
        0,
    )
    tool.crown(0.273, 0.019)
    tool.shaft(
        [
            (0.480, 0.0262, OXIDE),
            (0.487, 0.028, BRONZE),
            (0.492, 0.0285, GOLD),
            (0.497, 0.028, LAGOON),
            (0.538, 0.028, TURQUOISE),
            (0.545, 0.029, BLACK),
            (0.553, 0.032, BRONZE),
            (0.565, 0.033, GOLD),
        ],
        12,
        1,
    )
    # Dark, raised thread and a bright collar interrupted at the blade seat.
    for p in (0.501, 0.516, 0.532):
        tool.shaft(
            [(p - 0.003, 0.0281, LAGOON), (p, 0.029, TURQUOISE), (p + 0.003, 0.0283, "#92e5ce")],
            12,
            0,
        )
    tool.crown(0.677, 0.030)


def inlay_twig(tool, surface):
    """Seat the brass underlay on both sides of the actual bevel triangles."""

    def height(y, z):
        outer = 0
        for a, b, c in surface:
            u, v = b - a, c - a
            det = u.y * v.z - u.z * v.y
            if abs(det) < 1e-11:
                continue
            i = ((y - a.y) * v.z - (z - a.z) * v.y) / det
            j = ((z - a.z) * u.y - (y - a.y) * u.z) / det
            if min(i, j, 1 - i - j) > -1e-4:
                outer = max(outer, a.x + u.x * i + v.x * j)
        assert outer > 0.005, (y, z, outer)
        return outer

    def leaf(center):
        # Follow every .005 m of the facet so even the pointed leaf ends stay
        # seated as the surface curves under them.
        rows = []
        for a, b in zip(center, center[1:]):
            n = max(1, math.ceil(math.dist(a, b) / 0.005))
            for step in range(n):
                rows.append(tuple(x + (y - x) * step / n for x, y in zip(a, b)))
        rows.append(center[-1])
        for sign in (-1, 1):
            cuts = []
            for y, z, w in rows:
                side = []
                for factor, offset, tone in (
                    (-1, -0.00024, "#99602f"),
                    (0, 0.00155, "#ffde91"),
                    (1, -0.00024, "#cb914d"),
                ):
                    pos = y + factor * sign * w
                    side.append(((sign * (height(pos, z) + offset), pos, z), color(tone)))
                cuts.append(side)
            tool.rings(cuts, 1)

    leaf(
        [
            (0.602, 0.037, 0.0042),
            (0.579, 0.069, 0.004),
            (0.574, 0.091, 0.0033),
            (0.579, 0.114, 0.0024),
            (0.604, 0.142, 0.0004),
        ]
    )
    leaf(
        [
            (0.577, 0.078, 0.002),
            (0.588, 0.087, 0.007),
            (0.606, 0.094, 0.011),
            (0.621, 0.111, 0.0004),
        ]
    )
    leaf(
        [
            (0.575, 0.098, 0.001),
            (0.556, 0.106, 0.007),
            (0.542, 0.116, 0.008),
            (0.531, 0.138, 0.0004),
        ]
    )
    leaf(
        [
            (0.578, 0.111, 0.003),
            (0.582, 0.122, 0.006),
            (0.584, 0.132, 0.004),
            (0.593, 0.144, 0.0003),
        ]
    )


def bearded():
    tool = Tool("wood")
    haft(tool)
    # Hardened poll, stepped eye and the narrowing throat of the beard.
    tool.iron(
        [
            (-0.082, 0.023, 0.566, 0.643, BLACK),
            (-0.077, 0.030, 0.56, 0.647, GLASS),
            (-0.068, 0.032, 0.558, 0.650, BAND),
            (-0.046, 0.029, 0.566, 0.646, BLACK),
            (-0.026, 0.034, 0.550, 0.661, IRON),
            (0.011, 0.035, 0.55, 0.666, BAND),
            (0.039, 0.031, 0.548, 0.668, BLACK),
            (0.072, 0.025, 0.527, 0.678, BAND),
        ]
    )
    # With nine degrees of downswing the center of the edge meets the log
    # first. The V nicks on either side sit above this contact tangent.
    points = [
        (0.428, 0.161, 0.003, 0.005),
        (0.442, 0.147, 0, 0.008),
        (0.46, 0.126, 0, 0.010),
        (0.479, 0.119, 0, 0.013),
        (0.487, 0.111, 0.009, 0.014),
        (0.493, 0.106, 0, 0.015),
        (0.519, 0.084, 0, 0.019),
        (0.538, 0.023, 0, 0.021),
        (0.563, 0.005, 0, 0.026),
        (0.59, 0.001, 0, 0.028),
        (0.603, 0.001, 0, 0.028),
        (0.63, 0.002, 0, 0.028),
        (0.656, 0.004, 0, 0.026),
        (0.671, 0.015, 0.005, 0.023),
        (0.676, 0.026, 0, 0.022),
        (0.694, 0.050, 0, 0.018),
        (0.709, 0.071, 0, 0.014),
        (0.728, 0.103, 0, 0.011),
        (0.739, 0.13, 0.003, 0.008),
    ]
    plane = []
    for y, root, nick, w in points:
        d = y - AXE_EDGE[1]
        rim = AXE_EDGE[2] + math.tan(math.radians(-9)) * d - 1.57 * d * d - nick
        assert rim > root
        plane.append((y, root, rim, w))
    first = len(tool.faces[1])
    edge(tool, plane)
    surface = [tuple(tool.pos[i] for i in face) for face in tool.faces[1][first:]]
    tool.inlay(0.034, 0.606, 0.015, 0.040, 0.034, tip="#95ffef")
    inlay_twig(tool, surface)
    tool.tip = AXE_EDGE
    return tool


def knife():
    tool = Tool("fletch")
    # Hazel and oxblood scales taper to a bronze ferrule and hooked stop.
    tool.shaft(
        [
            (-0.1, 0.011, LEATHER),
            (-0.094, 0.021, BARK),
            (-0.078, 0.020, HAFT),
            (-0.062, 0.01445, LEATHER),
            (0.043, 0.01445, WRAP),
            (0.064, 0.017, LEATHER),
            (0.079, 0.016, HAFT),
        ],
        12,
    )
    tool.crown(-0.099, 0.019)
    tool.wrap(-0.060, 5, 0.020, 0.0149)
    tool.shaft(
        [
            (0.054, 0.015, BLACK),
            (0.060, 0.020, BRONZE),
            (0.066, 0.021, GOLD),
            (0.073, 0.021, TURQUOISE),
            (0.082, 0.016, BLACK),
        ],
        12,
        1,
    )
    edge(
        tool,
        [
            (0.072, -0.011, 0.011, 0.009),
            (0.086, -0.014, 0.017, 0.010),
            (0.102, -0.014, 0.027, 0.008),
            (0.119, -0.011, 0.034, 0.007),
            (0.142, -0.009, 0.038, 0.006),
            (0.162, -0.007, 0.036, 0.005),
            (0.183, -0.001, 0.031, 0.004),
            (0.198, 0.009, 0.026, 0.003),
            (0.210, 0.019, 0.021, 0.001),
        ],
    )
    tool.inlay(0.008, 0.102, 0.005, 0.014, 0.011, tip="#94f3ee")
    tool.tip = KNIFE_EDGE
    return tool


def sculpt(kind):
    return {"wood": bearded, "fletch": knife}[kind]()
