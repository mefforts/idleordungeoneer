"""Citadel. Fluted watch harness fitted to the native Vigil Gaze armature.
Blender --background Oathbound-Armory.blend -P knight.py -- OUT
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
    cape,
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
    "steel": ["Silver", "837869", "96a0ac", "839baa"],
    "black": ["Silver", "403337", "2b343f", "222b42"],
    "shine": ["Silver", "c6b697", "e3e7e2", "f0e5cb"],
    "dark": ["Cloth", "453744", "25364a", "202237"],
    "scarlet": ["Cloth", "752f2d", "87343a", "9d1f32"],
    "fine": ["Cloth", "a54c35", "b64942", "d25136"],
    "hide": ["Leather", "5e3623", "563432", "442724"],
    "brass": ["Brass", "b08452", "bc8e51", "d1a752"],
    "glass": ["Silver", "e8b37d", "7cd6cd", "ff7651"],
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
    cuirass(d)
    mantle(d)
    shoulder(d)
    skirt(d)
    sallet(d)


def torso_weight(u, v, p):
    return torso(p.z)


def cuirass(d):
    d.section = "Suspended plackart and breast"
    # Measurements follow the padded gambeson in the native rest pose.
    sections = [
        (886, 178, 91, 108),
        (944, 190, 104, 114),
        (1007, 166, 91, 98),
        (1051, 151, 85, 94),
        (1110, 144, 89, 91),
        (1160, 158, 103, 92),
        (1200, 173, 112, 101),
        (1250, 191, 121, 105),
        (1300, 205, 132, 111),
        (1355, 214, 133, 114),
        (1404, 222, 117, 113),
        (1451, 220, 92, 103),
        (1484, 182, 84, 92),
        (1510, 119, 70, 83),
    ]

    def form(a, z, h=0):
        i = next((j for j, row in enumerate(sections[1:]) if z < row[0]), len(sections) - 2)
        s, t = sections[i : i + 2]
        w, f, r = [mix(s[k], t[k], clamp((z - s[0]) / (t[0] - s[0]))) for k in (1, 2, 3)]
        return V(((w + h) * sin(a), -cos(a) * ((f if cos(a) > 0 else r) + h), z))

    def mail(u, v):
        a = 2 * pi * u
        return form(a, 897 + 611 * v - 14 * sin(a + 0.21) * (1 - v), 2.3 * sin(84 * v + sin(a * 6)))

    def links(u, v, p):
        return 0.75 + 0.16 * sin(101 * v + sin(20 * pi * u))

    d.grid("dark", (55, 21), (34, 13), mail, torso_weight, links, True, uv=(3.2, 2.4))
    d.cord("hide", (50, 21), lambda t: mail(t, 0), 5, torso_weight)

    # A small medial keel catches the light on a full rotation.
    # The high side cut leaves the inner upper arm free for a two-handed grip.
    def breast(a, v, h=0):
        c = cos(a)
        s = sin(a)
        point = abs(s) ** 0.76
        lo = 1156 + 51 * point - 33 * max(c, 0)
        hi = 1491 - 54 * max(0, c) ** 3 - 64 * abs(s) ** 4
        z = mix(lo, hi, v)
        rib = 18 * max(0, 1 - abs(s) * 6.71) ** 1.91
        swell = 18 * sin(pi * v) * c * c
        r = 22 + swell + rib + h
        p = form(a, z, r)
        p.x *= 1 - 0.109 * abs(s) ** 4 * sin(pi * v)
        return p

    def temper(u, v, p):
        c = cos(2 * pi * u)
        return 0.77 - 0.22 * (1 - c * c) + 0.174 * sin(pi * v) - 0.11 * g(v, 0.04, 0.09)

    d.grid(
        "steel",
        (64, 26),
        (21, 10),
        lambda u, v: breast(u * 2 * pi, v),
        torso_weight,
        temper,
        True,
        uv=(3.11, 1.11),
    )
    for t in (0, 1):
        d.cord("brass", (59, 23), lambda u: breast(2 * pi * u, t, 2), 4.6, torso_weight)
    d.cord("shine", (22, 8), lambda v: breast(0, v, 2), lambda t: 1.5 + 3.4 * sin(pi * t), torso_weight)
    # Alternating repoussé flutes rise from the central point towards the
    # armholes. Their dark channels remain visible at the combat density.
    for sign in (-1, 1):
        for j in range(3):

            def flute(u, v):
                a = sign * (0.094 + 0.074 * j + (0.76 + 0.18 * j) * v + (0.173 - 0.046 * v) * (u - 0.5))
                t = 0.051 + 0.091 * j + (0.37 + 0.14 * j) * v + 0.068 * v * v
                relief = 17 * sin(pi * u) ** 1.88 * sin(pi * v) ** 0.63
                return breast(a, t, 1 + relief)

            d.grid(
                "steel",
                (10, 5),
                (17, 7),
                flute,
                torso_weight,
                lambda u, v, p: 0.56 + 0.42 * u,
                flip=sign < 0,
                uv=(0.17, 0.98),
            )
            d.cord(
                "shine",
                (18, 0),
                lambda t: flute(0.47, t),
                lambda t: 1 + 1.22 * sin(pi * t),
                torso_weight,
                k=4,
                stage=2,
            )
            if j == 2:
                d.cord("brass", (18, 7), lambda t: flute(0.07, t), 3, torso_weight, stage=2)

        def edge(u, v):
            a = sign * (0.83 + 0.53 * u + 0.45 * v)
            return breast(a, 0.71 + 0.287 * v, 3.4)

        d.grid("black", (9, 4), (7, 4), edge, torso_weight, flip=sign < 0, uv=(0.38, 0.35))
        d.cord("brass", (9, 4), lambda t: edge(0, t), 3, torso_weight)
        for j in range(3):
            p = edge(0.16 + 0.32 * j, 0.75)
            d.bead(
                "brass",
                p + V((sign * 2, -2, 0)),
                5.6,
                torso(p.z),
                segments=(7, 4),
                rings=(4, 3),
                stage=2,
            )
    # Overlapping abdominal lames are separately profiled so the waist can
    # compress without retaining a single broad, rubbery specular highlight.
    for j in range(4):

        def lame(u, v):
            a = 2 * pi * u
            c = cos(a)
            z = (
                1009
                + j * 39
                + 58 * v
                + (32 - 18 * abs(c)) * abs(sin(a)) ** 0.65
                - 19 * max(0, c)
                + 12 * v
            )
            height = 8 + 11 * v - v * v
            return form(a, z, height + 6 * abs(c) ** 24)

        d.grid(
            "black" if j % 2 else "steel",
            (46, 19),
            (7, 3),
            lame,
            torso_weight,
            lambda u, v, p: 0.47 + 0.43 * v,
            True,
            uv=(2.58, 0.31),
        )
        d.cord(
            "brass" if j == 3 else "shine",
            (47, 18),
            lambda t: lame(t, 1),
            3.9 if j == 3 else 2.8,
            torso_weight,
        )
    # Inset collar. The shallow backstop underlaps the sallet on a turn.
    d.section = "Gorget and vigil pin"

    def throat(u, v, r=0):
        a = 2 * pi * u
        w = cat([227, 198, 142, 107, 112], v) + r
        depth = cat([196, 179, 143, 103, 101], v) + r
        base = 1424 - 83 * max(0, cos(a)) ** 1.7 + 6 * sin(a)
        top = 1556 - 22 * cos(a) + 11 * sin(a)
        return V((w * sin(a), -depth * cos(a), mix(base, top, v)))

    d.grid(
        "black",
        (48, 21),
        (16, 7),
        throat,
        "chest",
        lambda u, v, p: 0.69 + 0.27 * sin(pi * v),
        True,
        uv=(2.37, 0.88),
    )
    for t in [0, 1]:
        d.cord("brass", (46, 21), lambda u: throat(u, t, 4), 4.7, "chest")
    d.cord("shine", (45, 0), lambda u: throat(u, 0.89, 3), 1.92, "chest", stage=2, k=4)
    # The captain's acorn is chased into a diamond escutcheon.
    center = V((0, -201, 1383))

    def crest(u, v):
        a = 2 * pi * u
        return center + V((sin(a) * 66 * (1 - v), -12 * sin(2 * v), cos(a) * 81 * (1 - v)))

    for m, t in [("brass", 0), ("black", 0.17), ("steel", 0.32)]:
        d.grid(
            m,
            (20, 9),
            (5, 3),
            lambda u, v: crest(u, t + (0.18 if t < 0.32 else 0.67) * v),
            "chest",
            wrap=True,
            uv=(0.48, 0.25),
        )
    d.bead("brass", center - Y * 16 - Z * 6, (25, 15, 31), "chest")
    d.bead("glass", center - Y * 24 - Z * 9, (18, 13, 23), "chest")
    d.bead("shine", center - Y * 25 + Z * 8, (25, 13, 12), "chest")
    d.cord(
        "brass", (9, 4), lambda t: center - Y * 28 + Z * (14 + 21 * t) + X * t * t * 11, 4.3, "chest"
    )
    for sign in [-1, 1]:
        for j in range(2):

            def spray(u, v):
                a = sign * (0.19 + v * (0.49 + 0.17 * j))
                t = 0.12 + 0.23 * v + 0.155 * j
                return throat(a / (2 * pi), t, 5 + 3 * sin(pi * u)) + Z * (u - 0.5) * (20 - 15 * v)

            d.grid(
                "brass",
                (6, 3),
                (15, 6),
                spray,
                "chest",
                lambda u, v, p: 0.65 + 0.31 * sin(pi * u),
                flip=sign > 0,
                stage=2 + j,
                uv=(0.36, 0.12),
            )


def mantle(d):
    d.section = "Storm mantle"

    # The upper row seats inside the neck plate. The shield side carries
    # a deeper fall with more fabric to throw into the wind during a pivot.
    def sail(u, v, offset=0):
        a = 2 * u - 1
        edge = 791 + 119 * abs(a) ** 1.38 - 127 * a + 27 * sin(5 * pi * u - 0.45)
        length = 1501 - edge
        width = cat([139, 216, 248, 276, 301], v)
        x = width * a + 52 * v**1.6
        z = 1500 + 11 * cos(6 * pi * u) - v * length
        w = a + 0.12 * sin(4 * v) - 0.07 * sin(pi * u)
        y = cat([127, 187, 222, 278, 303], v)
        y -= (36 + 21 * v) * a * a
        y += (9 + 17 * v) * sin(5 * pi * w - 0.6 * v) + 9 * cos(3.7 * pi * a + 2 * v)
        return V((x, y + offset, z))

    def cw(u, v, p):
        return cape(0.775 * v, u)

    d.grid(
        "scarlet",
        (39, 16),
        (29, 11),
        sail,
        cw,
        lambda u, v, p: 0.74 + 0.18 * cos(10 * pi * u + v) + 0.08 * sin(6 * pi * u) - 0.14 * v,
        uv=(2.96, 2.83),
    )
    for side in [0, 1]:
        d.cord("fine", (30, 10), lambda v: sail(side, v), 5, lambda u, v, p: cw(side, v, p))
        d.cord(
            "brass",
            (30, 0),
            lambda v: sail(0.043 + 0.914 * side, v, 2),
            2,
            lambda u, v, p: cw(0.043 + 0.914 * side, v, p),
            stage=2,
            k=4,
        )
    d.grid(
        "dark",
        (39, 16),
        (7, 3),
        lambda u, v: sail(u, 0.901 + 0.084 * v, 4),
        lambda u, v, p: cw(u, 0.901 + 0.084 * v, p),
        stage=2,
        uv=(2.86, 0.25),
    )
    d.cord("fine", (41, 16), lambda u: sail(u, 1, 1), 5.1, lambda u, v, p: cw(v, 1, p))
    d.cord("brass", (39, 15), lambda u: sail(u, 0.9, 6), 3.6, lambda u, v, p: cw(v, 0.9, p), stage=2)
    # Split-chevron embroidery follows the same weights as the backing.
    for sign in [-1, 1]:
        for j in range(2):

            def tick(v):
                return 0.5 + sign * v * (0.176 + 0.098 * j), 0.79 - 0.14 * j - 0.19 * v

            def applique(u, v):
                a, b = tick(v)
                return sail(a, b + 0.04 * (1 - v * 0.7) * u, 5)

            def aw(u, v, p):
                a, b = tick(v)
                return cw(a, b + 0.04 * (1 - v * 0.7) * u, p)

            d.grid(
                "brass" if j else "fine",
                (6, 3),
                (18, 7),
                applique,
                aw,
                lambda u, v, p: 0.56 + 0.35 * sin(pi * u),
                stage=2 + j,
                uv=(0.17, 0.83),
            )
    for j in range(2):

        def fall(u, v):
            a = mix(1.545 + 0.11 * j, 2 * pi - 1.545 - 0.11 * j, u)
            w = cat([184, 236, 244, 260], v)
            x = (w - 23 * j) * sin(a)
            y = -(212 + 9 * v - 18 * j) * cos(a) + 4
            lift = 83 * abs(sin(a)) ** 2.9
            z = (
                1504
                + 28 * j
                + 17 * sin(a)
                - v * (113 + 37 * j + 25 * cos(4 * a + 0.37))
                + lift * (0.31 + 0.25 * v)
            )
            return V((x, y, z))

        d.grid(
            "scarlet",
            (39, 15),
            (9, 4),
            fall,
            "chest",
            lambda u, v, p: 0.63 + 0.22 * cos(pi * v) + 0.18 * sin(16 * pi * u + v),
            flip=True,
            uv=(2.17, 0.46),
        )
        d.cord("fine", (40, 14), lambda u: fall(u, 1), 4.5, "chest")
    # Spliced velvet returns to the front under brass brooches. Each
    # return rests above the plate, rather than emerging through its shell.
    for sign in [-1, 1]:

        def strap(u, v):
            w = 2 * u - 1
            x = cat([164, 177, 169, 156, 146, 135], v)
            y = cat([139, 80, -13, -117, -158, -161], v)
            z = cat([1486, 1523, 1554, 1531, 1471, 1412], v)
            span = cat([48, 44, 39, 34, 29, 18], v)
            p = V(
                (
                    sign * (x + w * span),
                    y + 4 * sin(4 * pi * u) - 5 * sin(pi * u),
                    z + 11 * sin(pi * u) - 4 * cos(4 * pi * u) * sin(pi * v),
                )
            )
            return p

        d.grid(
            "scarlet",
            (13, 6),
            (21, 9),
            strap,
            "chest",
            lambda u, v, p: 0.68 + 0.17 * sin(4 * pi * u + v) - 0.06 * cos(2 * pi * v),
            flip=sign > 0,
            uv=(0.54, 1.28),
        )
        for t in [0, 1]:
            d.cord("fine", (21, 8), lambda v: strap(t, v), 4.5, "chest")
        d.cord(
            "brass",
            (20, 0),
            lambda v: strap(0.161, v) + V((0, -v * 2.8, 3)),
            1.86,
            "chest",
            stage=2,
            k=4,
        )
        p = strap(0.5, 0.954) - Y * 5
        d.bead("brass", p, (25, 13, 26), "chest")
        d.bead("black", p - Y * 6, (19, 13, 20), "chest")
        d.bead("shine", p - Y * 14, (10, 9, 11), "chest", stage=2)


def shoulder(d):
    for sign, hand in [(1, "L"), (-1, "R")]:
        d.section = "Reinforced shoulder " + hand
        arm = "upper_arm." + hand
        grip = "forearm." + hand
        joint = "clavicle." + hand
        guard = sign == 1
        a = V((198 * sign, 0, 1460))
        b = V((327 * sign, -11, 1190))
        c = V((407 * sign, -27, 971))

        def segment(t, phi, r):
            p, q = (a, b) if t < 1 else (b, c)
            center = mix(p, q, t if t < 1 else t - 1)
            axis = unit(q - p)
            outer = unit(axis.cross(Y)) * sign
            depth = axis.cross(outer) * sign
            return center + r * (outer * cos(phi) + depth * sin(phi))

        def sleeve(u, v):
            phi = 2 * pi * u
            radius = cat([2, 65, 79, 78, 74, 72, 67, 64, 61, 56, 53, 51, 47, 44, 39], v)
            tuck = (sin(81 * v + 2 * cos(phi)) + sin(73 * v + phi)) * g(v, 0.56, 0.13)
            return segment(-0.193 + 2.14 * v, phi, radius + tuck * 3.2)

        def sw(u, v, p):
            return blend(arm, grip, ease((v - 0.499) / 0.134))

        d.grid(
            "dark",
            (24, 11),
            (32, 14),
            sleeve,
            sw,
            lambda u, v, p: 0.75 + 0.13 * sin(v * 149) - 0.14 * cos(8 * pi * u + v),
            True,
            flip=sign < 0,
            uv=(1.42, 2.14),
        )
        for j, t in enumerate([0.64, 0.82]):
            d.grid(
                "hide",
                (23, 10),
                (5, 3),
                lambda u, v: segment(t + 0.114 * v, 2 * pi * u, 81 - 16 * t + 4 * sin(pi * v)),
                arm,
                wrap=True,
                flip=sign < 0,
                uv=(1.24, 0.21),
            )
            d.cord("brass", (22, 10), lambda u: segment(t, 2 * pi * u, 85 - 16 * t), 3.4, arm)

        # The arm rotates under a raised shell. Its top follows the
        # collarbone while the rolled lames articulate with the humerus.
        def shoulder_weight(t):
            return blend(joint, arm, 0.24 + 0.76 * ease((t + 0.17) / 0.82))

        for j in range(3):

            def lames(u, v, l=0):
                phi = (u - 0.5) * (3.81 + 0.38 * j)
                ang = abs(2 * u - 1)
                t = 0.515 - 0.16 * j + 0.255 * v - 0.093 * ang + 0.053 * cos(3 * pi * u)
                radius = (121 if guard else 102) + 9 * j + 13 * v - 14 * ang + l
                return t, segment(t, phi, radius)

            def lw(u, v, p):
                return shoulder_weight(lames(u, v)[0])

            d.grid(
                "black" if j == 1 else "steel",
                (25, 11),
                (8, 4),
                lambda u, v: lames(u, v)[1],
                lw,
                lambda u, v, p: 0.52 + 0.39 * v - 0.11 * abs(2 * u - 1),
                flip=sign < 0,
                stage=1 + j,
                uv=(1.52, 0.38),
            )
            d.cord(
                "brass",
                (27, 11),
                lambda u: lames(u, 1, 2)[1],
                4.4,
                lambda u, v, p: lw(v, 1, p),
                stage=1 + j,
            )
            for t in [0.15, 0.83]:
                p = lames(t, 0.8, 5)[1]
                d.bead("shine", p, 6, lw(t, 0.8, p), segments=(7, 4), rings=(4, 3), stage=j + 1)

        # A strong groove arcs between the load-bearing flutes. A rolled
        # border returns under the outer lip and casts a narrow contact shadow.
        def armor(u, v, h=0):
            phi = (u - 0.5) * 4.56
            edge = abs(2 * u - 1)
            yaw = (1 - edge) ** 0.81
            start = -0.28 - 0.03 * guard + 0.053 * edge
            bottom = 0.286 + 0.076 * guard - 0.18 * edge + 0.031 * sin(5 * pi * u)
            t = mix(start, bottom, v)
            radius = cat([22, 84, 119, 144, 146, 151], v)
            radius += guard * 31 * v + yaw * (11 + 12 * guard)
            radius -= 22 * edge
            rib = 8 * sin(pi * v) ** 1.6 * (cos(phi * 7) + 0.19 * cos(phi * 14))
            return t, segment(t, phi, radius + rib + h)

        def pw(u, v, p):
            return shoulder_weight(armor(u, v)[0])

        d.grid(
            "steel",
            (47, 19),
            (19, 8),
            lambda u, v: armor(u, v)[1],
            pw,
            lambda u, v, p: 0.63 + 0.26 * sin(pi * v) + 0.10 * cos(32 * u),
            flip=sign < 0,
            uv=(2.17, 0.85),
        )

        def inner(u, v):
            return mix(armor(u, 1, 2)[1], armor(u, 0.974, -23)[1], v)

        d.grid(
            "black",
            (43, 17),
            (4, 2),
            inner,
            lambda u, v, p: pw(u, 0.98, p),
            flip=sign < 0,
            uv=(2, 0.12),
        )
        d.cord("brass", (45, 18), lambda u: armor(u, 1, 4)[1], 6, lambda u, v, p: pw(v, 1, p))
        d.cord("black", (42, 17), lambda u: armor(u, 0.89, 3)[1], 4, lambda u, v, p: pw(v, 0.89, p))
        for t in [0.0, 1.0]:
            d.cord("brass", (18, 7), lambda v: armor(t, v, 1)[1], 4, lambda u, v, p: pw(t, v, p))
        for j in [-2, -1, 0, 1, 2]:

            def line(t):
                return 0.5 + 0.194 * j * (0.85 + 0.15 * t)

            d.cord(
                "shine",
                (17, 6 if not j else 0),
                lambda v: armor(line(v), 0.09 + 0.82 * v, 4)[1],
                lambda v: 1.6 + 2.9 * sin(pi * v),
                lambda u, v, p: pw(line(v), 0.09 + 0.82 * v, p),
                k=4,
                stage=2,
            )
        # Asymmetrical reinforcing rondel. Its prow stands clear of the
        # blade and carries a recessed cabochon on the shield side only.
        if guard:

            def boss(u, v, h=0):
                a = 2 * pi * u
                x = 0.78 + 0.109 * cos(a) * (1 - v)
                y = 0.58 + 0.326 * sin(a) * (1 - v)
                return x, y, armor(x, y, 10 + 18 * v + h)[1]

            def weight(u, v, p):
                i, j, _ = boss(u, v)
                return pw(i, j, p)

            d.grid(
                "black",
                (26, 11),
                (8, 4),
                lambda u, v: boss(u, v)[2],
                weight,
                wrap=True,
                stage=2,
                uv=(0.7, 0.32),
            )
            d.cord(
                "brass",
                (28, 11),
                lambda u: boss(u, 0, 2)[2],
                5.8,
                lambda u, v, p: weight(v, 0, p),
                stage=2,
            )
            d.cord(
                "brass",
                (24, 10),
                lambda u: boss(u, 0.38, 4)[2],
                4,
                lambda u, v, p: weight(v, 0.38, p),
                stage=3,
            )
            p = boss(0, 1, 3)[2]
            d.bead("glass", p, (17, 17, 22), weight(0, 1, p), stage=2)
            for j in range(3):

                def crest(u, v):
                    t = 0.58 + 0.112 * j + 0.09 * (u - 0.5) * (1 - v)
                    lift = (72 + 18 * j) * v
                    return armor(t, 0.76 - 0.51 * v, 8)[1] + V(
                        (13 * v, 34 * v, lift + 10 * sin(pi * u))
                    )

                def pose(u, v, p):
                    return pw(0.58 + 0.112 * j, 0.76 - 0.51 * v, p)

                d.grid(
                    "black",
                    (7, 4),
                    (11, 5),
                    crest,
                    pose,
                    lambda u, v, p: 0.75 + 0.2 * cos(pi * u),
                    stage=3,
                    uv=(0.21, 0.39),
                )
                d.cord(
                    "brass", (12, 6), lambda v: crest(1, v), 3.4, lambda u, v, p: pose(1, v, p), stage=3
                )
        d.section = "Couter and gauntlet " + hand

        def elbow(u, v):
            a = (u - 0.5) * 3.97
            t = 0.833 + 0.362 * v - 0.03 * sin(3 * pi * u)
            radius = 68 + 29 * sin(pi * v) + 12 * sin(pi * u)
            return segment(t, a, radius)

        def ew(u, v, p):
            return blend(arm, grip, ease(v))

        d.grid(
            "black",
            (25, 11),
            (10, 5),
            elbow,
            ew,
            lambda u, v, p: 0.56 + 0.34 * sin(pi * v),
            flip=sign < 0,
            uv=(1.19, 0.52),
        )
        for t in (0, 1):
            d.cord("brass", (24, 11), lambda u: elbow(u, t), 4.5, lambda u, v, p: ew(v, t, p))

        def brace(u, v, h=0):
            a = 2 * pi * u
            t = 1.162 + 0.772 * v
            rad = cat([76, 68, 62, 59, 51, 58], v) + 5 * cos(5 * a) + h
            return segment(t, a, rad)

        d.grid(
            "steel",
            (25, 12),
            (14, 7),
            brace,
            grip,
            lambda u, v, p: 0.63 + 0.21 * sin(10 * pi * u) + 0.13 * v,
            True,
            flip=sign < 0,
            uv=(1.1, 0.91),
        )
        for t in [0, 0.91]:
            d.grid(
                "black",
                (26, 12),
                (4, 3),
                lambda u, v: brace(u, t + 0.092 * v, 4.2),
                grip,
                wrap=True,
                flip=sign < 0,
                uv=(1.1, 0.18),
            )
            d.cord("brass", (26, 12), lambda u: brace(u, t, 6.2), 4.6, grip)
        for part in (0, 1):

            def cuff(u, v):
                phi = 0.645 * (u - 0.5)
                t = 0.033 + 0.29 * part + 0.48 * v + 0.12 * sin(pi * u) * (1 - v)
                return brace(phi, t, 6 + 9 * v)

            d.grid(
                "black" if part else "steel",
                (21, 9),
                (8, 4),
                cuff,
                grip,
                lambda u, v, p: 0.54 + 0.39 * v,
                flip=sign < 0,
                stage=part + 2,
                uv=(0.88, 0.34),
            )
            d.cord("shine", (21, 9), lambda u: cuff(u, 1), 3.2, grip, stage=part + 2)
        for t in [0.0, 0.22, -0.22]:
            d.cord("shine", (17, 0), lambda v: brace(t, v, 7), 1.8, grip, k=4, stage=2)


def skirt(d):
    d.section = "Sword belt and fauld"

    def belt(u, v, h=0):
        a = 2 * pi * u
        r = cat([246, 224, 202, 183, 165], v)
        q = cat([167, 160, 153, 132, 108], v)
        return V((sin(a) * (r + h), -cos(a) * (q + h), 899 + 157 * v + 11 * sin(a - 0.5)))

    def fauld(u, v, p):
        # The lower ring is hung from the first plate of each thigh.
        # The joint at the buckle travels less than its outer edge.
        hinge = 0.44 * ease((966 - p.z) / 62) * ease((abs(p.x) - 3) / 72)
        return blend(torso(p.z), "thigh.L" if p.x > 0 else "thigh.R", hinge)

    d.grid(
        "black",
        (41, 18),
        (13, 6),
        belt,
        fauld,
        lambda u, v, p: 0.69 + 0.14 * sin(16 * pi * u),
        True,
        uv=(2.5, 0.83),
    )
    for i in [0, 1]:
        d.grid(
            "black",
            (41, 18),
            (6, 3),
            lambda u, v: belt(u, 0.083 + 0.193 * i + 0.241 * v, 11 - 7 * v),
            fauld,
            wrap=True,
            uv=(2.5, 0.26),
        )
        d.cord("brass", (41, 18), lambda u: belt(u, 0.083 + 0.193 * i, 13), 3.7, fauld)
    d.grid(
        "hide",
        (43, 18),
        (8, 4),
        lambda u, v: belt(u, 0.463 + 0.411 * v, 10 + 3 * sin(pi * v)),
        torso_weight,
        wrap=True,
        uv=(2.5, 0.37),
    )
    for t in [0.46, 0.87]:
        d.cord("brass", (43, 19), lambda u: belt(u, t, 13), 4.3, torso_weight)
    for t in [0.093, 0.245, 0.36, 0.49, 0.65, 0.755, 0.89]:
        d.grid(
            "black",
            (6, 3),
            (8, 4),
            lambda u, v: belt(u * 0.022 + t, 0.39 + 0.58 * v, 18),
            torso_weight,
            wrap=False,
            uv=(0.12, 0.5),
        )
        p = belt(0.011 + t, 0.742, 23)
        d.bead("shine", p, 7.5, torso(p.z), rings=(4, 3), segments=(7, 4), stage=2)
    p = belt(0, 0.64, 23)

    def buckle(u, v):
        a = 2 * pi * u
        c, s = cos(a), sin(a)
        return p + V(
            (
                49 * mathcopysign(abs(c) ** 0.5, c) * (1 - v),
                -16 * v,
                41 * mathcopysign(abs(s) ** 0.5, s) * (1 - v),
            )
        )

    d.grid("brass", (18, 9), (5, 3), lambda u, v: buckle(u, 0.24 * v), "pelvis", wrap=True)
    d.grid("black", (18, 9), (5, 3), lambda u, v: buckle(u, 0.24 + 0.75 * v), "pelvis", wrap=True)
    d.cord("shine", (16, 7), lambda t: p + V((0, -17, -28 + 56 * t)), 4.5, "pelvis")
    d.cord("shine", (13, 6), lambda t: p + V((-22 + t * 44, -17, 8)), 4.5, "pelvis")
    for sign, side in [(1, "L"), (-1, "R")]:
        d.section = "Hanging plates " + side
        bone = "thigh." + side

        def leg(u, v):
            a = 2 * pi * u
            r = cat([87, 94, 91, 83, 77], v)
            return V((sign * (101 + r * sin(a)), -r * cos(a) + 4 - 12 * v, 924 - 365 * v))

        def upper(u, v, p):
            return blend("pelvis", bone, ease((960 - p.z) / 118))

        d.grid(
            "dark",
            (23, 11),
            (14, 6),
            leg,
            upper,
            lambda u, v, p: 0.59 + 0.22 * cos(17 * pi * v + sin(6 * pi * u)),
            True,
            flip=sign > 0,
            uv=(1.16, 1.19),
        )
        d.grid(
            "hide",
            (24, 10),
            (5, 3),
            lambda u, v: leg(u, 0.715 + 0.113 * v)
            + V((sign * sin(2 * pi * u) * 6, -cos(2 * pi * u) * 6, 0)),
            bone,
            wrap=True,
            flip=sign > 0,
            uv=(1, 0.2),
        )

        # The deepest lames end directly above the poleyn. The inner cut
        # keeps the thighs able to pass one another during a sidestep.
        def plates(u, v, h=0):
            a = 0.074 + 3.62 * u
            radius = 117 + 18 * v + 5 * cos(6 * a) + h
            z = 953 - v * (291 + 29 * sin(pi * u) - 18 * cos(4 * pi * u))
            radius -= 15 * (1 - ease(v / 0.276))
            return V((sign * (100 + radius * sin(a)), -5 - radius * cos(a) + v * 9, z))

        def weight(u, v, p):
            return blend("pelvis", bone, ease((965 - p.z) / 107))

        d.grid(
            "black",
            (23, 11),
            (10, 6),
            plates,
            weight,
            lambda u, v, p: 0.59 + 0.22 * sin(pi * v),
            flip=sign > 0,
            uv=(1.41, 0.96),
        )
        d.cord("brass", (23, 11), lambda u: plates(u, 1), 4.7, weight)
        for j in range(4):

            def tile(u, v):
                t = 0.001 + 0.207 * j + 0.327 * v
                return plates(u, t, 8 + 12 * v)

            d.grid(
                "black" if j == 0 else "steel",
                (21, 10),
                (8, 4),
                tile,
                weight,
                lambda u, v, p: 0.47 + 0.45 * v,
                flip=sign > 0,
                stage=max(1, j),
                uv=(1.31, 0.34),
            )
            d.cord(
                "brass" if j == 3 else "shine",
                (24, 11),
                lambda u: tile(u, 1),
                3.9,
                weight,
                stage=max(1, j),
            )
            for s in [0.181, 0.746]:
                p = tile(s, 0.78)
                d.bead(
                    "brass", p, 6.9, weight(s, 0.78, p), segments=(7, 4), rings=(4, 3), stage=max(1, j)
                )
        d.section = "Articulated poleyn " + side

        def knee(u, v, h=0):
            a = -1.07 + 3.02 * u
            r = 85 + 17 * sin(pi * v) + h + 8 * (1 - abs(u * 2 - 1))
            z = 637 - 174 * v - 43 * abs(2 * u - 1) * (1 - 2 * v)
            return V((sign * (104 + r * sin(a)), -11 - r * cos(a), z))

        def hinges(u, v, p):
            return blend(bone, "shin." + side, ease((567 - p.z) / 113))

        d.grid(
            "black",
            (21, 9),
            (12, 6),
            knee,
            hinges,
            lambda u, v, p: 0.54 + 0.32 * sin(pi * u),
            flip=sign > 0,
            uv=(1.11, 0.78),
        )
        for t in [0, 1]:
            d.cord("brass", (21, 9), lambda u: knee(u, t), 4.2, hinges)

        def shell(u, v):
            a = 0.11 + 0.723 * u
            return knee(a, 0.13 + 0.72 * v, 8 + 14 * sin(pi * u) ** 2 * (1 - abs(2 * v - 1)))

        d.grid(
            "steel",
            (19, 9),
            (11, 5),
            shell,
            hinges,
            lambda u, v, p: 0.68 + 0.23 * sin(pi * v),
            flip=sign > 0,
            stage=2,
            uv=(0.9, 0.55),
        )
        d.cord("shine", (15, 7), lambda v: shell(0.36, v), 3.3, hinges, stage=2)
        center = knee(0.82, 0.5, 8)
        d.bead("brass", center, (11, 18, 19), hinges(0.82, 0.5, center), stage=2)
        d.bead("black", center + X * (sign * 5.4), (9, 12, 13), hinges(0.82, 0.5, center), stage=3)
        d.section = "Split silk tabard " + side

        def fall(u, v, h=0):
            width = 93 - 23 * v + 6 * sin(pi * v)
            x = sign * (3 + u * width + 27 * v**1.38)
            z = 954 - v * (456 - 48 * abs(u * 2 - 1) + 12 * sign)
            y = (
                -171
                - 59 * v
                - (14 * sin(pi * u + v) + 6 * cos(3 * pi * u + v * 7)) * ease(v / 0.21)
                - h
            )
            return V((x, y, z))

        def tw(u, v, p):
            # The left and right tails use separate leading controls so
            # each can follow its own knee on a lunge.
            tail = blend(bone, lattice("front" + side, 0.842 * v, 0.371 * u), 0.23 + 0.247 * v)
            return blend("pelvis", tail, ease((v + 0.046) / 0.31))

        d.grid(
            "scarlet",
            (16, 7),
            (24, 11),
            fall,
            tw,
            lambda u, v, p: 0.59 + 0.28 * sin(pi * u) + 0.091 * sin(4 * pi * u + 7 * v),
            flip=sign > 0,
            uv=(0.57, 1.69),
        )
        for edge in [0, 1]:
            d.cord("fine", (25, 11), lambda v: fall(edge, v), 4.4, lambda u, v, p: tw(edge, v, p))
            d.cord(
                "brass",
                (24, 0),
                lambda v: fall(0.102 + 0.805 * edge, v, 3),
                1.83,
                lambda u, v, p: tw(0.102 + 0.805 * edge, v, p),
                k=4,
                stage=2,
            )
        for t in [0.836, 0.954]:
            d.cord("brass", (17, 7), lambda u: fall(u, t, 3), 3.4, lambda u, v, p: tw(v, t, p), stage=2)
        for j in [0, 1]:

            def pennon(u, v):
                w = (2 * u - 1) * 0.34 * sin(pi * v)
                t = 0.41 + j * 0.215 + 0.17 * v
                return fall(0.5 + w, t, 4)

            d.grid(
                "fine" if not j else "brass",
                (7, 4),
                (12, 5),
                pennon,
                lambda u, v, p: tw(0.5, 0.41 + j * 0.215 + 0.17 * v, p),
                lambda u, v, p: 0.66 + 0.23 * u,
                flip=sign > 0,
                stage=3,
                uv=(0.16, 0.22),
            )


def sallet(d):
    d.section = "Open sallet and swept cheek vanes"
    d.hat = True

    # A clear eye line sits below the hammered brow. Longer cheek pieces
    # protect the ears, leaving the lower face free for expression.
    def dome(u, v, h=0):
        a = 2 * pi * u
        w = cat([126, 128, 126, 111, 81, 40, 1], v)
        depth = cat([131, 136, 138, 124, 81, 43, 2], v)
        start = 1607 + 144 * ease((cos(a) + 0.28) / 0.76) - 13 * g(sin(a), 0, 0.3) * max(0, cos(a))
        roll = 3 * cos(10 * a) * sin(pi * v)
        return V(
            (
                (w + h + roll) * sin(a),
                14 - (depth + h + roll) * cos(a) + 23 * v,
                mix(start, 1881, sin(v * pi * 0.495)),
            )
        )

    d.grid(
        "steel",
        (51, 21),
        (18, 8),
        dome,
        "head",
        lambda u, v, p: 0.66 + 0.18 * sin(pi * v) + 0.11 * cos(20 * pi * u),
        True,
        uv=(2.16, 0.86),
    )
    d.cord("black", (49, 21), lambda u: dome(u, 0, 2), 6, "head")
    for t in [0.696, 0.804]:
        d.cord("shine", (23, 0), lambda v: dome(t, 0.14 + 0.78 * v, 1), 2.7, "head", stage=2)

    def band(u, v, h=0):
        a = 2 * pi * u
        c = cos(a)
        w = 130 + 7 * sin(pi * v) + h
        start = 1677 + 87 * c - 22 * g(c, 1, 0.052)
        z = start + 44 * v + 15 * max(0, c) ** 6 * v
        return V((w * sin(a), -c * (w + 5 + 9 * max(c, 0) ** 4) + 16, z))

    d.grid(
        "black",
        (49, 22),
        (9, 4),
        band,
        "head",
        lambda u, v, p: 0.66 + 0.26 * sin(pi * v),
        True,
        uv=(2.15, 0.31),
    )
    for t in [0, 1]:
        d.cord("brass", (50, 22), lambda u: band(u, t, 3), 4.2, "head")

    # A central raised comb sweeps back like a forged leaf, with a
    # sharply creased front face instead of a second bulky helmet.
    def spine(u, v, h=0):
        a = pi * (1.061 * v - 0.096)
        width = cat([3, 18, 21, 13, 2], v)
        y = -139 * cos(a) + 17 + 29 * v
        z = 1795 + 115 * sin(a) + 6 * sin(pi * v)
        return V(((u - 0.5) * width * 2, y - h * cos(a) - 9 * sin(pi * u), z + h * sin(a)))

    d.grid(
        "brass",
        (9, 5),
        (27, 12),
        spine,
        "head",
        lambda u, v, p: 0.57 + 0.39 * sin(pi * u),
        uv=(0.36, 1.34),
    )
    d.cord("shine", (28, 11), lambda t: spine(0.5, t, 3), 4.1, "head")
    for edge in [0, 1]:

        def ridge(u, v):
            p = spine(edge, v)
            return p + V(((1 - 2 * edge) * (-13 + 9 * v), -34 * v, -14 - 48 * ease(v / 0.28))) * u

        d.grid(
            "black",
            (5, 3),
            (29, 12),
            ridge,
            "head",
            lambda u, v, p: 0.66 + 0.2 * sin(pi * u),
            flip=edge == 1,
            uv=(0.25, 1.3),
        )
    for sign in [-1, 1]:

        def cheek(u, v, h=0):
            a = sign * mix(1.03 - 0.22 * v, 2.07 + 0.22 * v, u)
            depth = 128 + h - 25 * v
            height = 1733 - 169 * v - 47 * u * (1 - v) + 21 * abs(2 * u - 1) * v
            return V(((134 + h - 30 * v) * sin(a), -depth * cos(a) + 5, height))

        d.grid(
            "black",
            (19, 8),
            (13, 6),
            cheek,
            "head",
            lambda u, v, p: 0.7 + 0.17 * sin(pi * u),
            flip=sign > 0,
            uv=(0.56, 0.6),
        )
        d.cord("brass", (14, 6), lambda v: cheek(0, v), 4, "head")
        d.cord("brass", (19, 8), lambda u: cheek(u, 1), 4, "head")
        d.grid(
            "steel",
            (15, 7),
            (10, 4),
            lambda u, v: cheek(0.124 + 0.786 * u, 0.21 + 0.72 * v, 6),
            "head",
            lambda u, v, p: 0.61 + 0.31 * u,
            flip=sign > 0,
            stage=2,
            uv=(0.49, 0.47),
        )
        for j in range(3):
            d.cord(
                "black",
                (9, 0),
                lambda t: cheek(0.23 + 0.46 * t, 0.49 + 0.113 * j - 0.07 * t, 9),
                3.3,
                "head",
                k=4,
                stage=2,
            )
        center = V((sign * 141, -13, 1707))
        d.bead("black", center, (18, 40, 41), "head")
        d.bead("brass", center + X * sign * 9, (17, 32, 34), "head")
        d.bead("glass", center + X * sign * 20, (14, 18, 20), "head", stage=2)
        # Three nested spear leaves distinguish the captain in silhouette.
        for j in range(3):

            def vane(u, v):
                span = 1 - abs(2 * u - 1)
                wid = (2 * u - 1) * cat([11, 29, 24, 12, 0.8], v)
                x = 140 + (66 + 14 * j) * v + 17 * sin(pi * v) + 9 * span
                y = -1 + (129 + 24 * j) * v + wid
                z = 1719 + (199 - 59 * j) * v + 34 * sin(pi * v) - wid * 0.8
                return V((x * sign, y, z))

            d.grid(
                "shine" if j == 1 else "steel",
                (8, 4),
                (14, 6),
                vane,
                "head",
                lambda u, v, p: 0.56 + 0.39 * u,
                flip=sign < 0,
                stage=j + 1,
                uv=(0.3, 0.82),
            )
            d.cord(
                "brass", (16, 7), lambda v: vane(0.5, v), lambda t: 4.2 - 2.8 * t, "head", stage=j + 1
            )
            d.cord("black", (15, 0), lambda v: vane(1, v), 3, "head", stage=j + 1, k=4)
    d.hat = False


def assemble():
    catalog = dict(palette=palette, replace=replace, train=True, detail=[])
    audits = []
    for low in [False, True]:
        d = Loom(low, "Citadel", palette, replace)
        robe(d)
        record, stats = d.pack(rig)
        catalog["detail"].append(record)
        audits.append(stats)
        print("CITADEL", low, json.dumps(stats), flush=True)
        if int(os.getenv("REGALIA_PREVIEW", "-1")) == int(low):
            tier = int(os.getenv("REGALIA_TIER", "3"))
            helmet = os.getenv("REGALIA_HELMET", "1") == "1"
            objects = d.dress(rig, tier, helmet)
            for o in objects:
                o["citadel"] = True
    code = (
        "// Original native Citadel knight harnesses. Regenerate with art/armory/knight.py.\nconst D3_KNIGHT_MESH="
        + json.dumps(catalog, separators=(",", ":"))
        + ";\n"
    )
    (out / "knight-catalog.js").write_text(code)
    (out / "knight-audit.json").write_text(json.dumps(audits, indent=2) + "\n")
    print("CITADEL size", len(code), flush=True)


assemble()
