"""Meridian. Original astronomer's robes fitted to the Vigil Gaze native master.
Blender --background Oathbound-Armory.blend -P astronomer.py -- OUT
"""

import bpy, sys, json, os
from pathlib import Path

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
    exp,
    g,
    torso,
    blend,
    cape,
    lattice,
    clamp,
    mix,
    ease,
    unit,
    cat,
)
from math import atan2

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert rig.get("vigil_gaze_v1") and len(rig.data.bones) == 213
palette = {
    "velvet": ["Cloth", "b5a78e", "354d87", "205250"],
    "fold": ["Cloth", "574959", "172240", "102835"],
    "silk": ["Cloth", "ece3bc", "869bda", "64b596"],
    "lining": ["Cloth", "814755", "532953", "583048"],
    "gold": ["Brass", "b2783d", "c49350", "d5a659"],
    "light": ["Silver", "f9d598", "ffe2a4", "fee4a8"],
    "leather": ["Leather", "6b4033", "5c3732", "482d2e"],
    "glass": ["Silver", "ed965a", "85c4ed", "82f5d0"],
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
    d.section = "Fitted understudy and velvet stole"
    # Anatomical fitted torso. Width, anterior and posterior measured on the
    # continuous gambeson. Leave a loose gathered fold above the sash.
    stations = [
        (938, 183, 112, 119),
        (985, 164, 95, 113),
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
        k = next((j for j, row in enumerate(stations[1:]) if z < row[0]), len(stations) - 2)
        a, b = stations[k], stations[k + 1]
        t = clamp((z - a[0]) / (b[0] - a[0]))
        return [mix(a[i], b[i], t) for i in (1, 2, 3)]

    def jacket(a, z, gap=0):
        w, front, back = profile(z)
        x = sin(a)
        y = -cos(a)
        drape = (3.3 * sin(13 * a + z * 0.012) + 2.7 * sin(9 * a - z * 0.024)) * g(z, 1160, 132)
        return V((x * (w + gap + drape), y * ((front if y < 0 else back) + gap + drape), z))

    chestWeight = lambda u, v, p: torso(p.z)
    d.grid(
        "velvet",
        (54, 22),
        (28, 11),
        lambda u, v: jacket(2 * pi * u, 938 + v * 573),
        chestWeight,
        lambda u, v, p: 0.84 + 0.12 * sin(5 * pi * u + 2 * v) - 0.13 * g(v, 0.21, 0.04),
        True,
        uv=(3, 1.6),
    )
    # Wrapped crossing lapels. A narrow row of couched brass cord follows each satin edge.
    for side in [1, -1]:

        def lapel(u, v):
            z = 1460 - 389 * v
            a = side * (0.69 - v * 1.33 + 0.12 * sin(3.2 * v) + (0.53 - 0.20 * v) * (u - 0.5))
            return jacket(a, z, (8 if side > 0 else 20) + 4.6 * sin(pi * u))

        d.grid(
            "fold",
            (9, 4),
            (19, 9),
            lapel,
            chestWeight,
            lambda u, v, p: 0.61 + 0.38 * sin(pi * u),
            flip=side > 0,
            uv=(0.3, 1),
        )
        for edge in [0, 1]:
            d.cord("gold", (23, 10), lambda v: lapel(edge, v), 3.4 if edge == 0 else 2.4, chestWeight)
        if not d.low:
            d.cord("light", 30, lambda v: lapel(0.13, v) - Y * 0.95, 0.86, chestWeight, k=4)
        for j in range(6):
            t = 0.13 + j * 0.119
            p = lapel(0.48, t) - Y * 3
            d.bead("gold", p, (4, 2, 4), torso(p.z), segments=(6, 0), rings=(4, 0), stage=2)
    d.section = "High folded mantle"

    # Riding collar rolls back at the ear. The shoulder cut dips sharply
    # forward and rides high at the nape to keep the face uncovered.
    def scarf(a, v):
        front = cos(a)
        back = 0.5 - 0.5 * front
        base = 1402 + 22 * back - 47 * g(front, 1, 0.108)
        z = mix(base, 1533 + 114 * back, v) + 8 * sin(pi * v)
        w = cat([246, 224, 167, 144, 171], v)
        depth = cat([152, 151, 148, 113, 136], v)
        fold = 3 * sin(9 * a + v * 1.7) + 4 * sin(5 * a - v * 2.4)
        return V((sin(a) * (w + fold), -front * (depth + fold) + v * v * 44, z))

    def collar(u, v):
        return scarf(0.39 + (2 * pi - 0.78) * u, v)

    d.grid(
        "fold",
        (55, 23),
        (14, 6),
        collar,
        "chest",
        lambda u, v, p: 0.57 + 0.41 * ease(v),
        uv=(2.3, 0.55),
    )
    d.grid(
        "lining",
        (55, 23),
        (10, 4),
        lambda u, v: collar(u, 0.72 + 0.28 * v) + V((sin(2 * pi * u) * 3, -cos(2 * pi * u) * 3, 1)),
        "chest",
        uv=(2.3, 0.25),
    )
    for edge in [0, 1]:
        d.cord("gold", (55, 23), lambda u: collar(u, edge), 4, "chest")
        d.cord("light", (17, 7), lambda v: collar(edge, v), 3, "chest")

    def throat(u, v):
        a = 2 * pi * u
        radius = cat([89, 77, 69, 72], v) + 3 * cos(a * 4 + v * 17)
        return V((radius * sin(a) * 1.25, -radius * cos(a) * 1.27 + v * 10, 1488 + 61 * v - 8 * cos(a)))

    d.grid("lining", (32, 13), (8, 4), throat, "chest", wrap=True, uv=(1, 0.22))
    d.cord("gold", (31, 13), lambda u: throat(u, 1), 3.2, "chest")
    d.cord("gold", (12, 6), lambda t: V((-6, -90 - t * 48, 1509 - t * 83)), 3.2, "chest")
    d.bead("light", (-6, -135, 1429), (11, 9, 14), "chest", segments=(9, 5), rings=(6, 4))
    # Acorn shoulder pin links the robe to the travel kit.
    p = V((-112, -144, 1426))
    d.bead("gold", p, (26, 11, 31), "chest")
    d.bead("glass", p - Y * 8 - Z * 5, (19, 11, 24), "chest")
    d.bead("light", p + Z * 8 - Y * 12, (22, 10, 10), "chest", segments=(12, 6), rings=(6, 4))
    d.cord("light", (9, 4), lambda t: p - Y * 15 + Z * (16 + 17 * t) - X * 13 * t * t, 3.2, "chest")
    sleeves(d)
    skirt(d)
    belt(d)
    orrery(d)
    hood(d)


def sleeves(d):
    for sign, side in [(1, "L"), (-1, "R")]:
        d.section = "Slashed upper sleeve " + side
        a = V((198 * sign, 0, 1460))
        b = V((327 * sign, -11, 1190))
        c = V((407 * sign, -27, 971))
        arm = "upper_arm." + side
        fore = "forearm." + side

        # Forward vector always points toward the back of the character.
        def local(t):
            if t < 1:
                return mix(a, b, t), (b - a).normalized()
            return mix(b, c, t - 1), (c - b).normalized()

        def sleeve(u, v, extra=0):
            phi = 2 * pi * u
            t = -0.215 + v * 1.31
            center, axis = local(t)
            outward = axis.cross(Y).normalized() * sign
            depth = axis.cross(outward) * sign
            r = cat([1, 76, 85, 88, 78, 73, 63, 61], v)
            pleat = (4.8 * sin(7 * phi + 2 * v) + 2.2 * sin(11 * phi - 1.5 * v)) * sin(pi * v)
            return center + (outward * cos(phi) + depth * sin(phi)) * (r + pleat + extra)

        sw = lambda u, v, p: blend(arm, fore, ease((v - 0.845) / 0.15))
        d.grid(
            "velvet",
            (31, 12),
            (17, 8),
            sleeve,
            sw,
            lambda u, v, p: 0.78 + 0.17 * cos(14 * pi * u + 2 * v),
            True,
            flip=sign < 0,
            uv=(1, 0.85),
        )

        # The epaulette is a split velvet petal with a rolled, lined lip.
        def petal(u, v):
            q = (u - 0.5) * 0.77
            depth = 0.104 + 0.613 * v * (
                0.58 + 0.27 * cos((u - 0.5) * pi) + 0.15 * (1 - abs(u * 2 - 1))
            )
            return sleeve(q, depth, 9 + 17 * sin(pi * v))

        d.grid("fold", (26, 10), (10, 4), petal, arm, flip=sign < 0, uv=(1, 0.5))
        d.cord("gold", (25, 10), lambda t: petal(t, 1), 4.6, arm)
        if not d.low:
            d.cord("light", 23, lambda t: petal(t, 0.90), 1.45, arm, k=4)
        d.cord("gold", (21, 8), lambda t: petal(t, 0), 4.5, arm)
        for k in (0.18, 0.82):
            d.cord("gold", (15, 5), lambda t: petal(k, t), 3.4, arm, stage=2)
            if not d.low:
                d.cord("light", 16, lambda t: petal(k + 0.037, t), 1.15, arm, k=4, stage=2)
        # Embroidered navigator's compass on the outer upper arm.
        p = petal(0.5, 0.58)
        outer = (b - a).normalized().cross(Y).normalized() * sign
        axis = (b - a).normalized()
        d.bead("glass", p + outer * 7, (13, 13, 18), arm, segments=(10, 5), rings=(7, 4), stage=2)
        for t in range(4):
            grad = axis * cos(t * pi / 2) + Y * sin(t * pi / 2)
            d.cord(
                "gold",
                (6, 3),
                lambda u: p + outer * 6 + grad * (11 + (32 if t % 2 == 0 else 18) * u),
                lambda u: 7 * (1 - u) + 1,
                arm,
                k=(5, 3),
                stage=3,
            )
        # Trailing bell cuff. The open palm-facing notch leaves the weapon clear.
        d.section = "Star chart gauntlet " + side

        def bell(u, v, extra=0):
            phi = 2 * pi * u
            lifting = (0.5 + 0.5 * cos(phi - 0.32)) ** 2.5
            t = 0.985 + v * (0.746 + 0.26 * lifting)
            center, axis = local(t)
            outer = axis.cross(Y).normalized() * sign
            rear = axis.cross(outer) * sign
            radius = cat([64, 60, 56, 59, 63, 76], v)
            radius += (36 * lifting + 5 * sin(5 * phi + v)) * v**1.65
            return center + (outer * cos(phi) + rear * sin(phi)) * (radius + extra)

        cuff = lambda u, v, p: blend(arm, fore, ease((v + 0.093) / 0.277))
        d.grid(
            "velvet",
            (28, 12),
            (18, 8),
            bell,
            cuff,
            lambda u, v, p: 0.76 + 0.19 * sin(10 * pi * u + v),
            True,
            flip=sign < 0,
            uv=(1, 0.75),
        )
        d.grid(
            "fold",
            (28, 12),
            (6, 3),
            lambda u, v: bell(u, 0.76 + 0.24 * v, -3.1),
            fore,
            wrap=True,
            flip=sign > 0,
            uv=(1, 0.22),
        )
        d.grid(
            "lining",
            (28, 12),
            (6, 3),
            lambda u, v: bell(u, 0.81 + 0.19 * v, 2.8),
            fore,
            wrap=True,
            flip=sign < 0,
            uv=(1, 0.22),
        )
        for pos in [0.8, 1]:
            d.cord("gold", (29, 13), lambda t: bell(t, pos, 4), 3.2, fore)
        for start in [0.86, 1.085]:
            d.cord(
                "gold",
                (22, 7),
                lambda t: bell(start + 0.044 * t, 0.16 + 0.66 * t, 4.8),
                3,
                fore,
                stage=2,
            )
        d.grid(
            "fold",
            (27, 11),
            (5, 3),
            lambda u, v: bell(u, 0.495 + 0.105 * v, 4.9),
            fore,
            wrap=True,
            flip=sign < 0,
            uv=(1, 0.14),
            stage=3,
        )
        for band in [0.485, 0.608]:
            d.cord("gold", (26, 11), lambda t: bell(t, band, 5.6), 3.8, fore, stage=3)
        d.bead("gold", bell(0.90, 0.71, 5), (11, 11, 13), fore, segments=(8, 5), rings=(6, 4), stage=2)


def skirt(d):
    # Three independent hanging planes keep the folds on the living lattices:
    # side gores, open front, and the seven-row rear fan.
    d.section = "Trailing fan"

    def train(u, v):
        x = 2 * u - 1
        broad = abs(x)
        w = cat([158, 251, 327, 381, 411], v)
        deep = cat([99, 221, 324, 419, 469], v)
        folds = cos(8 * pi * u + v * 1.25) + 0.55 * cos(14 * pi * u - 1.8 * v)
        y = deep + (-64 - 52 * v) * x * x + (6 + 14 * v) * folds
        z = 1021 - v * (746 - 99 * broad**1.3 + 24 * cos(6 * pi * u)) - 13 * v * sin(4 * pi * u)
        return V((x * w, y, z))

    def rear(u, v, p):
        return blend("pelvis", cape(0.39 + 0.60 * v, u), ease((v - 0.035) / 0.46))

    d.grid(
        "fold",
        (49, 21),
        (23, 9),
        train,
        rear,
        lambda u, v, p: 0.68 + 0.18 * cos(8 * pi * u + v) + 0.12 * v,
        uv=(2.3, 2.6),
    )
    d.grid(
        "lining",
        (49, 21),
        (7, 3),
        lambda u, v: train(u, 0.87 + 0.13 * v) + Y * 3.5,
        lambda u, v, p: rear(u, 0.87 + 0.13 * v, p),
        uv=(2.3, 0.4),
    )
    for band in (1, 0.875):
        d.cord("gold", (49, 22), lambda u: train(u, band) + Y * 4, 3, lambda u, v, p: rear(v, band, p))

    # A celestial chart on the train. Re-evaluate both the fold and skin at
    # each stitch, so that the gold travels with the cloth under attacks.
    def starpath(f, mat, r, stage=3, n=(33, 11)):
        d.cord(
            mat,
            n,
            lambda t: train(*f(t)) + Y * 5,
            r,
            lambda u, v, p: rear(*f(v), p),
            k=(5, 3),
            stage=stage,
        )

    def orbit(t):
        a = 2 * pi * t
        return 0.5 + 0.235 * cos(a), 0.49 + 0.178 * sin(a) - 0.054 * cos(a)

    starpath(orbit, "gold", 3.4, n=(57, 16))
    starpath(lambda t: (0.5, 0.27 + 0.45 * t), "gold", 4.35)
    if not d.low:
        starpath(lambda t: (0.22 + 0.56 * t, 0.62 - 0.26 * t), "light", 2.1, n=41)
        starpath(
            lambda t: (
                0.5 + 0.20 * cos(2 * pi * t),
                0.49 + 0.128 * sin(2 * pi * t) + 0.052 * cos(2 * pi * t),
            ),
            "light",
            1.65,
            n=55,
        )
        for j in range(5):
            a = 1.27 * j + 0.16
            u = 0.5 + 0.249 * cos(a)
            v = 0.49 + 0.20 * sin(a) - 0.046 * cos(a)
            p = train(u, v) + Y * 8
            d.bead("light", p, (5, 4, 6), rear(u, v, p), segments=7, rings=5, stage=3)
    for sign, side in [(1, "L"), (-1, "R")]:
        d.section = "Outer gored split " + side

        def outer(u, v):
            # The outer seam swings forward, allowing a view of the plum lining.
            a = 1.36 * (u - 0.5)
            pleat = sin(5 * pi * u + 1.25 * v) + 0.32 * sin(9 * pi * u - 1.3 * v)
            x = cat([154, 237, 286, 329, 377], v) + (15 + 34 * v) * cos(a * 3.5) + (7 + 13 * v) * pleat
            y = cat([0, 11, 49, 105, 171], v) + (126 + 374 * v) * (u - 0.5)
            z = 1015 - v * (598 + 134 * u + 61 * sin(pi * u) + 18 * sin(5 * pi * u) + 17 * sign)
            return V((sign * (x - 18 * g(v, 0.102, 0.077)), y, z))

        def sideWeight(u, v, p):
            weight = blend(lattice("side" + side, v, 1 - u), "thigh." + side, 0.40)
            return blend("pelvis", weight, ease((v - 0.068) / 0.23))

        d.grid(
            "velvet",
            (27, 12),
            (25, 10),
            outer,
            sideWeight,
            lambda u, v, p: 0.68 + 0.20 * sin(5 * pi * u + v) + 0.11 * v,
            flip=sign > 0,
            uv=(1, 2.8),
        )
        d.grid(
            "silk",
            (27, 12),
            (6, 3),
            lambda u, v: outer(u, 0.935 + 0.065 * v) + X * sign * 3,
            lambda u, v, p: sideWeight(u, 0.935 + 0.065 * v, p),
            flip=sign > 0,
            uv=(1, 0.2),
        )
        for edge in [0, 1]:
            d.cord(
                "gold", (24, 10), lambda v: outer(edge, v), 3.1, lambda u, v, p: sideWeight(edge, v, p)
            )
        d.cord(
            "gold",
            (29, 13),
            lambda u: outer(u, 0.933) + X * sign * 3.6,
            3.7,
            lambda u, v, p: sideWeight(v, 0.933, p),
        )
        # A split in front overlaps the side gore at the hip. A weighted cut,
        # quarter-round at the knee, drops to a keyhole near the ankle.
        d.section = "Split velvet forepart " + side

        def panel(u, v):
            inner = cat([-4 + sign * 7, 14, 33, 60, 93], v)
            width = cat([154, 220, 244, 266, 267], v)
            x = inner + u * width
            depth = cat([100, 161, 192, 212, 228], v)
            fold = cos(5.5 * pi * u + 0.92 * v) + 0.55 * sin(8 * pi * u - v * 1.3)
            y = -depth + (0.48 + 0.30 * v) * depth * u**2 + (5 + 11 * v) * fold
            z = 1024 - v * (590 + 124 * u + 51 * sin(pi * u) + 24 * cos(5 * pi * u) + sign * 18)
            # A dart below the obi accommodates the bent leading thigh.
            dart = 31 * g(v, 0.202, 0.109) * ease((v - 0.113) / 0.058)
            return V((sign * (x - 16 * u * g(v, 0.104, 0.084)), y + 11 * g(v, 0.112, 0.087) - dart, z))

        def frontWeight(u, v, p):
            weight = blend(lattice("front" + side, v, u), "thigh." + side, 0.375)
            return blend("pelvis", weight, ease((v - 0.052) / 0.23))

        def skin(shade, dz, thick):
            d.grid(
                shade,
                (30, 13),
                (6, 3),
                lambda u, v: panel(u, dz + thick * v) - Y * 3,
                lambda u, v, p: frontWeight(u, dz + thick * v, p),
                flip=sign > 0,
                uv=(1, 0.24),
            )

        d.grid(
            "velvet",
            (32, 14),
            (25, 10),
            panel,
            frontWeight,
            lambda u, v, p: 0.74 - 0.15 * cos(5.5 * pi * u + 0.92 * v) + 0.075 * v,
            flip=sign > 0,
            uv=(1, 2.3),
        )
        skin("fold", 0.839, 0.161)
        for edge in [0, 1]:
            d.cord(
                "gold",
                (27, 11),
                lambda v: panel(edge, v) - Y * 2,
                4.25,
                lambda u, v, p: frontWeight(edge, v, p),
            )
        for band in [0.84, 1]:
            d.cord(
                "gold",
                (31, 14),
                lambda u: panel(u, band) - Y * 5.6,
                3.25,
                lambda u, v, p: frontWeight(v, band, p),
            )
        # The chart stitches follow the same deform weights as the cloth.
        if not d.low:
            for band in [0.866, 0.974]:
                d.cord(
                    "light",
                    31,
                    lambda u: panel(u, band) - Y * 6.6,
                    1.22,
                    lambda u, v, p: frontWeight(v, band, p),
                    k=4,
                )
            d.cord(
                "light",
                31,
                lambda v: panel(0.067, v) - Y * 4.2,
                1.17,
                lambda u, v, p: frontWeight(0.067, v, p),
                k=4,
            )
        constellation = [
            (0.16, 0.42),
            (0.31, 0.564),
            (0.46, 0.535),
            (0.55, 0.63),
            (0.75, 0.548),
            (0.85, 0.741),
            (0.66, 0.797),
        ]
        for j, (a, b) in enumerate(constellation):
            if not d.low:
                p = panel(a, b) - Y * 5.6
                d.bead(
                    "light",
                    p,
                    (3.4, 3.4, 7 if j % 2 else 4),
                    frontWeight(a, b, p),
                    segments=6,
                    rings=4,
                    stage=2,
                )
            if j:
                au, bv = constellation[j - 1]

                def loc(t):
                    return mix(au, a, t), mix(bv, b, t)

                d.cord(
                    "light",
                    (8, 0),
                    lambda t: panel(*loc(t)) - Y * 5.1,
                    1.02,
                    lambda u, v, p: frontWeight(*loc(v), p),
                    k=4,
                    stage=2,
                )


def belt(d):
    d.section = "Crossing obi and acorn seal"

    def obi(a, t):
        w = cat([213, 200, 188, 174, 167], t)
        r = cat([157, 146, 134, 123, 121], t)
        ridge = 4 * cos(9.2 * pi * t + 0.9 * cos(a * 3.5))
        return V((sin(a) * (w + ridge), -cos(a) * (r + ridge), 943 + t * 172 - 12 * sin(a + 0.47)))

    weight = lambda u, v, p: torso(p.z)
    d.grid(
        "lining",
        (48, 20),
        (17, 8),
        lambda u, v: obi(2 * pi * u, v),
        weight,
        lambda u, v, p: 0.77 + 0.22 * cos(9 * pi * v - 0.5 * sin(6 * pi * u)),
        True,
        uv=(2.7, 0.62),
    )
    for mark in [0, 1]:
        d.cord("gold", (49, 21), lambda u: obi(2 * pi * u, mark), 5, weight)
    d.grid(
        "leather",
        (48, 20),
        (6, 3),
        lambda u, v: obi(2 * pi * u, 0.24 + 0.31 * v)
        + V((sin(2 * pi * u) * 8, -cos(2 * pi * u) * 8, 0)),
        weight,
        wrap=True,
        uv=(2.5, 0.23),
    )
    center = V((-14, -161, 1014))
    d.bead("gold", center, (54, 15, 48), "pelvis", segments=(16, 8), rings=(10, 5))
    d.bead("fold", center - Y * 10, (43, 13, 37), "pelvis")
    d.bead("glass", center - Y * 20, (20, 11, 25), "pelvis")
    for j in range(4):
        v = V((cos(j * pi * 0.5), 0, sin(j * pi * 0.5)))
        d.cord(
            "light",
            (7, 4),
            lambda t: center - Y * 21 + v * (21 + 37 * t),
            lambda t: 9 * (1 - t) + 0.5,
            "pelvis",
            k=(6, 3),
        )
    # Counterweight capsules in individual leather saddles.
    d.section = "Phial caddy"
    for j, (x, z, h) in enumerate([(141, 984, 109), (176, 1000, 98), (201, 993, 79)]):
        y = -136 + 27 * j
        p = V((x, y, z))
        stage = 2 if j > 0 else 1

        def vial(u, v):
            r = cat([11, 19, 18, 16, 10, 9], v)
            return p + V((r * sin(2 * pi * u), -r * cos(2 * pi * u), h * (v - 0.58)))

        d.grid(
            "glass",
            (11, 6),
            (9, 5),
            vial,
            "pelvis",
            lambda u, v, p: 0.52 + 0.48 * ease(v * 3),
            True,
            stage=stage,
        )
        for band in [0.14, 0.63, 0.92]:
            d.cord("gold", (13, 7), lambda u: vial(u, band), 4.2, "pelvis", k=(5, 3), stage=stage)
        d.bead(
            "leather",
            p + Z * h * 0.42,
            (11, 11, 14),
            "pelvis",
            segments=(8, 5),
            rings=(5, 3),
            stage=stage,
        )
        d.bead(
            "gold", p - Z * h * 0.57, (14, 14, 5), "pelvis", segments=(8, 5), rings=(5, 3), stage=stage
        )
    d.cord("leather", (22, 8), lambda t: V((111 + 98 * t, -163 + 66 * t, 990 + 11 * t)), 8, "pelvis")


def orrery(d):
    d.section = "Meridian astrolabe"
    # Open upper arc and exposed index. The top of the ring sits behind the
    # ears and frames the head, leaving a wide gap around the face.
    for side in [-1, 1]:

        def arc(t, r=316):
            a = -0.55 + 1.39 * t
            return V((side * (r + 16) * cos(a), 204 + 29 * sin(a), 1470 + (r + 23) * sin(a)))

        d.cord("gold", (41, 14), arc, 11.2, "chest", k=(8, 5))
        d.cord("light", (41, 14), lambda t: arc(t, 301), 3.3, "chest", k=(6, 3), stage=2)
        d.cord("fold", (41, 14), lambda t: arc(t, 335), 7, "chest", stage=3)

        # A slotted brass rail casts a larger silhouette at master rank.
        def rail(u, v):
            return arc(u, 350 + 34 * sin(pi * u) * v) + Y * (v * 7 - 2)

        d.grid(
            "gold",
            (36, 12),
            (4, 2),
            rail,
            "chest",
            lambda u, v, p: 0.44 + 0.42 * v,
            stage=3,
            flip=side > 0,
        )
        d.cord("light", (36, 11), lambda t: rail(t, 1), 3.7, "chest", stage=3)
        for t in [0.23, 0.54, 0.83]:
            p = rail(t, 1)
            direction = unit((side * cos(-0.55 + 1.39 * t), 0, sin(-0.55 + 1.39 * t)))
            d.cord(
                "gold",
                (13, 5),
                lambda u: p + direction * (41 * u),
                lambda u: 12 * sin(pi * u) ** 1.15 + 0.9,
                "chest",
                stage=3,
            )
            d.bead("fold", p - Y * 7, (13, 10, 15), "chest", segments=(9, 5), rings=(6, 3), stage=3)
            d.bead("glass", p - Y * 13, (8, 8, 10), "chest", segments=(8, 4), rings=(6, 3), stage=3)
        for j in range(14):
            t = j / 13
            if d.low and j % 3:
                continue
            d.cord(
                "light",
                (5, 2),
                lambda v: arc(t, 317 + v * (32 if j % 3 == 0 else 17)),
                3.2 if j % 3 == 0 else 2.0,
                "chest",
                k=(5, 3),
                stage=2,
            )
        for t in [0.05, 0.53, 1]:
            p = arc(t)
            d.bead("gold", p, (19, 15, 22), "chest")
            d.bead("glass", p - Y * 11, (12, 13, 17), "chest")
        d.cord(
            "gold",
            (18, 7),
            lambda t: mix(V((side * 95, 99, 1410)), arc(0), t) + Z * (47 * sin(pi * t)),
            10,
            "chest",
        )
        # Long enamelled points emphasize the interrupted curve at the zenith.
        root = arc(1)
        d.cord(
            "light",
            (9, 4),
            lambda t: root + V((-39 * side * t, 2 * t, 77 * t)),
            lambda t: 13 * sin(pi * t) + 1,
            "chest",
            stage=3,
        )
    p = V((0, 165, 1451))
    d.bead("leather", p, (114, 46, 84), "chest")
    d.bead("gold", p + Y * 39, (73, 17, 74), "chest")
    d.bead("fold", p + Y * 51, (58, 10, 58), "chest")
    d.bead("glass", p + Y * 63, (21, 17, 21), "chest")
    d.cord(
        "gold",
        (37, 13),
        lambda u: p
        + Y * 69
        + V((97 * cos(2 * pi * u), 9 * sin(2 * pi * u), 39 * sin(2 * pi * u) + 40 * cos(2 * pi * u))),
        4.8,
        "chest",
        stage=2,
    )


def hood(d):
    d.section = "Folded hood and smoked optical lenses"
    d.hat = True

    # The opening rises from a folded cheek edge to a tan leather brow.
    def hood(u, v):
        angle = 0.94 + (2 * pi - 1.88) * u
        w = cat([115, 136, 143, 144, 137, 130, 76, 2], v)
        height = cat([1522, 1574, 1646, 1714, 1787, 1832, 1868, 1890], v)
        a = angle + (-0.94 + 1.88 * u) * ease((v - 0.52) / 0.253)
        radial = w + (5 * sin(7 * a + v * 4) + 4 * sin(11 * a - v * 2)) * sin(pi * v)
        fold = ease((v - 0.67) / 0.32)
        return V(
            (
                sin(a) * radial - 44 * fold,
                -cos(a) * (radial * 1.015) + v * 19 + 14 + 64 * fold,
                height + 9 * sin(a) * g(v, 0.7, 0.19),
            )
        )

    d.grid(
        "velvet",
        (40, 17),
        (25, 11),
        hood,
        "head",
        lambda u, v, p: 0.73 + 0.19 * v + 0.08 * cos(13 * pi * u + 2 * v),
        uv=(1.7, 1.1),
    )
    for edge in [0, 1]:
        d.cord("gold", (24, 10), lambda v: hood(edge, 0.771 * v), 4, "head")

    def cap(u, v):
        a = 2 * pi * u
        w = cat([105, 109, 112, 88, 38, 3], v)
        return V(
            (
                sin(a) * w,
                -cos(a) * w + 10,
                1738 + v * 101 - 54 * max(0, -cos(a)) * (1 - v) - 15 * g(sin(a), -0.65, 0.23) * (1 - v),
            )
        )

    d.grid("fold", (29, 12), (10, 4), cap, "head", wrap=True, uv=(1.4, 0.42))

    def rim(a, v):
        return V((152 * sin(a), -154 * cos(a) + 19, 1782 + 38 * v + 0.057 * (112 * sin(a))))

    # Offset hood seams and darts gather the point deliberately to one side.
    for u in [0.26, 0.74]:
        d.cord(
            "gold",
            (25, 10),
            lambda t: hood(u, 0.90 * t) + V((sin(2 * pi * u) * 2, 2, 1)),
            2.7,
            "head",
            stage=2,
        )
    for side in [1, -1]:
        # A leather brow strap lifts the protective optics away from the eyes.
        n = unit((0.31 * side, -1, 0.23))
        h = unit((1, 0.31 * side, 0))
        up = h.cross(n) * -1
        p = V((side * 42, -116, 1810))
        d.cord(
            "gold",
            (27, 11),
            lambda u: p + 36 * (h * cos(2 * pi * u) + up * sin(2 * pi * u)),
            8.8,
            "head",
        )
        d.cord(
            "light",
            (23, 0),
            lambda u: p + n * 7 + 30 * (h * cos(2 * pi * u) + up * sin(2 * pi * u)),
            2.3,
            "head",
            stage=2,
        )

        def lens(u, v):
            a = u * 2 * pi
            return p + n * (11 - 7 * v * v) + (h * cos(a) + up * sin(a)) * (0.3 + 30 * v)

        d.grid(
            "glass",
            (20, 9),
            (8, 4),
            lens,
            "head",
            lambda u, v, p: 0.12 + 0.79 * g(v, 0.72, 0.21) * g(u, 0.38, 0.07),
            True,
        )
        d.cord(
            "gold",
            (8, 3),
            lambda t: p + h * side * (33 + t * 31) + Z * t * 9 + Y * t * t * 24,
            6,
            "head",
        )
        d.grid(
            "leather",
            (16, 7),
            (5, 3),
            lambda u, v: rim(side * (0.53 + 0.94 * u), v),
            "head",
            uv=(0.48, 0.29),
        )
        for edge in [0, 1]:
            d.cord(
                "gold",
                (21, 7),
                lambda t: rim(side * (0.53 + 0.94 * t), edge),
                2.9,
                "head",
                stage=2,
                k=(5, 3),
            )
        d.cord(
            "leather",
            (9, 4),
            lambda t: mix(rim(side * 1.41, 0.5), hood(0 if side == 1 else 1, 0.56), t),
            10,
            "head",
            k=(7, 4),
        )
        d.bead("gold", rim(side * 1.39, 0.5), (14, 16, 18), "head", segments=(8, 4), rings=(6, 4))
        d.bead(
            "gold", rim(side * 0.76, 0.43) - Y * 5, (18, 12, 19), "head", segments=(10, 5), rings=(6, 4)
        )
    d.hat = False


def assemble():
    catalog = dict(palette=palette, replace=replace, train=True, detail=[])
    audits = []
    for low in [False, True]:
        d = Loom(low, "Meridian", palette, replace)
        robe(d)
        record, stats = d.pack(rig)
        catalog["detail"].append(record)
        audits.append(stats)
        print("MERIDIAN", low, json.dumps(stats), flush=True)
        if int(os.getenv("REGALIA_PREVIEW", "-1")) == int(low):
            tier = int(os.getenv("REGALIA_TIER", "3"))
            helmet = os.getenv("REGALIA_HELMET", "1") == "1"
            objects = d.dress(rig, tier, helmet)
            for o in objects:
                o["meridian"] = True
    code = (
        "// Original native Meridian astronomy vestments. Regenerate with art/armory/astronomer.py.\nconst D3_MAGE_MESH="
        + json.dumps(catalog, separators=(",", ":"))
        + ";\n"
    )
    (out / "mage-catalog.js").write_text(code)
    (out / "mage-audit.json").write_text(json.dumps(audits, indent=2) + "\n")
    print("MERIDIAN size", len(code), flush=True)


assemble()
