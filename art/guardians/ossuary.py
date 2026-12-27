"""The Crypt Keeper. A bell-ringer whose burial veil outlasted the choir."""

from reliquary import *


def skull():
    head = "head"
    # The temporal vault recedes sharply, leaving the orbit, cheekbone and
    # grinning maxilla proud of the socket. Group the eye lights independently.
    sections = [
        (2.441, 0, -0.322, 0.161, 0.102),
        (2.482, 0, -0.306, 0.242, 0.155),
        (2.558, 0, -0.251, 0.292, 0.211),
        (2.648, 0, -0.178, 0.389, 0.284),
        (2.77, -0.004, -0.111, 0.417, 0.354),
        (2.956, -0.012, -0.093, 0.454, 0.401),
        (3.092, -0.009, -0.073, 0.413, 0.376),
        (3.213, 0.007, -0.061, 0.288, 0.271),
        (3.275, 0.009, -0.066, 0.145, 0.141),
        (3.29, 0.01, -0.059, 0.016, 0.031),
    ]

    def orbital(x, z):
        p = abs(x)
        return sqrt(((p - 0.191) / 0.173) ** 2 + ((z - 2.782 - 0.19 * (p - 0.185)) / 0.144) ** 2)

    def surface(x, y, z, a, t):
        front = smooth(-sin(a))
        r = orbital(x, z)
        l = abs(x)
        # Hand-place supraorbital hollows, nasal spine and temporal fossa.
        camber = 0.118 * gauss(r, 0.28, 0.68) - 0.04 * gauss(r, 1.035, 0.22)
        camber -= 0.051 * gauss(x, -0.003, 0.062) * gauss(z, 2.737, 0.173)
        camber += 0.044 * gauss(l, 0.324, 0.079) * gauss(z, 2.591, 0.093)
        camber -= 0.054 * gauss(z, 2.573, 0.12) * gauss(l, 0.154, 0.144)
        return (
            x - 0.012 * gauss(z, 3.05, 0.21),
            y + front * camber,
            z + 0.009 * sin(a * 3 + t * 3.4),
        )

    def old(p, a, t, g):
        x, y, z = p
        r = orbital(x, z)
        c = mix("#755a54", "#f7dfb6", clamp(0.12 + 0.73 * t + 0.32 * max(0, -sin(a)) - 0.08 * g))
        if y < -0.23:
            c = mix(c, "#503241", clamp(1.84 - 1.3 * r))
            c = mix(c, "#ffe9c6", 0.54 * gauss(r, 1.16, 0.24))
        c = mix(c, "#714344", 0.23 * gauss(z, 3.035, 0.097) + 0.16 * gauss(x, -0.35, 0.084))
        return c

    shell(
        "Hollowed temporal vault",
        sections,
        WARM,
        head,
        m=bone,
        n=42,
        k=28,
        sculpt=surface,
        paint=old,
    )
    for s in SIDES:

        def at(x, y, z):
            return (s * x, y, z + 0.009 * s)

        # Uneven concave socket, obsidian behind a small round three-tone soul.
        def bowl(u, t):
            a = u * TAU
            rr = 0.015 + 0.985 * t
            dx = 0.171 * rr * cos(a)
            x = 0.184 + dx
            z = 2.778 + 0.132 * rr * sin(a) + 0.217 * dx
            y = -0.462 + 0.19 * dx + 1.02 * dx * dx - 0.077 * (1 - rr * rr)
            return at(x, y, z)

        def dark(u, t, p):
            return mix(
                "#0b0d1c", "#493142", smooth((t - 0.62) / 0.38) * (0.48 - 0.38 * sin(u * TAU))
            )

        net(
            "Sunken violet orbital cavity",
            22,
            4,
            bowl,
            dark,
            head,
            m=cloth,
            cycle=True,
            ends=False,
            keep=True,
        )
        ridge = lambda name, pts, w, hue, d=1: line(
            name,
            [at(*p) for p in pts],
            w,
            hue,
            head,
            m=bone,
            d=d,
            n=7,
            normal=(0, -1, 0.1),
            keep=True,
            paint=paint_shaft(hue, "#9f795f", CREAM),
        )
        ridge(
            "Supraorbital shelf",
            [
                (0.022, -0.516, 2.811),
                (0.069, -0.529, 2.878),
                (0.155, -0.514, 2.913),
                (0.271, -0.459, 2.939),
                (0.378, -0.355, 2.975),
                (0.399, -0.245, 2.933),
            ],
            [0.009, 0.042, 0.055, 0.042, 0.039, 0.012],
            "#fae7c4",
            0.88,
        )
        ridge(
            "Arch of the cheek",
            [
                (0.064, -0.506, 2.698),
                (0.134, -0.505, 2.624),
                (0.267, -0.466, 2.624),
                (0.361, -0.392, 2.673),
                (0.399, -0.315, 2.764),
                (0.422, -0.231, 2.762),
            ],
            [0.005, 0.024, 0.047, 0.055, 0.041, 0.011],
            "#d9b78f",
        )
        ridge(
            "Zygomatic bridge",
            [
                (0.241, -0.442, 2.628),
                (0.371, -0.354, 2.635),
                (0.423, -0.201, 2.682),
                (0.411, -0.088, 2.706),
            ],
            [0.017, 0.052, 0.033, 0.006],
            "#cfa67f",
            0.68,
        )
        val = 0.056 if s > 0 else 0.061
        bead(
            "Pale lantern ember",
            at(0.17, -0.54, 2.765),
            (val, 0.023, val * 1.09),
            "#3bb7d9",
            head,
            m=wisp,
            n=13,
            k=8,
            keep=True,
        )
        bead(
            "Open stare",
            at(0.167, -0.56, 2.768),
            (0.041, 0.014, 0.048),
            "#aeffff",
            head,
            m=wisp,
            n=10,
            k=6,
            keep=True,
        )
        bead(
            "Watch light",
            at(0.162 - s * 0.012, -0.572, 2.784),
            (0.018, 0.005, 0.018),
            WHITE,
            head,
            m=wisp,
            n=8,
            k=4,
            keep=True,
        )
        nose = [at(0.004, -0.517, 2.72), at(0.061, -0.543, 2.609), at(0.015, -0.557, 2.622)]
        seal(
            "Split nasal cavity",
            nose,
            at(0.024, -0.567, 2.652),
            INK,
            head,
            m=cloth,
            depth=0.034,
            edge="#311f2c",
            keep=True,
        )
    # The lower arcade hinges at the condyles; vary the broken tooth heights
    # and the reflected color of the inner mouth independently of the brow.
    bead(
        "Mouth in shadow",
        (0, -0.343, 2.462),
        (0.268, 0.147, 0.122),
        "#211523",
        "jaw",
        m=cloth,
        n=18,
        k=9,
    )
    for s in SIDES:
        line(
            "Ramus behind teeth",
            [
                (s * 0.255, -0.122, 2.634),
                (s * 0.286, -0.203, 2.505),
                (s * 0.252, -0.338, 2.384),
                (s * 0.11, -0.445, 2.329),
                (0, -0.45, 2.318),
            ],
            [0.036, 0.054, 0.066, 0.052, 0.042],
            "#c9a57b",
            "jaw",
            m=bone,
            n=7,
        )
    for j in range(-3, 4):
        height = [0.082, 0.095, 0.089, 0.104, 0.078, 0.066, 0.079][j + 3]
        for top in (True, False):
            x = j * 0.068 + (0.005 if top else -0.004)
            y = -0.508 + 1.48 * x * x
            z = 2.518 + 0.039 * abs(j / 3) ** 2 if top else 2.344 + 0.035 * abs(j / 3) ** 2
            h = height if top else 0.065 - 0.008 * cos(j * 1.7)
            path = [
                (x, y + 0.042, z),
                (x * 0.995, y, z + (-0.036 if top else 0.017)),
                (x * 0.973, y - 0.006, z + (-h if top else h)),
            ]
            line(
                "Worn incisor" if abs(j) < 2 else "Chipped molar",
                path,
                [0.033, 0.034, 0.023 if j != 1 else 0.013],
                "#f1d9b1" if top else "#dabc90",
                head if top else "jaw",
                m=bone,
                d=0.83,
                n=6,
                k=4,
                keep=True,
            )
    line(
        "Jaw at the chin",
        [
            (-0.232, -0.364, 2.393),
            (-0.125, -0.463, 2.341),
            (0, -0.485, 2.334),
            (0.149, -0.459, 2.354),
            (0.229, -0.39, 2.411),
        ],
        [0.017, 0.048, 0.05, 0.043, 0.016],
        WARM,
        "jaw",
        m=bone,
        n=9,
        d=0.9,
    )
    line(
        "Old fracture above right eye",
        [
            (-0.32, -0.342, 3.103),
            (-0.244, -0.426, 3.065),
            (-0.266, -0.436, 3.012),
            (-0.22, -0.479, 2.949),
        ],
        [0.002, 0.01, 0.007, 0.002],
        "#815947",
        head,
        m=bone,
        n=5,
    )
    line(
        "Gilded repair",
        [(-0.273, -0.427, 3.043), (-0.25, -0.442, 3.025), (-0.225, -0.445, 3.025)],
        [0.005, 0.012, 0.004],
        PEARL,
        head,
        n=5,
    )


def diadem():
    # The keeper wears the remnants of a bell cage, not a second royal crown.
    # The three clappers sit at different pitches over the broken crossbar.
    def circ(t):
        a = t * TAU
        return (
            0.456 * sin(a) - 0.009,
            -0.074 - 0.424 * cos(a),
            3.054 - 0.038 * cos(a) - 0.044 * sin(a),
        )

    circuit("Iron circlet over the temple", circ, 0.031, GUNMETAL, "head", n=28)
    circuit(
        "Gilt foot of the belfry",
        lambda t: V(circ(t)) + V((0, 0, -0.026)),
        0.009,
        PEARL,
        "head",
        n=28,
    )
    for side in (-1, 0, 1):
        s = side or 1

        def pos(x, y, z):
            if side == 0:
                return (x - 0.022, y - 0.17, z + 0.105)
            return (side * x, y + 0.055, z + side * 0.028)

        if not side:
            path = [
                (-0.021, -0.496, 2.987),
                (-0.03, -0.486, 3.11),
                (-0.09, -0.402, 3.281),
                (-0.037, -0.253, 3.474),
                (0.035, -0.175, 3.53),
            ]
        else:
            path = [
                pos(0.286, -0.429, 2.992),
                pos(0.336, -0.381, 3.094),
                pos(0.39, -0.294, 3.226),
                pos(0.424, -0.138, 3.311),
                pos(0.532, -0.093, 3.36),
            ]
        line(
            "Crenellated spike",
            path,
            [0.039, 0.104, 0.086, 0.042, 0.001],
            LACQUER,
            "head",
            d=0.67,
            n=7,
            k=9,
            paint=paint_shaft(LACQUER, INK, "#b493ba", 0.2 * s),
        )
        line(
            "Gold chisel cut",
            [(x, y - d, z) for (x, y, z), d in zip(path, (0.019, 0.069, 0.061, 0.03, 0.002))],
            [0.007, 0.016, 0.011, 0.007, 0.002],
            PEARL,
            "head",
            n=5,
        )
        if not side:
            diamond("Amber boss", (-0.024, -0.49, 3.102), 0.091, 0.152, 0.038, BRASS, "head")
            diamond(
                "Key in the forehead",
                (-0.024, -0.527, 3.102),
                0.043,
                0.083,
                0.02,
                FLAME,
                "head",
                m=wisp,
            )
        else:
            # Long torn ear-ribbons hanging behind the zygoma.
            line(
                "Trailing court veil",
                [
                    (s * 0.421, -0.122, 3.019),
                    (s * 0.42, -0.029, 2.821),
                    (s * 0.446, 0.024, 2.554),
                    (s * 0.364, 0.198, 2.224),
                    (s * 0.473, 0.313, 2.126),
                ],
                [0.063, 0.115, 0.109, 0.069, 0.006],
                MOURNING,
                "head",
                m=cloth,
                n=9,
                k=13,
                d=0.45,
                paint=paint_shaft("#573558", MIDNIGHT, "#87517a"),
            )
            diamond(
                "Temple bolt",
                (s * 0.425, -0.187, 2.91),
                0.051,
                0.115,
                0.036,
                BRASS,
                "head",
                lean=0.023 * s,
            )
            line(
                "Weighted temple drop",
                [
                    (s * 0.431, -0.174, 2.901),
                    (s * 0.465, -0.161, 2.774),
                    (s * 0.476, -0.174, 2.625),
                ],
                [0.009, 0.011, 0.008],
                PEARL,
                "head",
                n=5,
            )
            diamond(
                "Hammered pendant",
                (s * 0.476, -0.176, 2.608),
                0.032,
                0.065,
                0.021,
                PEARL,
                "head",
                lean=0.01 * s,
            )


def ribs():
    # Broad at the true ribs, pinched in at the floating ends. The front
    # surface is open at the sides, showing the cold void under the sternum.
    chest = "chest"
    body = [
        (1.144, 0, 0.047, 0.28, 0.205),
        (1.326, 0, 0.037, 0.31, 0.247),
        (1.54, 0, 0.028, 0.419, 0.278),
        (1.89, 0, 0.046, 0.48, 0.316),
        (2.087, 0, 0.064, 0.49, 0.296),
        (2.18, 0, 0.056, 0.29, 0.176),
        (2.219, 0, 0.056, 0.194, 0.151),
    ]

    def tissue(x, y, z, a, t):
        tuck = 0.037 * sin(a * 8.2 + t * 4) * smooth(1.3 - t)
        return x * (1 + tuck), y * (1 + tuck), z

    shell(
        "Vest of empty linen",
        body,
        "#251b2c",
        lambda p, t: sk.mixbone("hip", "chest", (p[2] - 1.28) / 0.44),
        m=cloth,
        n=24,
        k=12,
        sculpt=tissue,
        paint=lambda p, a, t, g: mix(
            "#110f23", "#47253f", clamp(0.11 + 0.37 * t + 0.09 * sin(3 * a) - 0.23 * g)
        ),
    )
    line(
        "Neck vertebrae",
        [(0, 0.064, 2.1), (0, 0.04, 2.245), (-0.01, -0.03, 2.38), (0, -0.104, 2.56)],
        [0.15, 0.107, 0.117, 0.174],
        "#937556",
        chest,
        m=bone,
        n=11,
        k=8,
    )
    for j in range(5):
        z = (2.04, 1.94, 1.827, 1.691, 1.57)[j]
        width = (0.342, 0.417, 0.469, 0.44, 0.388)[j]
        drop = (0.104, 0.131, 0.145, 0.129, 0.114)[j]
        for s in SIDES:

            def c(x, y, h):
                return (s * x * width, y, z + h + 0.008 * s - 0.004 * j * s)

            ends = [
                c(0.068, -0.368, -0.079 + j * 0.012),
                c(0.303, -0.397, -0.021),
                c(0.616, -0.357, 0.027 - 0.009 * j),
                c(0.941, -0.229, 0.027 - 0.061 * j * 0.36),
                c(1.04, -0.059, 0.024 - 0.051 * j * 0.46),
                c(0.939, 0.157, -drop + 0.108),
                c(0.494, 0.247, -drop + 0.127),
            ]
            if j == 4:
                ends[0] = c(0.30, -0.339, -0.107)
                ends[1] = c(0.55, -0.356, -0.087)
                ends[2] = c(0.739, -0.317, -0.055)
            if j == 3 and s == -1:
                ends = ends[1:]
                ends[0] = c(0.515, -0.355, -0.014)
            line(
                "Intercostal arch " + str(j),
                ends,
                [0.012, 0.038, 0.046 - 0.002 * j, 0.051 - 0.003 * j, 0.041, 0.031, 0.012],
                WARM,
                chest,
                m=bone,
                n=8,
                k=12,
                d=0.69,
                rough=0.052,
                paint=paint_shaft("#e6c09e", "#604043", "#fff1c7", 0.172 * j),
            )
            if j in (1, 4):
                cut = ends[1:4]
                line(
                    "Old rib check",
                    [(x, y - 0.031, z + 0.008) for x, y, z in cut],
                    [0.002, 0.007, 0.002],
                    MARROW,
                    chest,
                    m=bone,
                    n=5,
                    k=4,
                )
    for s in SIDES:
        line(
            "Curved clavicle",
            [
                (s * 0.028, -0.327, 2.094),
                (s * 0.118, -0.347, 2.171),
                (s * 0.278, -0.268, 2.162),
                (s * 0.465, -0.113, 2.147),
                (s * 0.57, 0.005, 2.094),
            ],
            [0.038, 0.052, 0.045, 0.064, 0.037],
            WARM,
            chest,
            m=bone,
            n=8,
            k=9,
            paint=paint_shaft(WARM, MARROW, CREAM),
        )
    line(
        "Split breast bone",
        [
            (0, -0.322, 2.118),
            (0, -0.369, 2.055),
            (-0.004, -0.381, 1.925),
            (0.004, -0.372, 1.746),
            (0, -0.331, 1.60),
        ],
        [0.114, 0.107, 0.064, 0.054, 0.017],
        WARM,
        chest,
        m=bone,
        n=8,
        k=10,
        d=0.43,
        paint=paint_shaft(WARM, "#ad7455", CREAM),
    )
    diamond("Choir relic setting", (0, -0.423, 1.906), 0.082, 0.141, 0.038, BRASS, chest)
    diamond("Memory of the choir", (0, -0.459, 1.906), 0.045, 0.09, 0.02, FLAME, chest, m=wisp)


def burial():
    # A hollow three-layer skirt, split and torn irregularly at the floor.
    # Weighted seams follow the W-shaped folds from the hip to their points.
    def surface(a, t, extra=0):
        z = 1.427 - 1.18 * t
        z += t**4 * (
            0.108 * sin(5 * a + 0.38) + 0.074 * sin(9 * a - 0.3) + 0.074 * gauss(abs(a), 0.08, 0.38)
        )
        spin = a + 0.147 * t + 0.076 * sin(3 * a + 0.45 * t)
        crease = (
            0.043 * sin(8 * spin + t) + 0.019 * cos(15 * spin - 0.1) + 0.014 * sin(6 * a + 4 * t)
        )
        radius = 0.315 + 0.115 * t + 0.144 * t * t + (0.34 + 0.78 * t) * crease + extra
        return (radius * sin(a) + 0.039 * t * t, -0.80 * radius * cos(a) + 0.027 + 0.199 * t * t, z)

    def skin(a, t):
        lateral = smooth(0.5 + 1.32 * sin(a))
        lower = smooth((t - 0.455) / 0.39)
        hip = 1 - smooth((t + 0.04) / 0.215)
        return {
            "hip": hip,
            "train": (1 - hip) * (1 - lower),
            "edgeL": lower * lateral,
            "edgeR": lower * (1 - lateral),
        }

    def tint(a, t):
        fold = sin(8 * (a + 0.147 * t + 0.076 * sin(3 * a + 0.45 * t)) + t)
        value = 0.37 + 0.29 * fold + 0.23 * t + 0.22 * cos(a + 0.47) - 0.085 * sin(2 * a + 7 * t)
        return mix("#151325", "#633762", clamp(value))

    def folds(u, t):
        return surface(TAU * u - pi, t)

    net(
        "Bell of windblown burial linen",
        44,
        13,
        folds,
        lambda u, t, p: tint(TAU * u - pi, t),
        lambda u, t, p: skin(TAU * u - pi, t),
        m=cloth,
    )
    # Each overlap curls around a weighted hem and returns under itself.
    for s in SIDES:

        def angle(w, t):
            return s * (0.064 + 1.11 * w + 0.084 * sin(t * 3.8 + s) + 0.21 * t * t)

        def wrap(u, t):
            w = (1 - cos(TAU * u)) * 0.5
            a = angle(w, t)
            f = t * (0.643 + 0.239 * sin(3 * w + 0.48) + 0.083 * w * s)
            return surface(a, f, 0.048 + 0.018 * sin(TAU * u) + 0.037 * sin(9 * w + 2 * t))

        def flap(u, t, p):
            w = (1 - cos(TAU * u)) * 0.5
            a = angle(w, t)
            value = 0.27 + 0.31 * sin(6 * w + 2 * t) + 0.16 * sin(14 * w - 3 * t) + 0.18 * t
            return mix("#221228", "#74355b", clamp(value))

        net(
            "Side lapel with mourning vent",
            18,
            12,
            wrap,
            flap,
            lambda u, t, p: skin(angle((1 - cos(TAU * u)) * 0.5, t), t * 0.86),
            m=cloth,
        )

        def edge(u, t):
            p = V(wrap(0.068, t))
            return p + V((s * 0.007 * cos(TAU * u), -0.008 + 0.007 * sin(TAU * u), 0))

        net(
            "Gilt arris along the overlap",
            5,
            12,
            edge,
            lambda u, t, p: grade(BRASS, 0.67 + 0.48 * sin(TAU * u)),
            lambda u, t, p: skin(angle(0.041, t), t * 0.86),
        )

    # A lining in the belly of the folds anchors the pale pointed tabard.
    def ribbon(u, t):
        a = 0.268 * cos(TAU * u) * (0.94 - 0.66 * smooth((t - 0.72) / 0.28)) + 0.064 * sin(
            3 * t + 0.2
        )
        x, y, z = surface(a, 0.737 * t, 0.06 + 0.017 * sin(TAU * u))
        return x, y - 0.043, z + 0.054 * cos(TAU * u) ** 2 * t**3

    net(
        "Silk of the last toll",
        16,
        14,
        ribbon,
        lambda u, t, p: mix(
            "#351930", "#ac5270", 0.43 + 0.39 * sin(TAU * u) + 0.11 * cos(4 * pi * t)
        ),
        lambda u, t, p: skin(p[0], t * 0.76),
        m=cloth,
    )
    for level, rad in [(1.379, 0.371), (1.283, 0.38)]:

        def band(t):
            return (
                rad * sin(TAU * t),
                -0.82 * rad * cos(TAU * t) + 0.024,
                level - 0.048 * sin(TAU * t),
            )

        circuit("Belt under the breast", band, 0.044, GUNMETAL, "hip")
        circuit(
            "Copper edge on the belt", lambda t: V(band(t)) + V((0, 0, 0.034)), 0.012, BRASS, "hip"
        )
    diamond("Old bell buckle", (0, -0.343, 1.34), 0.113, 0.141, 0.05, BRASS, "hip")
    diamond("Inset in the bell buckle", (0, -0.391, 1.34), 0.069, 0.09, 0.021, INK, "hip")

    # The embroidered seed of the old chapel bell, and a thread of bright
    # copper running down either edge. They flex with the silk substrate.
    for s in SIDES:

        def riser(u, t):
            p = V(ribbon(0.062 if s > 0 else 0.438, t))
            return p + V((0.007 * cos(TAU * u), -0.011 + 0.006 * sin(TAU * u), 0.002))

        net(
            "Gilt piping stitched to the silk",
            5,
            14,
            riser,
            lambda u, t, p: grade(PEARL, 0.69 + 0.32 * sin(TAU * u)),
            lambda u, t, p: skin(p[0], t * 0.76),
        )

        def embroider(u, t):
            f = 0.33 + 0.43 * t
            w = (0.18 if s > 0 else 0.32) + 0.07 * s * cos(2 * pi * t)
            p = V(ribbon(w, f))
            return p + V((0.009 * cos(TAU * u), -0.009 + 0.005 * sin(TAU * u), 0))

        net(
            "Copper swallowing the bell motif",
            5,
            9,
            embroider,
            lambda u, t, p: grade(BRASS, 0.76 + 0.22 * cos(TAU * u)),
            lambda u, t, p: skin(p[0], (0.33 + 0.43 * t) * 0.76),
        )
    # A tattered funeral train follows a longer radius than the robe. Bias
    # the two sides differently so that the notches turn over in the wind.
    for s in SIDES:

        def loose(u, t):
            w = (1 - cos(TAU * u)) * 0.5
            a = s * (1.027 + 1.136 * w + 0.13 * t)
            radius = 0.086 + 0.071 * t + 0.026 * sin(12 * w + 7 * t) + 0.013 * sin(TAU * u)
            dt = t * (
                0.887
                - 0.13 * s * w
                + 0.096 * sin(3 * pi * w + 0.22)
                - 0.189 * gauss(w, 0.52, 0.082)
            )
            p = V(surface(a, dt, radius))
            p.z += 0.057 * t * t + 0.105 * sin(5 * t + w * 2) * w
            p.y += 0.112 * t * t + 0.026 * w
            return p

        def cloth_paint(u, t, p):
            w = (1 - cos(TAU * u)) * 0.5
            return mix(
                "#241328",
                "#663980",
                clamp(0.31 + 0.31 * sin(11 * w + 6 * t) + 0.12 * sin(19 * w + 7 * t) + 0.21 * t),
            )

        net(
            "Ragged tail upon the hip",
            20,
            14,
            loose,
            cloth_paint,
            lambda u, t, p: skin(s * 1.58, t * 0.86),
            m=cloth,
        )


def arms():
    for s in SIDES:
        upper = ref("upper", s)
        hand = ref("hand", s)
        fore = ref("elbow", s)

        def xyz(x, y, z):
            return (x * s, y, z)

        def slender(label, pts, widths, bind, depth=1, n=7):
            return line(
                label,
                [xyz(*p) for p in pts],
                widths,
                WARM,
                bind,
                m=bone,
                d=depth,
                n=n,
                k=max(6, len(pts) * 2),
                paint=paint_shaft(WARM, "#7f5151", CREAM),
            )

        # Three-dimensional epiphyses: the ridge over the head of the humerus,
        # paired condyles and the gap between the ulna and radius stay legible.
        slender(
            "Humerus",
            [
                (0.567, 0.04, 2.157),
                (0.591, 0.011, 2.098),
                (0.662, -0.022, 1.974),
                (0.734, -0.019, 1.828),
                (0.808, -0.048, 1.708),
                (0.835, -0.071, 1.662),
            ],
            [0.084, 0.117, 0.074, 0.055, 0.071, 0.087],
            upper,
            0.88,
            8,
        )
        slender(
            "Insertion on the upper arm",
            [(0.645, -0.036, 2.007), (0.726, -0.073, 1.924), (0.773, -0.057, 1.824)],
            [0.006, 0.028, 0.002],
            upper,
            0.45,
        )
        bead(
            "Elbow joint",
            xyz(0.835, -0.069, 1.665),
            (0.102, 0.073, 0.083),
            "#d1a57b",
            fore,
            m=bone,
            n=10,
            k=7,
        )
        for side in (-1, 1):
            dz = 0.02 if s > 0 else -0.111
            lower = [
                (0.842 + side * 0.041, -0.079, 1.671),
                (0.858 + side * 0.052, -0.131, 1.615),
                (0.884 + side * 0.067, -0.217, 1.546 + 0.34 * dz),
                (0.908 + side * 0.054, -0.307, 1.462 + 0.8 * dz),
                (0.926 + side * 0.034, -0.387, 1.426 + dz),
            ]
            slender(
                "Radius" if side < 0 else "Ulna",
                lower,
                [0.042, 0.055, 0.038, 0.043, 0.048],
                fore,
                0.78,
            )

        # The half-shell is an old handbell turned upside down. A folded edge
        # wraps under the lip, so the shoulder casts a deep shadow on the shaft.
        def bell(a, t, plus=0):
            f = 0.82 + 0.18 * s
            width = 0.119 + 0.218 * sin(t * 1.67)
            width *= 1 + 0.08 * cos(6 * a)
            h = 0.358 * t + 0.075 * sin(a) * t
            return xyz(
                0.563 + 0.138 * t + width * cos(a),
                0.057 + width * 0.91 * sin(a),
                2.409
                + 0.024 * s
                - h
                - 0.105 * cos(a) * t
                + 0.039 * cos(3 * a + 0.24) * t * t
                + plus,
            )

        def plate(u, t):
            a = TAU * u
            outer = 1.11 * t if t < 0.9 else 1 - 0.038 * (t - 0.9) * 10
            x, y, z = bell(a, outer)
            if t > 0.9:
                x -= s * 0.034 * cos(a)
                y -= 0.034 * sin(a)
                z -= 0.018
            return (x, y, z)

        def metal(u, t, p):
            a = TAU * u
            light = 0.17 + 0.51 * sin(3 * a + 0.2) + 0.36 * (1 - t) + 0.07 * sin(17 * a)
            return mix("#211a32", "#7d6393", clamp(light))

        net("Lobed funeral bell shoulder", 22, 10, plate, metal, upper)
        for h, r in [(0.94, 0.019), (0.83, 0.008)]:
            circuit(
                "Hammered lip of the bell",
                lambda t: bell(TAU * t, h, 0.01),
                r,
                BRASS if h > 0.9 else PEARL,
                upper,
                n=26,
            )
        for a in (-1.84, -0.83, 0.16):
            line(
                "Raised flute on the casing",
                [bell(a, t, 0.004) for t in (0.06, 0.26, 0.5, 0.72, 0.92)],
                [0.003, 0.017, 0.021, 0.012, 0.005],
                BRASS,
                upper,
                n=5,
                k=7,
            )
        # Short ash spikes point away from the head and leave space for the jaw.
        line(
            "Cap of the old bell",
            [
                xyz(0.558, 0.072, 2.353),
                xyz(0.602, 0.098, 2.419),
                xyz(0.713, 0.16, 2.514),
                xyz(0.82, 0.16, 2.55),
            ],
            [0.119, 0.109, 0.051, 0.002],
            GUNMETAL,
            upper,
            n=8,
            k=7,
            paint=paint_shaft("#665274", "#211832", "#b593ac"),
        )
        bead(
            "Rivet on the shoulder",
            xyz(0.563, 0.052, 2.391),
            (0.134, 0.112, 0.032),
            BRASS,
            upper,
            m=steel,
            n=11,
            k=5,
        )
        # Two shaded winding bands over the distal ends of the forearm bones.
        dz = 0.03 if s > 0 else -0.104
        for i, (z, tone) in enumerate(((1.516, GUNMETAL), (1.476, BRASS))):
            t = i * 0.03
            line(
                "Wrapped armlet",
                [
                    xyz(0.897, -0.254 - t, z + 0.75 * dz),
                    xyz(0.909, -0.284 - t, z - 0.023 + 0.8 * dz),
                    xyz(0.916, -0.313 - t, z - 0.05 + 0.86 * dz),
                ],
                [0.134, 0.136, 0.123] if i == 0 else [0.131, 0.132, 0.127],
                tone,
                fore,
                n=12,
                k=4,
                d=0.75,
                normal=(0, -1, 0.3),
            )
        x = 0.925
        y = -0.422
        z = 1.41 if s > 0 else 1.28
        # Four arched metacarpals and flexed distal phalanges close around the
        # actual shaft. The hanging hand curls around the smaller bell handle.
        for i in range(4):
            f = i / 3
            t = (0.5 - f) * 0.147
            reach = (0.108 if s > 0 else 0.066) - 0.025 * abs(f - 0.36)
            path = [
                (x - 0.046, -0.339, z + 0.011 + t * 0.42),
                (x + 0.041, -0.362, z + t),
                (x + reach, -0.406, z + t + 0.009),
                (x + reach * 0.78, -0.497, z + t),
                (x + 0.006, -0.529, z + t - 0.006),
                (x - 0.03, -0.51, z + t - 0.019),
            ]
            slender(
                "Phalanges " + str(i),
                path,
                [0.029, 0.038, 0.03, 0.029, 0.025, 0.011],
                hand,
                0.82,
                n=6,
            )
            bead("Polished knuckle", xyz(*path[2]), (0.036, 0.034, 0.032), WARM, hand, n=7, k=4)
        slender(
            "Thumb around the grip",
            [
                (x - 0.035, -0.347, z + 0.049),
                (x - 0.085, -0.419, z + 0.083),
                (x - 0.08, -0.492, z + 0.024),
                (x - 0.029, -0.541, z + 0.002),
                (x + 0.019, -0.535, z + 0.012),
            ],
            [0.046, 0.043, 0.034, 0.031, 0.008],
            hand,
            n=7,
        )


def scythe():
    # A crooked hardwood snath, half-hafted in the middle so its natural bow
    # curves out behind the wrist and back over the head at the blade socket.
    relic = "relic"
    first = len(sk.PARTS)
    line(
        "Smoke-black crooked snath",
        [
            (0.982, -0.392, 0.126),
            (1.035, -0.403, 0.48),
            (0.949, -0.429, 0.923),
            (0.925, -0.422, 1.41),
            (0.976, -0.392, 1.935),
            (1.139, -0.288, 2.329),
            (1.17, -0.247, 2.695),
            (1.068, -0.298, 3.133),
        ],
        [0.068, 0.061, 0.065, 0.069, 0.076, 0.083, 0.061, 0.086],
        "#583b4b",
        relic,
        m=cloth,
        n=11,
        k=22,
        d=0.86,
        rough=0.14,
        paint=paint_shaft("#654253", "#21182d", "#a86649"),
    )
    line(
        "Gold in the grain",
        [
            (1.012, -0.465, 0.337),
            (1.031, -0.468, 0.631),
            (0.925, -0.48, 1.03),
            (0.948, -0.497, 1.623),
            (0.984, -0.455, 1.908),
            (1.132, -0.356, 2.347),
            (1.148, -0.311, 2.694),
            (1.065, -0.374, 3.079),
        ],
        [0.003, 0.015, 0.009, 0.012, 0.008, 0.013, 0.008, 0.002],
        BRASS,
        relic,
        n=4,
        k=20,
    )
    line(
        "Bronze counterweight",
        [(0.958, -0.38, 0.038), (0.975, -0.39, 0.132), (1.01, -0.4, 0.224), (1.028, -0.408, 0.336)],
        [0.004, 0.084, 0.086, 0.059],
        BRASS,
        relic,
        n=8,
        k=6,
    )
    for z, x, y in [
        (0.294, 1.02, -0.407),
        (1.162, 0.927, -0.423),
        (1.625, 0.941, -0.413),
        (2.581, 1.177, -0.255),
        (2.66, 1.165, -0.249),
        (2.954, 1.11, -0.274),
        (3.146, 1.06, -0.294),
    ]:
        line(
            "Reeded binding",
            [(x, y, z - 0.025), (x, y, z), (x, y, z + 0.024)],
            [0.079, 0.098, 0.078],
            PEARL if z > 2 else BRASS,
            relic,
            n=9,
            k=3,
            normal=(0, -1, 0),
        )
    for j in range(5):
        zz = 1.21 + 0.088 * j
        line(
            "Winding on the handle",
            [
                (0.946, -0.461, zz - 0.03),
                (0.876, -0.419, zz),
                (0.918, -0.353, zz + 0.015),
                (0.993, -0.421, zz + 0.03),
                (0.944, -0.484, zz + 0.052),
            ],
            [0.019] * 5,
            AUBERGINE,
            relic,
            m=cloth,
            n=5,
            k=7,
        )
    # The extraordinary long cutting edge curves over the crown and then
    # descends. A folded fuller and worn edge hold the blade at phone scale.
    knots = [
        (1.344, -0.298, 3.09),
        (1.112, -0.318, 3.178),
        (0.855, -0.348, 3.312),
        (0.58, -0.371, 3.516),
        (0.22, -0.393, 3.677),
        (-0.156, -0.388, 3.671),
        (-0.411, -0.337, 3.55),
        (-0.587, -0.264, 3.27),
    ]
    widths = [0.012, 0.124, 0.17, 0.147, 0.112, 0.089, 0.054, 0.002]
    offsets = [
        (-1, 0),
        (-0.77, -0.032),
        (-0.52, -0.042),
        (0.52, -0.062),
        (0.87, -0.046),
        (1, -0.024),
        (0.79, 0.038),
        (-0.64, 0.033),
    ]

    def cutting(u, t):
        path = [V(v) for v in knots]
        p = cat(path, t)
        d = (cat(path, t + 0.002) - cat(path, t - 0.002)).normalized()
        normal = V((d.z, 0, -d.x)).normalized()
        radial, depth = offsets[round(u * 8) % 8]
        return p + cat(widths, t) * radial * normal + V((0, depth * (1 - t**8), 0))

    def lit(u, t, p):
        colors = [
            "#fff4d7",
            "#aad8ec",
            "#516685",
            "#617d9a",
            "#9cb8bf",
            "#cba075",
            "#638196",
            "#6c8497",
        ]
        return grade(colors[round(u * 8) % 8], 0.67 + 0.21 * sin(17 * t) + 0.28 * t)

    net("Crooked moon scythe", 8, 23, cutting, lit, relic, smooth=False)
    line(
        "Ice along the sharpened edge",
        [cutting(0, t / 12) for t in range(13)],
        [0.003, 0.011, 0.012, 0.01, 0.008, 0.003],
        "#c9f5ff",
        relic,
        n=5,
        k=19,
        m=wisp,
    )
    line(
        "Blackglass foundry inlay",
        [cutting(0.483, t / 12) + V((0, -0.005, 0)) for t in range(13)],
        [0.008, 0.012, 0.015, 0.006, 0.003],
        BRASS,
        relic,
        n=5,
        k=18,
    )
    for f in (0.27, 0.33, 0.39, 0.45, 0.51):
        xyz = cutting(0.36, f) + V((0, -0.007, 0))
        diamond(
            "Extinguished tally", xyz, 0.018, 0.036, 0.008, "#92d5e7", relic, m=wisp, lean=0.013
        )
    diamond(
        "Bell wheel at the socket",
        (1.085, -0.382, 3.155),
        0.15,
        0.205,
        0.08,
        BRASS,
        relic,
        lean=-0.042,
    )
    diamond(
        "Surviving jewel",
        (1.084, -0.461, 3.154),
        0.068,
        0.125,
        0.051,
        FLAME,
        relic,
        m=wisp,
        lean=-0.021,
    )
    for i in (0, 1):
        line(
            "Windblown mourning knots",
            [
                (1.083, -0.283, 2.94),
                (1.277, -0.217, 2.901),
                (1.422 + 0.085 * i, -0.123, 2.79 + 0.109 * i),
                (1.457 + 0.134 * i, 0.063, 2.605 + 0.185 * i),
                (1.538 + 0.175 * i, 0.18, 2.547 + 0.231 * i),
            ],
            [0.037, 0.069, 0.064, 0.044, 0.001],
            "#873758",
            "pennant",
            n=7,
            k=10,
            m=cloth,
            d=0.28,
            normal=(0, -1, 0.11),
            paint=paint_shaft("#ac4565", "#381938", "#d48c79"),
        )

    # The blade clears the crest on both sides. Its tilted grip opposes the
    # lean of the spine, and the natural curve of the haft points at the foe.
    pivot = V((0.925, -0.422, 1.41))
    R = Euler((radians(-4), radians(14), radians(-6)), "XYZ").to_matrix()
    for o in sk.PARTS[first:]:
        for v in o.data.vertices:
            v.co = pivot + R @ (v.co - pivot)
        o.data.update()


def old_bell():
    # A smaller counterpart to the shoulder housings. A split in the bell
    # lets the cold tone of the lost choir through its bronze body.
    x = -0.916
    y = -0.464
    line(
        "Bell handle",
        [(x, y, 1.389), (x, y, 1.231), (x, y, 1.169), (x, y, 1.038)],
        [0.041, 0.026, 0.028, 0.038],
        BRASS,
        lambda p, t: sk.mixbone("handR", "bell", (1.25 - p[2]) / 0.109),
        n=8,
        k=5,
    )
    shell(
        "Toll of the last watcher",
        [
            (0.714, x, y, 0.174, 0.176),
            (0.736, x, y, 0.199, 0.183),
            (0.773, x, y, 0.176, 0.16),
            (0.886, x, y, 0.139, 0.137),
            (0.996, x, y, 0.126, 0.118),
            (1.069, x, y, 0.069, 0.068),
            (1.089, x, y, 0.022, 0.024),
        ],
        BRASS,
        "bell",
        n=16,
        k=10,
        paint=paint_shaft("#ba7f47", "#372036", "#ffd391"),
    )
    for z, r in ((0.748, 0.188), (0.79, 0.17), (0.99, 0.126)):
        circuit(
            "Low decorative ring",
            lambda t: (x + r * sin(TAU * t), y - r * cos(TAU * t), z),
            0.011,
            PEARL,
            "bell",
            n=17,
            k=5,
        )
    bead("Frozen clapper", (x, y, 0.696), (0.074, 0.074, 0.093), FLAME, "bell", m=wisp, n=10, k=7)
    line(
        "Hairline crack in the bell",
        [
            (x - 0.025, y - 0.127, 0.982),
            (x + 0.025, y - 0.143, 0.921),
            (x - 0.019, y - 0.16, 0.838),
            (x + 0.019, y - 0.184, 0.793),
            (x - 0.037, y - 0.197, 0.711),
        ],
        [0.001, 0.007, 0.008, 0.013, 0.015],
        "#9cffff",
        "bell",
        n=4,
        k=7,
        m=wisp,
    )


def pall():
    # Lavender silk stiffened with hidden reeds. A fanned black back and
    # drawn neckline outline the ivory chin against pale dungeon stone.
    def contour(a, t, layer=0):
        throat = cos(a)
        flare = 1.12 - 0.58 * max(0, throat)
        r = 0.32 + 0.174 * t + 0.015 * sin(9 * a - 3 * t) + 0.04 * sin(a * 0.6 + t * 3) + layer
        return (
            r * sin(a),
            0.077 - 0.86 * r * cos(a),
            2.059 + 0.61 * t * flare + 0.09 * sin(a) * t + 0.036 * cos(5 * a - 2 * t),
        )

    def raised(u, t):
        a = TAU * u
        h = 1.16 * t if t <= 0.86 else 1 - 0.046 * (t - 0.86) * 7.143
        return contour(a, h, 0.007 if t <= 0.86 else -0.017)

    net(
        "Stiffened mourning collar",
        30,
        9,
        raised,
        lambda u, t, p: mix(INK, "#764177", clamp(0.19 + 0.16 * sin(TAU * u * 7) + 0.56 * t)),
        "chest",
        m=cloth,
    )
    circuit(
        "Scalloped edge around the cowl",
        lambda t: contour(TAU * t, 0.975, 0.01),
        0.012,
        BRASS,
        "chest",
        n=32,
    )
    for s in SIDES:
        line(
            "Fold beneath the cheek",
            [
                (s * 0.142, -0.153, 2.229),
                (s * 0.297, -0.091, 2.251),
                (s * 0.387, 0.03, 2.332),
                (s * 0.457, 0.185, 2.516),
                (s * 0.392, 0.308, 2.588),
            ],
            [0.031, 0.074, 0.069, 0.049, 0.002],
            AUBERGINE,
            "chest",
            m=cloth,
            n=8,
            k=10,
            d=0.61,
        )

        # A fine oxidized chain carried diagonally over the ribs.
        def drape(t):
            return cat(
                [
                    V((s * 0.517, -0.294, 2.178)),
                    V((s * 0.397, -0.372, 1.985)),
                    V((s * 0.315, -0.403, 1.84)),
                    V((s * 0.141, -0.429, 1.784)),
                    V((0, -0.439, 1.824)),
                ],
                t,
            )

        line(
            "Sanctuary chain",
            [drape(i / 7) for i in range(8)],
            [0.008, 0.012, 0.009, 0.009],
            BRASS,
            "chest",
            k=13,
            n=5,
        )
        for i in range(5):
            bead(
                "Flat link of the sanctuary chain",
                drape(0.09 + i * 0.18),
                (0.019, 0.011, 0.021),
                PEARL,
                "chest",
                m=steel,
                k=4,
                n=6,
            )
    # Shoulder to girdle, open at center front. It hangs free to the back,
    # longer on the side opposite the bell and weighted along the outer edge.
    for s in SIDES:

        def return_fold(u, t):
            w = 0.5 - 0.5 * cos(TAU * u)
            x = 0.075 + w * (0.541 + 0.063 * t) + 0.061 * sin(pi * t)
            y = 0.201 + 0.203 * sin(pi * w) + 0.256 * t + 0.038 * sin(14 * w + 2 * t)
            z = (
                2.279
                - 1.697 * t
                + 0.126 * w
                + 0.142 * w * t * s
                - 0.183 * sin(2 * pi * w + 0.2) * t * t
            )
            return (s * x, y + 0.016 * sin(TAU * u), z)

        def weight(u, t, p):
            hold = smooth((t - 0.15) / 0.35)
            tail = smooth((t - 0.55) / 0.35)
            return {"chest": 1 - hold, ref("veil", s): hold * (1 - tail), ref("edge", s): tail}

        net(
            "Split burial stole",
            22,
            15,
            return_fold,
            lambda u, t, p: mix(
                "#24152c",
                "#643d71",
                clamp(0.38 + 0.27 * sin(7 - 7 * cos(TAU * u) + 2 * t) + 0.18 * t),
            ),
            weight,
            m=cloth,
        )


def build():
    skull()
    diadem()
    ribs()
    burial()
    arms()
    scythe()
    old_bell()
    pall()
