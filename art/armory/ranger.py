"""Kestrel. Falconer's field coat fitted to the native Vigil Gaze armature.
Blender --background Oathbound-Armory.blend -P ranger.py -- OUT
"""

import bpy, sys, json, os
from pathlib import Path
from math import copysign as mathcopysign

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regalia_mesh import (
    Loom,
    V,
    X,
    Y,
    Z,
    pi,
    sin,
    cos,
    sqrt,
    g,
    torso,
    blend,
    lattice,
    clamp,
    mix,
    ease,
    unit,
    cat,
)

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("vigil_gaze_v1") and len(rig.data.bones) == 213
palette = {
    "wool": ["Cloth", "536450", "235343", "284365"],
    "shadow": ["Cloth", "302936", "162d31", "101e35"],
    "shell": ["Cloth", "836044", "446d52", "447198"],
    "quill": ["Cloth", "eadbaa", "c4c890", "bbe3e8"],
    "rufous": ["Cloth", "b05336", "af623a", "a23d37"],
    "hide": ["Leather", "84472c", "6f4632", "533737"],
    "sole": ["Leather", "482723", "483128", "34272b"],
    "brass": ["Brass", "c19450", "c09c5f", "c6a66b"],
    "edge": ["Silver", "f8d595", "f6d897", "e5dfc1"],
    "glass": ["Silver", "99d99c", "faab4d", "85ddf2"],
}
replace = [
    "chest",
    "cloak",
    "waist",
    "hands.L",
    "hands.R",
    "legs.L",
    "legs.R",
    "neck",
    "headgear",
    "shoulders.L",
    "shoulders.R",
]


def robe(d):
    d.section = "Wool shell and short wrap"
    stations = [
        (846, 186, 112, 110),
        (892, 196, 111, 116),
        (940, 187, 110, 115),
        (985, 165, 95, 113),
        (1035, 153, 86, 103),
        (1090, 149, 91, 94),
        (1130, 155, 99, 97),
        (1181, 167, 105, 101),
        (1231, 183, 112, 108),
        (1286, 198, 119, 111),
        (1340, 209, 122, 116),
        (1389, 214, 113, 115),
        (1438, 218, 96, 110),
        (1479, 190, 82, 94),
        (1511, 112, 70, 79),
    ]

    def profile(z):
        j = next((k for k, row in enumerate(stations[1:]) if z < row[0]), len(stations) - 2)
        a, b = stations[j], stations[j + 1]
        t = clamp((z - a[0]) / (b[0] - a[0]))
        return [mix(a[i], b[i], t) for i in (1, 2, 3)]

    def shirt(a, z, h=0):
        w, f, r = profile(z)
        pleat = (4.8 * sin(8 * a - z * 0.016) + 3 * sin(13 * a + z * 0.027)) * g(z, 1120, 118)
        y = -cos(a)
        return V((sin(a) * (w + h + pleat), y * ((f if y < 0 else r) + h + pleat), z))

    def tw(u, v, p):
        return torso(p.z)

    def under(u, v):
        a = 2 * pi * u
        z0 = 918.5 + 16 * sin(a + 0.35) - 8 * cos(4 * a - 0.41)
        return shirt(a, mix(z0, 1511, v))

    d.grid(
        "shadow",
        (51, 22),
        (31, 12),
        under,
        tw,
        lambda u, v, p: 0.78 + 0.16 * sin(14 * pi * u + v),
        True,
        uv=(2.7, 1.6),
    )
    d.cord("hide", (50, 19), lambda t: under(t, 0), 5.4, tw)

    # Canted cut at the lower ribs. The left leaf crosses beneath the
    # shoulder strap; the upper rim folds into the throat guard.
    def shell(u, v):
        a = 2 * pi * u
        base = 1096 + 23 * cos(a - 1.55) - 83 * g(cos(a), 1, 0.104) - 74 * g(cos(a), -1, 0.083)
        z = mix(base, 1518, v)
        return shirt(a, z, 13 + 3 * sin(10 * a + 3 * v) * g(v, 0.2, 0.24))

    d.grid(
        "wool",
        (57, 24),
        (21, 9),
        shell,
        tw,
        lambda u, v, p: 0.8 + 0.14 * g(v, 0.64, 0.32) - 0.14 * cos(8 * pi * u + v),
        True,
        uv=(3.1, 1.43),
    )

    def edge(t, k):
        return shell(t, k) + V((sin(2 * pi * t) * 3, -cos(2 * pi * t) * 3, 0))

    d.grid("hide", (55, 22), (5, 3), lambda u, v: edge(u, 0.063 * v), tw, wrap=True, uv=(3, 0.14))
    d.cord("brass", (50, 21), lambda t: edge(t, 0), 3.5, tw)
    d.cord("edge", (53, 0), lambda t: edge(t, 0.071), 1.52, tw, k=4)
    for side in [-1, 1]:

        def lapel(u, v):
            a = side * mix(0.95 + 0.40 * u, 0.059 + 0.26 * u, v)
            return shirt(a, 1472 - 203 * v + 36 * sin(pi * v) * u, 24 + 8 * sin(pi * u))

        d.grid(
            "shell",
            (10, 5),
            (16, 7),
            lapel,
            tw,
            lambda u, v, p: 0.76 + 0.22 * sin(pi * u),
            flip=side > 0,
            uv=(0.35, 1.12),
        )
        d.cord("brass", (18, 8), lambda t: lapel(1, t), 3.4, tw)
        d.cord("sole", (18, 8), lambda t: lapel(0, t), 4.6, tw)
        # Asymmetric leather stiffeners at the exposed lower ribs.
        for j in range(3):

            def dart(u, v):
                z = 1154 + 38 * j - 43 * v + 24 * u
                ang = side * (0.48 + 0.82 * v + 0.08 * j)
                return shirt(ang, z, 23 + 5 * sin(pi * u))

            d.grid(
                "hide",
                (6, 3),
                (16, 6),
                dart,
                tw,
                lambda u, v, p: 0.64 + 0.32 * sin(pi * u),
                stage=2,
                uv=(0.12, 0.82),
            )
            p = dart(0.56, 0.072)
            d.bead("brass", p - Y * 4, (6, 4, 6), torso(p.z), segments=(7, 4), rings=(5, 3), stage=2)

        def lacing(t):
            return shirt(side * (0.554 + 0.152 * t), 1147 + 99 * t, 28)

        d.cord("sole", (17, 7), lacing, 4.6, tw, stage=2)
        for j in range(3):
            d.cord(
                "brass",
                (9, 4),
                lambda t: shirt(side * (0.53 + 0.08 * j + 0.17 * t), 1162 + 38 * j - 7 * t, 30),
                2.6,
                tw,
                stage=2,
            )
    d.section = "Cross-body quiver sling"

    def strap(u, v):
        a = mix(-1.02, 1.11, v) + 0.11 * sin(4.35 * v) + (0.35 + 0.12 * v) * (u - 0.5)
        return shirt(
            a,
            1507 - 541 * v + 20 * u,
            6 + 32 * ease((v - 0.078) / 0.136) - 19 * ease((v - 0.79) / 0.15) + 6 * sin(pi * u),
        )

    d.grid(
        "sole",
        (10, 5),
        (30, 12),
        strap,
        tw,
        lambda u, v, p: 0.64 + 0.28 * sin(pi * u),
        flip=True,
        uv=(0.3, 2),
    )
    for edge in [0, 1]:
        d.cord("hide", (32, 12), lambda t: strap(edge, t), 5.6, tw)
        if not d.low:
            d.cord("brass", 38, lambda t: strap(0.07 + 0.86 * edge, t) - Y * 2, 1.29, tw, k=4)
    p = strap(0.46, 0.332) - Y * 6
    d.bead("brass", p, (31, 11, 32), "chest")
    d.bead("sole", p - Y * 7, (25, 11, 26), "chest")
    d.bead("glass", p - Y * 15 - Z * 4, (17, 10, 21), "chest")
    d.bead("edge", p - Y * 19 + Z * 7, (19, 9, 8), "chest", segments=(12, 6), rings=(6, 4))
    d.cord("edge", (8, 4), lambda t: p - Y * 19 + Z * (13 + 12 * t) + X * t * t * 7, 3.1, "chest")
    # Paired sling keepers, with a brass tang that seats in the lower hole.
    for t in [0.232, 0.271, 0.614, 0.783]:
        d.grid(
            "brass",
            (11, 5),
            (5, 3),
            lambda u, v: strap(u, t + 0.024 * v) - Y * 5,
            tw,
            stage=2,
            uv=(0.24, 0.07),
        )
        if not d.low:
            p = strap(0.5, t + 0.012) - Y * 8
            d.bead("edge", p, (6, 5, 6), torso(p.z), segments=7, rings=5, stage=2)
    scarf(d)
    quiver(d)
    bracers(d)
    mantle(d)
    tassets(d)
    cap(d)


def scarf(d):
    d.section = "Bias-cut travelling scarf"

    def fold(u, v):
        a = 2 * pi * u
        base = 1429 + 22 * cos(a + 0.43) - 62 * g(cos(a - 0.25), 1, 0.153)
        z = mix(base, 1549 + 16 * sin(a + 0.26) - 10 * cos(a), v) + 6 * sin(11 * v + 2 * a)
        # Lift the bias-cut sides to rest on the deltoids. The front V
        # keeps enough slack to roll over the leather strap on bow draw.
        shoulder = abs(sin(a)) ** 3.3
        z += shoulder * cat([102, 84, 56, 25, 4], v)
        w = cat([229, 223, 162, 107, 90], v) + 7 * sin(13 * v + cos(a))
        r = cat([164, 167, 143, 103, 73], v) + 8 * cos(17 * v - sin(a - 0.5))
        return V((w * sin(a), -r * cos(a), z))

    d.grid(
        "rufous",
        (46, 18),
        (16, 7),
        fold,
        "chest",
        lambda u, v, p: 0.69 + 0.26 * cos(15 * v + sin(2 * pi * u)),
        True,
        uv=(2.6, 0.7),
    )
    d.cord("rufous", (41, 18), lambda u: fold(u, 0.92), 8, "chest")
    d.cord("hide", (45, 19), lambda u: fold(u, 0), 4.2, "chest")
    d.cord("brass", (40, 0), lambda u: fold(u, 1), 1.85, "chest", k=4)

    # Streamer crosses the free side of the harness and follows the
    # original four-row scarf chain on forward movement.
    def pennant(u, v):
        x = 137 + 147 * v + 53 * sin(3.51 * v) + (u - 0.5) * (77 + 35 * v)
        y = 114 + 194 * v + 15 * sin(pi * u * 3 + v * 4) + 12 * cos(pi * 4 * v)
        z = 1487 - v * (477 - 63 * u + 47 * sin(pi * u)) - 21 * sin(3 * pi * v)
        return V((x, y, z))

    def ribbon(u, v, p):
        f = 3 * clamp(v)
        a = min(2, int(f))
        s = f - a
        return {
            f"cloth.streamL.{a+j:02}.{i:02}": ((s if j else 1 - s) * (u if i else 1 - u))
            for i in [0, 1]
            for j in [0, 1]
        }

    d.grid(
        "rufous",
        (14, 7),
        (27, 13),
        pennant,
        ribbon,
        lambda u, v, p: 0.73 + 0.18 * cos(3 * pi * u + 4 * v),
        uv=(0.29, 1.8),
    )
    d.cord(
        "brass",
        (31, 11),
        lambda t: pennant(0.13, t) + Y * 2,
        2.4,
        lambda u, v, p: ribbon(0.13, v, p),
        stage=2,
    )


def quiver(d):
    d.section = "Fletcher's quiver"
    base = V((137, 159, 966))
    mouth = V((-177, 189, 1510))
    axis = unit(mouth - base)
    right = axis.cross(-Y).normalized()
    rear = axis.cross(right)

    def point(a, t, r):
        return mix(base, mouth, t) + (right * cos(a) + rear * sin(a)) * r

    # Hard leather stays and brass heel. The open throat has a dark inset
    # so that the arrows emerge from a proper pocket.
    def tube(u, v):
        return point(2 * pi * u, v, cat([43, 53, 52, 58, 71], v) + 1.42 * cos(8 * pi * u))

    d.grid(
        "hide",
        (28, 12),
        (22, 8),
        tube,
        "chest",
        lambda u, v, p: 0.76 + 0.15 * sin(8 * pi * u - 3 * v),
        True,
        uv=(1.42, 2.36),
    )
    for t, r in [(0.023, 47), (0.117, 53), (0.714, 56), (0.907, 67), (0.997, 72)]:
        d.cord("brass", (25, 11), lambda u: point(2 * pi * u, t, r), 5.6, "chest")
    for t in [0.12, 0.28, 0.48]:
        d.cord("sole", (18, 7), lambda v: tube(t, v), 4.2, "chest", stage=2)
    d.grid(
        "sole",
        (24, 12),
        (7, 3),
        lambda u, v: point(2 * pi * u, 0.991 - 0.09 * v, 70 - 69 * v),
        "chest",
        wrap=True,
        uv=(0.72, 0.36),
    )
    d.bead("sole", base, (49, 45, 37), "chest")
    # Staggered nocks and split vanes on two sides of each shaft.
    for j, (a, r, h) in enumerate(
        [(0.0, 38, 187), (2.3, 38, 214), (4.3, 38, 177), (0.91, 51, 143), (3.31, 51, 164)]
    ):
        tier = 1 if j < 3 else j - 1
        p = point(a, 0.976, r)
        direction = unit(axis + right * 0.067 * cos(a) + rear * 0.10 * sin(a))
        lateral = direction.cross(Y).normalized()
        n = lateral.cross(direction).normalized()
        d.cord("brass", (11, 4), lambda t: p + direction * t * h, 5.6, "chest", stage=tier)
        d.cord("edge", (6, 3), lambda t: p + direction * (h - 12 + t * 12), 7.3, "chest", stage=tier)
        for side in [-1, 1]:

            def feather(u, v):
                return (
                    p
                    + direction * (h - 103 + v * 84 + 8 * u)
                    + side * lateral * (5 + u * (11 + 10 * v) * sin(0.32 + v * 2.27))
                    + n * 4 * sin(pi * u)
                )

            d.grid(
                "quill" if j % 2 else "rufous",
                (5, 3),
                (9, 5),
                feather,
                "chest",
                lambda u, v, p: 0.6 + 0.40 * v,
                flip=side > 0,
                stage=tier,
                uv=(0.14, 0.4),
            )
            if not d.low:
                d.cord("sole", 6, lambda t: feather(t, 0.71), 1.41, "chest", stage=tier, k=4)
    p = tube(0.25, 0.57) + Y * 4
    d.bead("brass", p, (34, 9, 37), "chest", stage=3)
    d.bead("sole", p + Y * 6, (27, 9, 30), "chest", stage=3)
    d.cord("edge", (12, 6), lambda t: p + Y * 14 + axis * (64 * t - 21), 3.1, "chest", stage=3)
    for sign in [-1, 1]:
        d.cord(
            "edge",
            (9, 4),
            lambda t: p + Y * 14 + axis * (16 - 22 * t) + right * sign * 18 * t,
            lambda t: 2 + 5 * sin(pi * t),
            "chest",
            stage=3,
        )


def bracers(d):
    for sign, side in [(1, "L"), (-1, "R")]:
        d.section = "Draw sleeve " + side
        a = V((198 * sign, 0, 1460))
        b = V((327 * sign, -11, 1190))
        c = V((407 * sign, -27, 971))
        arm = "upper_arm." + side
        fore = "forearm." + side

        def segment(t, phi, r):
            p, q = (a, b) if t < 1 else (b, c)
            center = mix(p, q, t if t < 1 else t - 1)
            axis = unit(q - p)
            outer = unit(axis.cross(Y)) * sign
            depth = axis.cross(outer) * sign
            return center + r * (outer * cos(phi) + depth * sin(phi))

        def sleeve(u, v):
            phi = 2 * pi * u
            radius = cat([1, 58, 81, 81, 79, 75, 65, 62, 57, 54, 53, 51, 48, 43, 37], v)
            t = -0.212 + 2.14 * v
            gather = (3.5 * sin(6 * phi + 5 * v) + 2.1 * sin(9 * phi - v * 12)) * g(v, 0.34, 0.124)
            gather += 6 * g(v, 0.538, 0.08) * sin(29 * pi * v + 1.29 * sin(phi * 2))
            return segment(t, phi, radius + gather)

        def sw(u, v, p):
            return blend(arm, fore, ease((v - 0.496) / 0.134))

        d.grid(
            "wool",
            (30, 12),
            (33, 15),
            sleeve,
            sw,
            lambda u, v, p: 0.79 + 0.15 * cos(12 * pi * u + v * 3) - 0.11 * g(v, 0.54, 0.05),
            True,
            flip=sign < 0,
            uv=(1.46, 1.7),
        )
        for t in [0.31, 0.41]:
            d.grid(
                "hide",
                (24, 11),
                (5, 3),
                lambda u, v: segment(t + v * 0.091, 2 * pi * u, 89 - 16 * t + 4 * sin(pi * v)),
                arm,
                wrap=True,
                flip=sign < 0,
                uv=(1.22, 0.19),
            )
            d.cord("brass", (26, 11), lambda u: segment(t, 2 * pi * u, 90 - 16 * t), 2.9, arm)
        # A thin backing runs beneath both vambraces. The inside of the
        # bow arm is smooth so the string can glide free on release.
        d.section = "String guard " + side

        def vambrace(u, v, h=0):
            a = 2 * pi * u
            t = 1.165 + 0.731 * v
            r = cat([67, 64, 57, 56, 49, 45], v)
            return segment(t, a, r + h + 2.5 * cos(4 * a))

        d.grid(
            "sole",
            (24, 12),
            (12, 6),
            vambrace,
            fore,
            lambda u, v, p: 0.83 + 0.14 * cos(6 * pi * u),
            True,
            flip=sign < 0,
            uv=(1, 0.78),
        )
        for t in [0, 0.93]:
            d.grid(
                "hide",
                (23, 11),
                (5, 3),
                lambda u, v: vambrace(u, t + 0.07 * v, 5),
                fore,
                wrap=True,
                flip=sign < 0,
                uv=(1.04, 0.19),
            )
            d.cord("brass", (24, 12), lambda u: vambrace(u, t, 6), 3, fore)

        def cover(u, v, r=0):
            a = (u - 0.5) * (0.62 if side == "L" else 0.47)
            f = 1 - abs(u * 2 - 1)
            return vambrace(a, 0.08 + 0.15 * (1 - f) + v * (0.55 + 0.20 * f), 10 + r + 5 * sin(pi * u))

        d.grid(
            "hide",
            (23, 10),
            (14, 6),
            cover,
            fore,
            lambda u, v, p: 0.65 + 0.27 * sin(pi * u),
            flip=sign < 0,
            uv=(0.92, 0.69),
        )
        for t in [0, 1]:
            d.cord("brass", (24, 10), lambda u: cover(u, t), 3.8, fore)
            d.cord("brass", (13, 6), lambda v: cover(t, v), 2.6, fore)
        for j in range(2):

            def band(u, v):
                t = 0.15 + j * 0.27 + 0.24 * v
                return cover(u, t, 6.4 - 3 * v)

            d.grid(
                "shell",
                (21, 9),
                (7, 3),
                band,
                fore,
                lambda u, v, p: 0.5 + 0.42 * sin(pi * u),
                flip=sign < 0,
                stage=2 + j,
                uv=(1, 0.25),
            )
            d.cord("edge", (21, 9), lambda u: band(u, 0), 2.6, fore, stage=2 + j)
        if side == "L":
            p = cover(0.48, 0.65, 9)
            d.bead("brass", p, (12, 20, 19), fore, stage=2)
            d.bead("glass", p + X * 9, (9, 11, 12), fore, stage=2)


def mantle(d):
    # The bow shoulder opens into a layered falcon mantle. Each feather
    # wraps over the deltoid with its own rachis, split vane and relieved tip.
    d.section = "Falcon wing mantle"
    shoulder = V((198, 0, 1460))
    elbow = V((327, -11, 1190))
    axis = unit(elbow - shoulder)
    side = unit(axis.cross(Y))
    depth = unit(axis.cross(side))

    def contact(phi, t, r):
        return mix(shoulder, elbow, t) + (side * cos(phi) + depth * sin(phi)) * r

    def cap(u, v):
        phi = (u - 0.5) * 4.08
        return contact(phi, -0.12 + 0.65 * v, cat([43, 94, 103, 105, 111], v))

    d.grid("sole", (31, 12), (17, 7), cap, "upper_arm.L", uv=(1.39, 0.56))
    d.cord("brass", (31, 12), lambda u: cap(u, 0.995), 5, "upper_arm.L")
    rows = [
        (8, 0.088, 0.83, 131, "shadow", 1),
        (7, 0.014, 0.66, 141, "shell", 1),
        (6, -0.044, 0.48, 143, "wool", 2),
        (5, -0.071, 0.34, 137, "shell", 3),
    ]
    for k, (n, start, span, r, col, tier) in enumerate(rows):
        for i in range(n):
            f = i / (n - 1)
            phi = (f - 0.5) * 3.69 + 0.072 * (k % 2)
            length = span * (1 - 0.38 * abs(2 * f - 1) + 0.05 * sin(i * 2.71))

            def plume(u, v, lift=0):
                w = 2 * u - 1
                vane = (0.285 + 0.025 * k) * cat([0.41, 0.95, 1.0, 0.72, 0.26, 0.012], v)
                slit = 1 - 0.26 * g(v, 0.64 + 0.033 * sin(i), 0.042) * max(0, w)
                a = phi + w * vane * slit + 0.145 * v + 0.07 * sin(pi * v)
                t = start + length * v
                rad = cat([68, r - 22, r, r + 15, r + 29], v) - 7 * w * w + lift
                return contact(a, t, rad) + axis * 5 * abs(w)

            def shade(u, v, p):
                sc = 0.57 + 0.28 * sin(pi * v) + 0.112 * cos(pi * u)
                return sc * (0.81 if u > 0.5 else 1) * (0.78 if 0.70 < v < 0.81 else 1)

            d.grid(col, (11, 5), (17, 7), plume, "upper_arm.L", shade, stage=tier, uv=(0.3, 0.9))
            if not d.low:
                d.cord(
                    "brass",
                    17,
                    lambda v: plume(0.5, v, 2),
                    lambda t: 2.3 - 1.67 * t,
                    "upper_arm.L",
                    stage=tier,
                    k=4,
                )
            if k == 3 or k == 1 and i in [1, 3, 5]:
                d.grid(
                    "quill",
                    (9, 4),
                    (5, 3),
                    lambda u, v: plume(u, 0.675 + 0.106 * v, 1.72),
                    "upper_arm.L",
                    stage=tier,
                    uv=(0.3, 0.14),
                )
    p = contact(1.13, 0.105, 123)
    forward = side * cos(1.13) + depth * sin(1.13)
    d.bead("sole", p, (32, 24, 33), "upper_arm.L", stage=2)
    d.bead("brass", p + forward * 9, (26, 21, 28), "upper_arm.L", stage=2)
    d.bead("glass", p + forward * 24, (17, 16, 19), "upper_arm.L", stage=2)
    d.cord(
        "brass",
        (24, 10),
        lambda t: contact(0.16 + t * 1.08, 0.022 + 0.07 * t, 119),
        5,
        "upper_arm.L",
        stage=3,
    )


def tassets(d):
    d.section = "Hunting belt"

    def hip(u, v, h=0):
        a = 2 * pi * u
        width = cat([218, 211, 200, 179, 152], v) + h
        depth = cat([147, 141, 134, 121, 97], v) + h
        return V((width * sin(a), -depth * cos(a), 939 + 137 * v + 27 * sin(a - 0.2)))

    def bw(u, v, p):
        return torso(p.z)

    d.grid(
        "shadow",
        (49, 19),
        (11, 6),
        hip,
        bw,
        lambda u, v, p: 0.68 + 0.24 * cos(16 * v + sin(u * 2 * pi)),
        True,
        uv=(2.8, 0.62),
    )
    d.grid(
        "hide", (49, 19), (8, 4), lambda u, v: hip(u, 0.23 + 0.54 * v, 7), bw, wrap=True, uv=(3, 0.32)
    )
    for t in [0.239, 0.76]:
        d.cord("sole", (51, 22), lambda u: hip(u, t, 9), 5, bw)
        if not d.low:
            d.cord("brass", 53, lambda u: hip(u, t + 0.044 * (1 if t < 0.5 else -1), 10), 1.56, bw, k=4)
    for t in [0.1, 0.31, 0.45, 0.55, 0.76, 0.86]:
        d.grid(
            "sole",
            (5, 3),
            (7, 4),
            lambda u, v: hip(t + 0.023 * u, 0.14 + 0.69 * v, 14),
            bw,
            uv=(0.12, 0.26),
        )
        p = hip(t + 0.012, 0.684, 18)
        d.bead("brass", p, (6, 6, 6), torso(p.z), segments=(7, 4), rings=(5, 3))
    p = hip(0.02, 0.475, 16)
    d.bead("brass", p, (46, 13, 38), "pelvis")
    d.bead("sole", p - Y * 9, (38, 11, 31), "pelvis")
    for i in range(2):
        d.cord(
            "edge",
            (14, 6),
            lambda t: p - Y * 20 + V(((t - 0.5) * 56, 0, 17 - 16 * i - 27 * (1 - abs(2 * t - 1)))),
            4.2,
            "pelvis",
        )
    # A travelling satchel is offset away from the sword arm.
    d.section = "Leather field case"

    def pouch(u, v):
        a = 2 * pi * u
        x = 186 + 73 * mathcopysign(abs(sin(a)) ** 0.55, sin(a))
        y = -123 - 34 * mathcopysign(abs(cos(a)) ** 0.54, cos(a))
        z = 934 + 109 * v + 11 * sin(a)
        return V((x, y + (x - 184) * 0.64, z))

    d.grid("hide", (21, 9), (8, 4), pouch, "pelvis", wrap=True, uv=(1, 0.5))
    d.bead("sole", (190, -123, 938), (57, 28, 12), "pelvis")

    def flap(u, v):
        x = 186 + 149 * (u - 0.5)
        return V(
            (
                x,
                -124 + 49 * cos(2.55 * v) + (x - 184) * 0.64,
                1030 + 21 * sin(4 * v) - 63 * v**3 + 14 * u,
            )
        )

    d.grid("sole", (17, 7), (16, 7), flap, "pelvis", uv=(0.65, 0.51))
    d.cord("brass", (19, 8), lambda u: flap(u, 1), 2.8, "pelvis")
    d.bead("brass", flap(0.52, 0.94) - Y * 4, (12, 9, 11), "pelvis")
    # Side tassets are cut away at the front to leave both knees free.
    for sign, side in [(1, "L"), (-1, "R")]:
        d.section = "Field guards " + side
        bone = "thigh." + side

        def leg(u, v, h=0):
            a = 2 * pi * u
            radius = cat([87, 94, 93, 83, 79], v) + h
            return V((sign * (101 + radius * sin(a)), -radius * cos(a) + 3 - 11 * v, 932 - 341 * v))

        def legw(u, v, p):
            return blend("pelvis", bone, ease((963 - p.z) / 115))

        d.grid(
            "shadow",
            (27, 11),
            (15, 7),
            leg,
            legw,
            lambda u, v, p: 0.69 + 0.18 * cos(12 * pi * u - v * 5),
            True,
            flip=sign > 0,
            uv=(1.12, 1.11),
        )
        for t in [0.64, 0.89]:
            d.grid(
                "hide",
                (24, 11),
                (4, 3),
                lambda u, v: leg(u, t + 0.071 * v, 5),
                bone,
                wrap=True,
                flip=sign > 0,
                uv=(1, 0.16),
            )
            d.cord("sole", (25, 11), lambda u: leg(u, t, 6), 3.6, bone)

        # A side-mounted knee guard protects a crouched archer without
        # blocking flexion. The open knee remains visually distinct.
        def knee(u, v):
            a = -0.27 + 1.69 * u
            r = 75 + 5 * sin(pi * v) + 7 * sin(pi * u)
            return V(
                (
                    sign * (104 + r * sin(a)),
                    -12 - r * cos(a),
                    586 - 125 * v + 36 * sin(pi * u) * (1 - v) + 40 * v * abs(2 * u - 1),
                )
            )

        def kw(u, v, p):
            return blend(bone, "shin." + side, ease((553 - p.z) / 98))

        d.grid(
            "sole",
            (15, 7),
            (10, 5),
            knee,
            kw,
            lambda u, v, p: 0.72 + 0.22 * sin(pi * u),
            flip=sign > 0,
            uv=(0.61, 0.41),
            stage=2,
        )
        d.cord("brass", (15, 7), lambda t: knee(t, 0.98), 3, lambda u, v, p: kw(v, 0.98, p), stage=2)
        d.grid(
            "shell",
            (13, 6),
            (8, 4),
            lambda u, v: knee(0.11 + 0.79 * u, 0.16 + 0.63 * v) + V((4 * sign, -5, 0)),
            kw,
            flip=sign > 0,
            uv=(0.46, 0.31),
            stage=3,
        )
        for band in [0.17, 0.77]:
            d.cord(
                "brass",
                (16, 7),
                lambda t: knee(0.1 + 0.8 * t, band) + V((6 * sign, -7, 0)),
                3.6,
                lambda u, v, p: kw(v, band, p),
                stage=3,
            )
        p = knee(0.41, 0.466) + V((6 * sign, -9, 0))
        d.bead("edge", p, (8, 6, 11), kw(0.41, 0.466, p), segments=(8, 5), rings=(5, 3), stage=3)

        def cut(u, v, h=0):
            a = -0.049 + 0.615 * u - 0.016 * v
            phi = 2 * pi * a
            radius = cat([114, 127, 137, 148, 154], v) + h
            extension = (
                (295 if side == "L" else 253)
                + 44 * cos(pi * (u - 0.5))
                - 55 * abs(2 * u - 1)
                + 21 * sin(4 * pi * u)
            )
            return V(
                (
                    sign * (97 + radius * sin(phi)),
                    -6 - radius * cos(phi) + 19 * v,
                    984 + 16 * sign - v * extension,
                )
            )

        def tassetw(u, v, p):
            weight = blend(
                bone, lattice("side" + side, v * 0.55, 1 - u), 0.131 * ease((v - 0.52) / 0.42)
            )
            return blend("pelvis", weight, ease((975 - p.z) / 95))

        d.grid(
            "sole",
            (25, 11),
            (16, 7),
            cut,
            tassetw,
            lambda u, v, p: 0.68 + 0.19 * sin(6 * pi * u + v),
            flip=sign > 0,
            uv=(1.25, 0.88),
        )
        d.cord("brass", (25, 11), lambda u: cut(u, 1), 3.8, lambda u, v, p: tassetw(v, 1, p))
        for j in range(3):

            def panel(u, v):
                return cut(u, (2 - j) * 0.252 + 0.065 + 0.34 * v, 5 + 6 * v)

            def pw(u, v, p):
                return tassetw(u, (2 - j) * 0.252 + 0.065 + 0.34 * v, p)

            d.grid(
                "hide" if j == 2 else "shell",
                (24, 11),
                (7, 4),
                panel,
                pw,
                lambda u, v, p: 0.58 + 0.31 * v,
                flip=sign > 0,
                uv=(1.3, 0.32),
                stage=j + 1,
            )
            d.cord(
                "brass", (25, 11), lambda u: panel(u, 1), 3.6, lambda u, v, p: pw(v, 1, p), stage=j + 1
            )
            for t in (0.16, 0.66):
                p = panel(t, 0.77)
                d.bead("edge", p, (6, 6, 6), pw(t, 0.77, p), segments=(7, 4), rings=(4, 3), stage=j + 1)


def cap(d):
    d.section = "Swept falconer cap"
    d.hat = True

    # The lower leather skullcap hugs the cheekbone, so a visible lock
    # cannot clip through the band while the head is turning.
    def fit(u, v, h=0):
        a = 2 * pi * u
        w = cat([112, 117, 112, 93, 55, 4], v)
        z0 = 1621 + 121 * ease((cos(a) + 0.26) / 0.98) + 16 * g(abs(sin(a)), 0.963, 0.056)
        return V((sin(a) * (w + h), -cos(a) * (w + 7 + h) + 11, mix(z0, 1858, v)))

    d.grid(
        "sole",
        (40, 16),
        (15, 7),
        fit,
        "head",
        lambda u, v, p: 0.72 + 0.16 * sin(pi * v),
        True,
        uv=(1.8, 0.64),
    )
    d.cord("brass", (39, 16), lambda t: fit(t, 0), 2.7, "head")

    def crown(u, v):
        a = 2 * pi * u
        width = cat([130, 143, 138, 108, 58, 2], v)
        r = cat([125, 138, 143, 127, 81, 3], v)
        ripple = 6 * sin(7 * a + 3 * v) + 3 * sin(5 * a - 3 * v)
        base = 1730 + 36 * cos(a) + 15 * sin(a - 0.17)
        x = sin(a) * (width + ripple * sin(pi * v)) - 67 * v * v
        y = -cos(a) * (r + ripple * sin(pi * v)) + 15 + 156 * v**2.02
        z = base + (1868 - base) * sin(v * pi * 0.53) + 32 * sin(a) * sin(pi * v) + 9 * v * v
        return V((x, y, z))

    d.grid(
        "wool",
        (42, 19),
        (17, 8),
        crown,
        "head",
        lambda u, v, p: 0.7 + 0.22 * sin(pi * v) + 0.08 * sin(14 * pi * u + v * 3),
        True,
        uv=(2.1, 0.64),
    )

    def brim(u, v, h=0):
        a = 2 * pi * u
        width = cat([119, 139, 161, 155], v)
        r = cat([128, 143, 153, 164], v)
        wing = max(0, sin(a)) ** 2.4
        z = (
            1716
            + 46 * cos(a)
            + 15 * sin(a - 0.17)
            + v * (34 + 63 * wing + 15 * sin(2 * a + v))
            + 12 * max(0, cos(a))
        )
        return V(
            (
                (width + 7 * sin(a * 3) + h) * sin(a),
                -(r + h) * cos(a) + 10 + 13 * max(0, cos(a)) ** 3,
                z,
            )
        )

    d.grid(
        "shell", (44, 20), (9, 4), brim, "head", lambda u, v, p: 0.64 + 0.31 * v, True, uv=(2.3, 0.3)
    )
    d.cord("brass", (46, 19), lambda t: brim(t, 1, 2), 4.5, "head")
    d.grid(
        "sole",
        (42, 20),
        (5, 3),
        lambda u, v: brim(u, 0.04 + 0.37 * v, 4),
        "head",
        wrap=True,
        uv=(2.2, 0.16),
    )
    d.cord("edge", (44, 0), lambda u: brim(u, 0.42, 5), 1.67, "head", k=4)
    d.grid(
        "wool",
        (44, 20),
        (6, 3),
        lambda u, v: mix(brim(u, 0.96), crown(u, 0.37), v) - Z * (11 * sin(pi * v)),
        "head",
        lambda u, v, p: 0.51 + 0.22 * sin(pi * v),
        True,
        uv=(2, 0.19),
    )
    p = brim(0.179, 0.73, 5)
    d.bead("brass", p, (18, 24, 21), "head")
    d.bead("edge", p + V((11, -7, 1)), (13, 16, 16), "head")
    for j, (stage, shade, scale) in enumerate(
        [(1, "rufous", 1), (2, "quill", 0.76), (3, "shell", 0.84)]
    ):

        def plume(u, v, lift=0):
            a = V((75 + 26 * j, 224 + 31 * j, 162 - 22 * j))
            z = scale * v
            width = cat([0.1, 0.81, 1, 0.82, 0.38, 0.03], v)
            slit = 1 - 0.31 * g(v, 0.74, 0.04) * (1 - u)
            vane = width * slit * (2 * u - 1)
            return (
                p
                + a * z
                + V((19 * sin(pi * v) + 27 * vane + lift, -18 * vane, 44 * sin(pi * v) - 4 * vane))
            )

        d.grid(
            shade,
            (9, 4),
            (13, 6),
            plume,
            "head",
            lambda u, v, p: 0.69 + 0.19 * v + 0.09 * sin(pi * u),
            stage=stage,
            uv=(0.3, 0.81),
        )
        d.cord(
            "edge", (17, 6), lambda t: plume(0.5, t, 3), lambda t: 2.9 - 1.8 * t, "head", stage=stage
        )
    d.hat = False


def assemble():
    catalog = dict(palette=palette, replace=replace, train=False, detail=[])
    audits = []
    for low in [False, True]:
        d = Loom(low, "Kestrel", palette, replace)
        robe(d)
        record, stats = d.pack(rig)
        catalog["detail"].append(record)
        audits.append(stats)
        print("KESTREL", low, json.dumps(stats), flush=True)
        if int(os.getenv("REGALIA_PREVIEW", "-1")) == int(low):
            tier = int(os.getenv("REGALIA_TIER", "3"))
            helmet = os.getenv("REGALIA_HELMET", "1") == "1"
            objects = d.dress(rig, tier, helmet)
            for o in objects:
                o["kestrel"] = True
    code = (
        "// Original native Kestrel falconer coats. Regenerate with art/armory/ranger.py.\nconst D3_RANGER_MESH="
        + json.dumps(catalog, separators=(",", ":"))
        + ";\n"
    )
    (out / "ranger-catalog.js").write_text(code)
    (out / "ranger-audit.json").write_text(json.dumps(audits, indent=2) + "\n")
    print("KESTREL size", len(code), flush=True)


assemble()
