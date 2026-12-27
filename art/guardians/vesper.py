"""The Spectral Knight. A last watch beneath the fallen morning star."""

from reliquary import *

BLUE = "#415477"
INDIGO = "#323152"
COBALT = "#303760"
PLUM = "#62456b"
BRIGHT = "#bbdce8"
EDGE = "#90afc6"
APERTURE = "#0c0e1b"


def helm():
    head = "head"
    sections = [
        (2.395, 0, -0.229, 0.213, 0.155),
        (2.507, 0, -0.17, 0.264, 0.235),
        (2.674, 0, -0.097, 0.394, 0.328),
        (2.872, 0, -0.061, 0.416, 0.386),
        (3.047, 0.012, -0.037, 0.378, 0.338),
        (3.183, 0.012, 0.018, 0.257, 0.227),
        (3.234, 0.006, 0.033, 0.106, 0.089),
        (3.248, 0.001, 0.038, 0.021, 0.019),
    ]

    def crest(x, y, z, a, t):
        axial = gauss(x, 0, 0.047)
        flare = gauss(z, 2.693, 0.034)
        return (
            x - 0.028 * x * axial,
            y - 0.021 * axial - 0.064 * flare * max(0, -sin(a)),
            z + 0.009 * cos(4 * a),
        )

    def shade(p, a, t, g):
        return mix(
            "#0f1529", "#6676a8", clamp(0.05 + 0.61 * t + 0.2 * sin(6 * a + t * 0.4) - 0.25 * g)
        )

    shell(
        "Indigo sallet of the night watch",
        sections,
        COBALT,
        head,
        n=36,
        k=24,
        rough=0.037,
        sculpt=crest,
        paint=shade,
    )

    # The front of the sallet rises to a peak. Its rim follows the shallow
    # sweep of the eye slit, then runs toward the hinge at the temple.
    def sweep(u, t):
        w = 2 * t - 1
        a = TAU * u
        h = 0.5 - 0.5 * cos(a)
        x = w * (0.444 - 0.106 * h)
        y = -0.524 + 0.211 * w * w + 0.164 * h + 0.025 * sin(a)
        z = 2.853 + 0.114 * abs(w) + 0.233 * h - 0.051 * w * w * h
        return (x, y, z)

    def stone(u, t, p):
        w = 2 * t - 1
        light = 0.29 + 0.53 * abs(w) - 0.21 * cos(2 * pi * u) + 0.16 * cos(w * 7)
        return mix("#151b38", "#6986aa", clamp(light))

    net("Lifted ridge over eyes", 12, 22, sweep, stone, head)
    line(
        "Silver lower arris",
        [sweep(0.052, i / 10) for i in range(11)],
        [0.002, 0.012, 0.016, 0.014, 0.018, 0.009, 0.002],
        BRIGHT,
        head,
        n=5,
        k=18,
        d=0.77,
    )
    for s in SIDES:

        def at(x, y, z):
            return (x * s, y, z)

        def visor(name, width, bottom, top, hue, m, depth, offset=0):
            def face(u, t):
                x = 0.015 + width * t
                z0 = cat(bottom, t)
                z1 = cat(top, t)
                h = (1 - cos(TAU * u)) * 0.5
                z = z0 + (z1 - z0) * h
                y = -0.505 + 0.166 * t * t + 0.027 * sin(TAU * u) + offset
                return at(x, y, z)

            def enamel(u, t, p):
                return grade(hue, 0.62 + 0.49 * sin(TAU * u) ** 2 + 0.29 * gauss(t, 0.48, 0.19))

            net(name, 10, 12, face, enamel, head, m=m, keep=True)

        visor(
            "Void under the visor",
            0.394,
            [2.576, 2.59, 2.622, 2.718],
            [2.862, 2.92, 2.959, 2.894],
            APERTURE,
            cloth,
            0.021,
            0.008,
        )
        visor(
            "Azure eyelight",
            0.307,
            [2.698, 2.689, 2.721, 2.813],
            [2.723, 2.768, 2.814, 2.837],
            "#48d2ef",
            wisp,
            0.012,
            -0.029,
        )
        visor(
            "Frozen slit",
            0.238,
            [2.708, 2.699, 2.717, 2.766],
            [2.721, 2.75, 2.785, 2.772],
            WHITE,
            wisp,
            0.008,
            -0.055,
        )
        # The cheek fins and flared rear edge are linked by a single hinge.
        ring = [
            (0.337, -0.304, 2.952),
            (0.479, -0.156, 2.971),
            (0.502, 0.038, 2.853),
            (0.451, 0.119, 2.585),
            (0.416, 0.13, 2.362),
            (0.314, -0.226, 2.469),
            (0.273, -0.428, 2.664),
            (0.372, -0.381, 2.772),
        ]
        seal(
            "Articulated cheek wing",
            [at(*p) for p in ring],
            at(0.409, -0.323, 2.708),
            BLUE,
            head,
            m=steel,
            depth=0.092,
            edge=GUNMETAL,
        )
        line(
            "Jaw hinge rail",
            [
                at(*p)
                for p in [
                    (0.341, -0.364, 2.924),
                    (0.382, -0.398, 2.785),
                    (0.302, -0.436, 2.651),
                    (0.353, -0.267, 2.468),
                    (0.406, -0.023, 2.37),
                ]
            ],
            [0.009, 0.026, 0.019, 0.021, 0.003],
            EDGE,
            head,
            n=6,
            k=10,
        )
        bead(
            "Star keeper pin",
            at(0.426, -0.253, 2.844),
            (0.061, 0.055, 0.061),
            BRASS,
            head,
            m=steel,
            n=10,
            k=6,
        )
        line(
            "Wind on the temple",
            [
                at(*p)
                for p in [
                    (0.309, -0.306, 2.859),
                    (0.412, -0.263, 2.997),
                    (0.493, -0.138, 3.098),
                    (0.579, 0.023, 3.241),
                    (0.692, 0.215, 3.292),
                ]
            ],
            [0.048, 0.111, 0.084, 0.042, 0.002],
            PLUM,
            head,
            n=7,
            k=9,
            d=0.51,
            paint=paint_shaft("#695381", "#221832", "#bc99b4"),
        )
        line(
            "Crest chased in silver",
            [
                at(*p)
                for p in [
                    (0.373, -0.304, 2.956),
                    (0.462, -0.223, 3.078),
                    (0.567, -0.036, 3.217),
                    (0.669, 0.183, 3.28),
                ]
            ],
            [0.004, 0.019, 0.012, 0.001],
            PEARL,
            head,
            n=5,
            k=7,
        )
        line(
            "Rear sweep of the star",
            [
                at(*p)
                for p in [
                    (0.161, -0.27, 3.037),
                    (0.204, -0.219, 3.154),
                    (0.214, -0.112, 3.315),
                    (0.277, 0.021, 3.421),
                ]
            ],
            [0.069, 0.091, 0.041, 0.002],
            COBALT,
            head,
            n=7,
            k=7,
            d=0.83,
            paint=paint_shaft("#637b9e", GUNMETAL, BRIGHT),
        )
    # A raptor nasal bar bisects the long black slit. The upper and lower
    # jaws of a dead sentry are still visible below the metalwork.
    seal(
        "Beaked nasal bar",
        [
            (0, -0.542, 3.171),
            (-0.108, -0.515, 2.907),
            (-0.044, -0.548, 2.744),
            (0, -0.569, 2.612),
            (0.044, -0.548, 2.744),
            (0.108, -0.515, 2.907),
        ],
        (0, -0.642, 2.878),
        EDGE,
        head,
        m=steel,
        depth=0.093,
        edge=BLUE,
        keep=True,
    )
    diamond("Star on the visor", (0, -0.54, 3.045), 0.095, 0.138, 0.064, PEARL, head)
    diamond(
        "Flame of the fallen star",
        (0, -0.602, 3.044),
        0.041,
        0.079,
        0.036,
        "#b5fbff",
        head,
        m=wisp,
        keep=True,
    )
    line(
        "Leading point of the star",
        [
            (0, -0.458, 2.982),
            (0.002, -0.412, 3.138),
            (0.011, -0.315, 3.257),
            (-0.006, -0.132, 3.431),
            (-0.035, 0.04, 3.533),
        ],
        [0.063, 0.112, 0.087, 0.042, 0.002],
        BLUE,
        head,
        n=8,
        k=11,
        d=0.58,
        paint=paint_shaft("#859ab9", "#242246", "#efe6bc"),
    )
    line(
        "Sword cut on the visor",
        [
            (0.023, -0.465, 3.112),
            (0.034, -0.39, 3.246),
            (0.019, -0.22, 3.369),
            (-0.029, 0.029, 3.521),
        ],
        [0.009, 0.017, 0.011, 0.002],
        BRIGHT,
        head,
        n=5,
        k=7,
    )
    # A narrow forked cut across the plate, washed with old silver.
    line(
        "Ancient gouge on the nasal bar",
        [
            (0.004, -0.622, 2.913),
            (0.021, -0.616, 2.888),
            (0.025, -0.596, 2.849),
            (0.041, -0.574, 2.826),
        ],
        [0.002, 0.006, 0.005, 0.001],
        INDIGO,
        head,
        n=4,
        k=5,
    )
    line(
        "Crushed arris on the diadem",
        [
            (-0.198, -0.424, 3.048),
            (-0.236, -0.428, 3.018),
            (-0.271, -0.427, 3.017),
            (-0.311, -0.419, 2.978),
        ],
        [0.003, 0.009, 0.006, 0.002],
        BRIGHT,
        head,
        n=4,
        k=4,
    )
    line(
        "Ivory maxilla",
        [
            (-0.29, -0.346, 2.643),
            (-0.172, -0.466, 2.609),
            (0, -0.51, 2.593),
            (0.18, -0.466, 2.612),
            (0.29, -0.346, 2.643),
        ],
        [0.034, 0.052, 0.049, 0.052, 0.034],
        WARM,
        head,
        m=bone,
        n=8,
        k=12,
        d=0.69,
    )
    bead(
        "Mouth of the night watch",
        (0, -0.339, 2.486),
        (0.292, 0.161, 0.111),
        INK,
        "jaw",
        m=cloth,
        n=17,
        k=8,
    )
    for j in range(-3, 4):
        top = 2.579 + 0.047 * (j / 3) ** 2
        x = j * 0.073
        y = -0.529 + 1.34 * x * x
        for h in (1, -1):
            z = top if h > 0 else 2.384 + 0.051 * (j / 3) ** 2
            line(
                "Ivory teeth under visor",
                [
                    (x, y + 0.019, z),
                    (x + 0.002, y, z - 0.026 * h),
                    (x * 0.986, y - 0.002, z - (0.081 + 0.009 * cos(j * 4.2)) * h),
                ],
                [0.034, 0.036, 0.024],
                WARM if h > 0 else "#caa883",
                "head" if h > 0 else "jaw",
                m=bone,
                n=6,
                k=4,
                d=0.68,
                keep=True,
            )
    line(
        "Mandible below visor",
        [
            (-0.282, -0.237, 2.565),
            (-0.24, -0.39, 2.405),
            (-0.12, -0.491, 2.358),
            (0, -0.516, 2.336),
            (0.12, -0.491, 2.358),
            (0.24, -0.39, 2.405),
            (0.282, -0.237, 2.565),
        ],
        [0.046, 0.065, 0.053, 0.044, 0.053, 0.065, 0.046],
        "#d6b388",
        "jaw",
        m=bone,
        n=8,
        k=12,
    )


def cuirass():
    chest = "chest"

    def bind(p, t):
        return sk.mixbone("hip", "chest", (p[2] - 1.31) / 0.47)

    shell(
        "Quilt beneath the breastplate",
        [
            (1.094, 0, 0.047, 0.298, 0.227),
            (1.378, 0, 0.023, 0.365, 0.256),
            (1.553, 0, 0.041, 0.348, 0.208),
            (1.906, 0, 0.077, 0.513, 0.283),
            (2.105, 0, 0.056, 0.529, 0.254),
            (2.173, 0, 0.048, 0.382, 0.181),
        ],
        INDIGO,
        bind,
        m=cloth,
        n=24,
        k=14,
        paint=paint_shaft("#3b3453", "#151526", "#594362"),
    )
    shell(
        "Neck guard in shadow",
        [
            (2.062, 0, 0.042, 0.325, 0.205),
            (2.207, 0, -0.015, 0.219, 0.166),
            (2.313, 0, -0.074, 0.207, 0.181),
            (2.501, 0, -0.132, 0.188, 0.141),
        ],
        MIDNIGHT,
        chest,
        m=cloth,
        n=18,
        k=8,
    )
    for j in range(3):
        z = 1.288 + 0.111 * j

        def cut(x, y, height, a, t):
            point = cos(a + pi * 0.5)
            return (
                x,
                y,
                height
                + 0.084 * (1 - abs(point)) * t
                - 0.075 * max(0, point) ** 4
                - 0.019 * sin(a + 0.8),
            )

        width = 0.347 + 0.021 * j
        shell(
            "Gorget of the abdomen",
            [
                (z, 0, 0.035, width - 0.026, 0.269),
                (z + 0.02, 0, 0.035, width, 0.299),
                (z + 0.109, 0, 0.037, width + 0.014, 0.327),
                (z + 0.176, 0, 0.039, width, 0.304),
            ],
            BLUE,
            bind,
            n=20,
            k=6,
            sculpt=cut,
            paint=lambda p, a, t, g: mix(
                "#171732",
                "#58507d",
                clamp(0.05 + 0.47 * t + 0.24 * sin(3 * a + 0.23) + 0.16 * cos(a + 0.75)),
            ),
        )
    # The main breastplate sweeps out from the waist into two crested wings
    # over the pectorals. A recessed central well holds a faceted blue heart.
    body = [
        (1.575, 0, 0.028, 0.343, 0.266),
        (1.691, 0, 0.033, 0.424, 0.344),
        (1.839, 0, 0.036, 0.491, 0.391),
        (1.982, 0, 0.041, 0.532, 0.413),
        (2.104, 0, 0.055, 0.5, 0.335),
        (2.176, 0, 0.049, 0.326, 0.247),
        (2.258, 0, 0.047, 0.281, 0.242),
    ]

    def crown(x, y, z, a, t):
        front = max(0, -sin(a))
        x += 0.014 * gauss(z, 1.96, 0.14) * sin(4 * a)
        y -= front * 0.031 * gauss(x, 0, 0.047)
        y += 0.031 * gauss(x, 0, 0.103) * gauss(z, 1.91, 0.19)
        z -= 0.191 * front**5 * (1 - t) ** 4
        z += 0.018 * sin(2 * a - 0.27) * t
        return x, y, z

    def color(p, a, t, g):
        x, y, z = p
        gleam = (
            0.17
            + 0.47 * t
            + 0.19 * sin(5 * a + 3 * t)
            + 0.18 * gauss(abs(x), 0.317, 0.109)
            - 0.13 * g
        )
        shade = mix("#20213c", "#8394ab", clamp(gleam))
        return mix(shade, "#20203b", 0.73 * gauss(x, 0, 0.178) * gauss(z, 1.896, 0.31))

    shell(
        "Breastplate of the fallen star", body, BLUE, chest, n=36, k=19, sculpt=crown, paint=color
    )
    for s in SIDES:

        def at(x, y, z):
            return (x * s, y, z)

        # A high continuation of the star, lifted over the shoulder.
        wing = [
            (0.023, -0.39, 1.602),
            (0.111, -0.41, 1.863),
            (0.331, -0.312, 2.046),
            (0.496, -0.191, 2.114),
            (0.458, -0.224, 1.907),
            (0.296, -0.317, 1.791),
        ]
        seal(
            "Pectoral wing",
            [at(*p) for p in wing],
            at(0.217, -0.429, 1.881),
            BLUE,
            chest,
            edge=DENIM,
            depth=0.046,
        )
        line(
            "Broken star inlay",
            [
                at(*p)
                for p in [
                    (0.036, -0.395, 1.606),
                    (0.127, -0.432, 1.837),
                    (0.325, -0.347, 2.029),
                    (0.478, -0.228, 2.11),
                ]
            ],
            [0.012, 0.021, 0.027, 0.006],
            BRIGHT,
            chest,
            k=9,
            n=6,
            d=0.48,
        )
        line(
            "Second bright cut",
            [
                at(*p)
                for p in [
                    (0.138, -0.407, 1.681),
                    (0.247, -0.397, 1.786),
                    (0.393, -0.302, 1.871),
                    (0.464, -0.226, 1.961),
                ]
            ],
            [0.003, 0.012, 0.019, 0.003],
            BRASS,
            chest,
            k=8,
            n=6,
            d=0.48,
        )
        line(
            "Armored clavicle",
            [
                at(*p)
                for p in [
                    (0.041, -0.343, 2.07),
                    (0.198, -0.316, 2.112),
                    (0.376, -0.228, 2.159),
                    (0.517, -0.106, 2.182),
                ]
            ],
            [0.026, 0.065, 0.069, 0.017],
            INDIGO,
            chest,
            m=steel,
            k=8,
            n=7,
            d=0.6,
            paint=paint_shaft(BLUE, INDIGO, BRIGHT),
        )
        for j in range(2):
            z = 1.421 + j * 0.111
            line(
                "Abdominal notch",
                [
                    at(*p)
                    for p in [
                        (0.032, -0.302, z - 0.061),
                        (0.141, -0.275, z - 0.046),
                        (0.263, -0.214, z - 0.017),
                        (0.348, -0.127, z + 0.012),
                    ]
                ],
                [0.002, 0.011, 0.014, 0.002],
                EDGE,
                chest,
                k=7,
                n=5,
            )
    # Facets rise above a deeply set bronze recess to cast a readable dark rim.
    diamond("Cradle in the cuirass", (0, -0.382, 1.907), 0.203, 0.345, 0.121, INK, chest)
    diamond("Gilded star clasp", (0, -0.458, 1.907), 0.161, 0.303, 0.081, PEARL, chest)
    diamond("Glazed inset", (0, -0.49, 1.907), 0.134, 0.26, 0.061, APERTURE, chest)
    diamond(
        "Frozen crystal in the breast",
        (0, -0.53, 1.907),
        0.105,
        0.225,
        0.076,
        FLAME,
        "heart",
        m=wisp,
        keep=True,
    )
    line(
        "Bright edge in the heart",
        [(0, -0.538, 2.128), (0, -0.614, 1.935), (-0.003, -0.541, 1.696)],
        [0.002, 0.011, 0.001],
        WHITE,
        "heart",
        m=wisp,
        n=4,
        k=4,
        keep=True,
    )
    for i in range(2):
        circuit(
            "Standing collar",
            lambda t: (
                0.338 * sin(TAU * t),
                0.047 - 0.282 * cos(TAU * t),
                2.238 + 0.079 * i - 0.061 * cos(TAU * t),
            ),
            0.052 if not i else 0.026,
            INDIGO if not i else BRASS,
            chest,
            n=23,
            k=7,
        )
    circuit(
        "Sword belt over the fauld",
        lambda t: (
            0.386 * sin(TAU * t),
            0.055 - 0.305 * cos(TAU * t),
            1.289 - 0.048 * cos(TAU * t + 0.53),
        ),
        0.068,
        MOURNING,
        "hip",
        n=22,
        k=7,
        m=cloth,
    )
    diamond("Star on the girdle", (0, -0.321, 1.245), 0.132, 0.139, 0.065, BRASS, "hip")
    diamond("Star on the belt", (0, -0.382, 1.245), 0.08, 0.092, 0.043, BLUE, "hip")


def armor():
    for s in SIDES:
        upper = ref("upper", s)
        fore = ref("elbow", s)
        hand = ref("hand", s)

        def at(x, y, z):
            return (x * s, y, z)

        def rail(name, points, w, c, b=upper, **args):
            return line(name, [at(*p) for p in points], w, c, b, **args)

        rail(
            "Quilted sleeve",
            [
                (0.522, 0.061, 2.164),
                (0.595, 0.014, 2.036),
                (0.71, -0.023, 1.885),
                (0.823, -0.067, 1.651),
            ],
            [0.154, 0.174, 0.151, 0.119],
            MIDNIGHT,
            m=cloth,
            n=10,
            k=9,
        )
        rail(
            "Steel vambrace over the arm",
            [(0.763, -0.04, 1.851), (0.789, -0.04, 1.796), (0.824, -0.069, 1.733)],
            [0.159, 0.149, 0.101],
            BLUE,
            n=11,
            k=4,
            paint=paint_shaft(BLUE, INDIGO, BRIGHT),
        )
        # Engraved, blade-shaped pauldrons, the weapon arm cut away for rotation.
        for j in range(2):
            high = j == 1

            def edge(a, t):
                height = 0.218 if high else 0.243
                width = 0.301 if high else 0.274
                dx = width * (0.31 + 0.72 * sin(t * 1.52))
                x = 0.571 + 0.136 * t * cos(0.6) + cos(a) * dx
                y = 0.039 + sin(a) * dx * 1.086
                z = (
                    (2.37 if high else 2.209)
                    - t * height
                    - 0.061 * cos(a) * t
                    - 0.098 * gauss(sin(a), -1, 0.34) * t**2
                )
                z += 0.132 * max(0, cos(a)) ** 4 * t**3 + 0.038 * (s < 0) - 0.066 * (s > 0) * t
                return at(x, y, z)

            def plate(u, t):
                h = 1.12 * t if t <= 0.87 else 0.98 - 0.046 * (t - 0.87) * 7.69
                x, y, z = edge(TAU * u, h)
                if t > 0.87:
                    x -= s * 0.02 * cos(TAU * u)
                    y -= 0.02 * sin(TAU * u)
                    z -= 0.025
                return x, y, z

            def flutes(u, t, p):
                a = TAU * u
                value = (
                    0.75 - 0.49 * t + 0.27 * sin(5 * a - 0.21) + 0.21 * gauss(cos(a), 0.51, 0.21)
                )
                return mix("#1b1935", ("#7585ab" if high else "#615685"), clamp(value))

            net("Sweeping lame of the star", 20, 9, plate, flutes, upper)
            circuit(
                "Chased pauldron border",
                lambda t: edge(TAU * t, 0.972),
                0.015,
                EDGE if high else BRASS,
                upper,
                n=22,
            )
            if high:
                for a in (-0.36, -1.571, -2.416):
                    rail(
                        "Decorative fluting",
                        [
                            (s * x, y, z + 0.009)
                            for x, y, z in (edge(a, t) for t in (0, 0.28, 0.57, 0.83, 0.99))
                        ],
                        [0.002, 0.012, 0.023, 0.013, 0.002],
                        PEARL if a < -1 else BRIGHT,
                        k=7,
                        n=5,
                    )
        rail(
            "Dorsal point of the pauldron",
            [
                (0.565, 0.016, 2.241),
                (0.688, 0.035, 2.37),
                (0.812, 0.064, 2.452),
                (0.917, 0.149, 2.542 if s < 0 else 2.449),
            ],
            [0.064, 0.118, 0.047, 0.001],
            BLUE,
            k=8,
            n=8,
            d=0.6,
            paint=paint_shaft(BLUE, GUNMETAL, EDGE),
        )
        rail(
            "Temple of the pauldron",
            [(0.627, -0.101, 2.242), (0.733, -0.011, 2.366), (0.824, 0.026, 2.44)],
            [0.004, 0.017, 0.002],
            BRASS,
            k=6,
            n=5,
        )
        if s < 0:
            # Star-spiked shoulder on the free side, graduated like a broken orbit.
            for i in (0, 1):
                x = 0.663 + 0.126 * i
                rail(
                    "Descending shoulder tine",
                    [
                        (x, -0.034, 2.311 - i * 0.068),
                        (x + 0.109, -0.047, 2.363 - i * 0.097),
                        (x + 0.199, 0.013, 2.446 - i * 0.132),
                        (x + 0.243, 0.108, 2.487 - i * 0.167),
                    ],
                    [0.086, 0.057, 0.032, 0.001],
                    COBALT,
                    d=0.56,
                    k=7,
                    n=7,
                    paint=paint_shaft(PLUM, "#2d213d", "#b89db8"),
                )
        bead(
            "Recessed elbow pin",
            at(0.837, -0.066, 1.663),
            (0.14, 0.133, 0.144),
            GUNMETAL,
            fore,
            m=steel,
            n=11,
            k=7,
        )
        bead(
            "Coin at elbow",
            at(0.936, -0.121, 1.653),
            (0.041, 0.058, 0.063),
            BRASS,
            fore,
            m=steel,
            n=8,
            k=5,
        )
        delta = 0.021 if s > 0 else -0.107

        def gloved(f):
            return (0.842 + 0.082 * f, -0.079 - 0.312 * f, 1.666 - (0.254 - delta) * f)

        rail(
            "Flared bracer",
            [gloved(f) for f in (0.06, 0.18, 0.49, 0.83, 0.951)],
            [0.127, 0.174, 0.143, 0.107, 0.102],
            BLUE,
            fore,
            n=11,
            k=9,
            d=0.913,
            normal=(0, -1, 0.55),
            paint=paint_shaft("#516488", INDIGO, BRIGHT),
        )
        for z, r in ((0.214, 0.177), (0.83, 0.113)):
            rail(
                "Gauntlet ferrule",
                [gloved(f) for f in (z - 0.047, z, z + 0.04)],
                [r * 0.92, r, r * 0.88],
                BRASS,
                fore,
                n=10,
                k=3,
                d=0.93,
                normal=(0, -1, 0.55),
            )
        rail(
            "Ridge down bracer",
            [
                (x, y - 0.106 + f * 0.036, z + 0.098 - f * 0.041)
                for f in (0.036, 0.296, 0.541, 0.812)
                for x, y, z in [gloved(f)]
            ],
            [0.013, 0.048, 0.027, 0.002],
            EDGE,
            fore,
            k=6,
            n=5,
            d=0.36,
            normal=(0, -1, 0.4),
        )
        if s < 0:
            open_gauntlet()
            continue
        x = 0.925
        z = 1.41
        bead(
            "Joint of the gauntlet",
            at(x, -0.367, z),
            (0.111, 0.102, 0.121),
            MIDNIGHT,
            hand,
            m=cloth,
            n=11,
            k=7,
        )
        for i in range(4):
            t = (0.5 - i / 3) * 0.162
            pts = [
                (x - 0.021, -0.327, z + 0.37 * t),
                (x + 0.074, -0.37, z + t),
                (x + 0.111, -0.424, z + t - 0.008),
                (x + 0.084, -0.513, z + t),
                (x + 0.012, -0.547, z + t - 0.011),
                (x - 0.048, -0.521, z + t - 0.019),
            ]
            rail(
                "Knuckles over the haft",
                pts,
                [0.056, 0.051, 0.043, 0.041, 0.034, 0.014],
                DENIM,
                hand,
                k=8,
                n=6,
                d=0.757,
                paint=paint_shaft("#7b8da8", "#222033", "#cedbe2"),
            )
            bead(
                "Silver on a knuckle",
                at(*pts[2]),
                (0.038, 0.031, 0.03),
                BRIGHT,
                hand,
                m=steel,
                n=7,
                k=4,
            )
        rail(
            "Separated thumb",
            [
                (x - 0.026, -0.355, z + 0.064),
                (x - 0.11, -0.439, z + 0.077),
                (x - 0.084, -0.523, z + 0.023),
                (x - 0.02, -0.564, z + 0.013),
            ],
            [0.059, 0.049, 0.043, 0.019],
            EDGE,
            hand,
            n=7,
            k=7,
        )


def open_gauntlet():
    # This hand has no weapon. Its four finger roots turn the metal scales
    # inward in guard, then unfold one by one to reveal the votive mark.
    base = "handR"
    x = -0.925
    bead(
        "Base of the raised hand",
        (x, -0.426, 1.345),
        (0.116, 0.073, 0.131),
        MIDNIGHT,
        base,
        m=cloth,
        n=11,
        k=8,
    )
    shell(
        "Gauntlet at the palm",
        [
            (1.242, x, -0.415, 0.068, 0.054),
            (1.309, x, -0.43, 0.103, 0.067),
            (1.39, x, -0.439, 0.113, 0.058),
            (1.428, x, -0.44, 0.091, 0.055),
        ],
        BLUE,
        base,
        n=12,
        k=8,
        paint=paint_shaft(DENIM, INDIGO, BRIGHT),
    )
    diamond("Votive mark in the palm", (x, -0.514, 1.345), 0.066, 0.077, 0.026, BRASS, base)
    diamond("Unsealed votive flame", (x, -0.54, 1.345), 0.035, 0.051, 0.013, FLAME, base, m=wisp)
    for i in range(4):
        label = "digit" + str(i)
        q = i - 1.5
        a = x + 0.048 * q
        length = (0.119, 0.153, 0.177, 0.16)[i]

        def at(h, d):
            return (a + 0.026 * q * h, -0.44 - d, 1.408 + length * h)

        bead(
            "Knuckle on the open hand",
            at(0, 0),
            (0.032, 0.033, 0.036),
            GUNMETAL,
            label,
            m=steel,
            n=7,
            k=5,
        )
        line(
            "Tapered articulated phalanx",
            [at(0, 0), at(0.372, -0.007), at(0.617, 0.005), at(0.91, 0.031), at(1.0, 0.062)],
            [0.025, 0.028, 0.024, 0.021, 0.009],
            EDGE,
            label,
            n=7,
            k=8,
            d=0.78,
            paint=paint_shaft("#8398b1", "#252337", "#d4dedd"),
        )
        line(
            "Greave on the fingertip",
            [at(0.48, -0.003), at(0.57, 0.001), at(0.65, 0.004)],
            [0.025, 0.028, 0.024],
            BRASS,
            label,
            n=6,
            k=3,
            d=0.84,
        )
    line(
        "Thumb of the open hand",
        [
            (x + 0.065, -0.447, 1.292),
            (x + 0.107, -0.464, 1.339),
            (x + 0.158, -0.493, 1.36),
            (x + 0.173, -0.535, 1.406),
            (x + 0.163, -0.552, 1.426),
        ],
        [0.042, 0.043, 0.038, 0.028, 0.012],
        EDGE,
        base,
        n=7,
        k=8,
        d=0.96,
    )


def greaves():
    for s in SIDES:
        thigh = ref("thigh", s)
        shin = ref("knee", s)
        foot = ref("ankle", s)

        def at(x, y, z):
            return (x * s, y, z)

        def greave(name, pts, w, c, bind=shin, **opts):
            return line(name, [at(*p) for p in pts], w, c, bind, **opts)

        greave(
            "Fitted chausses",
            [
                (0.188, 0.046, 1.316),
                (0.26, 0.016, 1.149),
                (0.307, -0.043, 0.94),
                (0.352, -0.1, 0.71),
                (0.356, -0.076, 0.636),
            ],
            [0.189, 0.194, 0.154, 0.128, 0.101],
            INDIGO,
            thigh,
            n=13,
            k=11,
            m=cloth,
            paint=paint_shaft("#45365b", "#18152a", "#584369"),
        )
        # The bent, fluted tassets slope to the outside. Their top edges move
        # with the sash while their lower lips ride the thighs during a stride.
        for j in (0, 1):
            z0 = 1.116 + 0.148 * j

            def skirt(a, t, shrink=0):
                r = 0.218 + 0.032 * t - 0.012 * j - shrink
                x = 0.248 + 0.056 * t + (1 - j) * 0.036 + r * sin(a)
                y = 0.02 - 0.034 * t - (1 - j) * 0.038 - (r + 0.017) * cos(a)
                z = (
                    z0
                    - 0.182 * t
                    + 0.018 * sin(a + 0.23)
                    - 0.038 * cos(a - 0.53) * t
                    - 0.158 * max(0, sin(a + 0.48)) ** 4 * t
                )
                return at(x, y, z)

            def surface(u, t):
                h = 1.15 * t if t <= 0.87 else 1 - 0.05 * (t - 0.87) * 7.69
                return skirt(TAU * u, h, 0.032 if t > 0.87 else 0)

            def follow(u, t, p):
                return sk.mixbone("hip", thigh, (1.289 - p[2]) / 0.247)

            net(
                "Scalloped guard of the leg",
                18,
                9,
                surface,
                lambda u, t, p: mix(
                    "#1d1f38",
                    "#675b88",
                    clamp(0.58 + 0.26 * cos(12 * pi * u) + 0.16 * sin(TAU * u) - 0.47 * t),
                ),
                follow,
            )

            def lip(u, t):
                p = V(skirt(TAU * t, 0.963))
                return p + V(
                    (
                        s * 0.013 * sin(TAU * t) * cos(TAU * u),
                        -0.013 * cos(TAU * t) * cos(TAU * u),
                        0.013 * sin(TAU * u),
                    )
                )

            net(
                "Low flange of the leg guard",
                5,
                21,
                lip,
                lambda u, t, p: grade(BRASS, 0.81 + 0.25 * sin(TAU * u)),
                follow,
                ends=False,
            )
            # Chase the sloping line into the same parameterized plate, including
            # its articulated hinge. The two marks do not float off on stride.
            for inset in (0, 1):

                def graven(u, t):
                    a = -0.596 + 1.481 * t + 0.163 * inset
                    h = 0.879 - 0.467 * t - 0.175 * inset + 0.089 * sin(1.87 * pi * t)
                    p = V(skirt(a, h, -0.0036))
                    d = 0.009 * (0.2 + 0.8 * sin(pi * t))
                    return p + V(
                        (
                            s * d * sin(a) * cos(TAU * u),
                            -d * cos(a) * cos(TAU * u),
                            d * sin(TAU * u),
                        )
                    )

                net(
                    "Arc of the comet over the thigh",
                    5,
                    9,
                    graven,
                    lambda u, t, p: grade(BRASS if not inset else EDGE, 0.94 + 0.17 * cos(TAU * u)),
                    follow,
                )
        bead(
            "Knee in shadow",
            at(0.353, -0.104, 0.68),
            (0.143, 0.128, 0.136),
            INK,
            shin,
            m=cloth,
            n=12,
            k=7,
        )
        outline = [
            (0.341, -0.211, 0.877),
            (0.234, -0.172, 0.79),
            (0.217, -0.159, 0.674),
            (0.277, -0.198, 0.559),
            (0.359, -0.205, 0.515),
            (0.47, -0.145, 0.611),
            (0.51, -0.123, 0.758),
            (0.413, -0.181, 0.809),
        ]
        seal(
            "Patella of the watch",
            [at(*p) for p in outline],
            at(0.349, -0.332, 0.706),
            BRIGHT,
            shin,
            edge=INDIGO,
            depth=0.059,
        )
        greave(
            "Point of the knee",
            [(0.341, -0.209, 0.859), (0.349, -0.337, 0.711), (0.359, -0.21, 0.528)],
            [0.004, 0.021, 0.003],
            EDGE,
            shin,
            n=5,
            k=4,
            d=0.81,
        )
        greave(
            "Curved high sabaton",
            [
                (0.35, -0.092, 0.697),
                (0.352, -0.081, 0.566),
                (0.376, -0.023, 0.449),
                (0.413, 0.015, 0.261),
                (0.42, 0.018, 0.181),
            ],
            [0.117, 0.148, 0.153, 0.116, 0.098],
            INDIGO,
            n=13,
            k=10,
            d=0.99,
            paint=paint_shaft(BLUE, "#17162c", "#7285aa"),
        )
        guard = [
            (0.242, -0.152, 0.609),
            (0.357, -0.226, 0.647),
            (0.468, -0.147, 0.58),
            (0.523, -0.024, 0.43),
            (0.494, -0.059, 0.178),
            (0.411, -0.171, 0.118),
            (0.302, -0.134, 0.171),
            (0.269, -0.075, 0.361),
        ]
        seal(
            "Plate sweeping into the boot",
            [at(*p) for p in guard],
            at(0.386, -0.223, 0.402),
            DENIM,
            shin,
            edge=INDIGO,
            depth=0.051,
        )
        greave(
            "Line along the shin",
            [(0.355, -0.224, 0.603), (0.387, -0.225, 0.402), (0.412, -0.169, 0.173)],
            [0.021, 0.016, 0.003],
            BRIGHT,
            n=5,
            k=4,
        )

        # A blunt, upturned toe. The swept heel is separate from the insole.
        def shoe(x, y, z, a, t):
            return (x + s * (-y - 0.02) * 0.21, y, z + 0.041 * gauss(y, -0.433, 0.13) * t)

        floor = [
            (0.01, s * 0.416, -0.149, 0.159, 0.27),
            (0.031, s * 0.416, -0.15, 0.17, 0.282),
            (0.062, s * 0.414, -0.152, 0.169, 0.276),
            (0.077, s * 0.414, -0.146, 0.156, 0.266),
        ]
        shell("Flat steel outsole", floor, INK, foot, n=16, k=4, sculpt=shoe, rough=0.0)
        boot = [
            (0.058, s * 0.416, -0.146, 0.163, 0.271),
            (0.099, s * 0.416, -0.161, 0.172, 0.286),
            (0.137, s * 0.417, -0.141, 0.165, 0.237),
            (0.188, s * 0.418, -0.064, 0.144, 0.179),
            (0.229, s * 0.417, -0.007, 0.126, 0.115),
        ]
        shell(
            "Sliding fan of the foot",
            boot,
            DENIM,
            foot,
            n=18,
            k=7,
            sculpt=shoe,
            paint=paint_shaft(BLUE, "#1a1732", "#98adc1"),
        )
        for j in (0, 1):
            y = -0.283 + 0.119 * j
            z = 0.143 + 0.042 * j
            greave(
                "Articulated toe band",
                [
                    (0.315, y, 0.099),
                    (0.367, y - 0.041, z),
                    (0.449, y - 0.071, z + 0.024),
                    (0.515, y - 0.062, z + 0.018),
                    (0.576, y - 0.01, 0.088),
                ],
                [0.006, 0.015, 0.023, 0.017, 0.002],
                BRASS if j else EDGE,
                foot,
                n=5,
                k=7,
                d=0.56,
                normal=(0, -1, 0.15),
            )


def lance():
    name = "relic"

    # The ghost spear has a narrow dark core and a translucent-looking edge.
    # All color is carried on closed, opaque facets for mobile readability.
    def at(x, y, z):
        return (0.925 + x, -0.423 + y, z)

    def shaft(title, pts, w, c, m=steel, **kw):
        return line(title, [at(*p) for p in pts], w, c, name, m=m, **kw)

    shaft(
        "Vow of the watch",
        [
            (0, 0, 0.087),
            (0.006, 0, 0.529),
            (0, 0, 1.407),
            (0.004, 0, 2.126),
            (0, 0, 2.708),
            (0, 0, 3.079),
        ],
        [0.051, 0.052, 0.049, 0.044, 0.049, 0.059],
        INDIGO,
        n=10,
        k=14,
        paint=paint_shaft("#4a617b", "#18172d", "#99cdee"),
    )
    shaft(
        "Ferrule of ice",
        [(0, 0, 0.029), (0, 0, 0.196), (0, 0, 0.278), (0, 0, 0.396)],
        [0.003, 0.071, 0.061, 0.049],
        EDGE,
        n=7,
        k=5,
    )
    shaft(
        "Reflected witchfire",
        [(0, -0.053, 0.393), (0, -0.053, 1.066), (0, -0.048, 1.78), (0, -0.045, 2.688)],
        [0.003, 0.009, 0.007, 0.004],
        FLAME,
        m=wisp,
        k=6,
        n=4,
    )
    for j, (z, r) in enumerate(
        [(0.27, 0.079), (1.217, 0.069), (1.596, 0.066), (2.777, 0.085), (2.923, 0.115)]
    ):
        shaft(
            "Star etched socket",
            [(0, 0, z - 0.049), (0, 0, z), (0, 0, z + 0.041)],
            [r * 0.68, r, r * 0.84],
            BRASS if j % 2 else BRIGHT,
            n=8,
            k=4,
        )
    # The ridged spearhead is a single section of carved ice. Its leading
    # spine catches white, the sides pass through turquoise to deep indigo.
    steps = [(0, 0.033), (0.139, 0.15), (0.31, 0.183), (0.498, 0.132), (0.824, 0.038), (1, 0.001)]
    facets = [
        (-1, 0),
        (-0.79, -0.21),
        (-0.27, -0.58),
        (0, -0.69),
        (0.38, -0.44),
        (0.84, -0.17),
        (1, 0),
        (0.52, 0.28),
        (0, 0.41),
        (-0.52, 0.28),
    ]

    def form(u, t):
        width = sample([p[0] for p in steps], [p[1] for p in steps], t)
        side, depth = facets[round(u * 10) % 10]
        return at(width * side, width * depth, 2.959 + 1.18 * t)

    def crystal(u, t, p):
        hues = [
            "#cfffff",
            "#74cedf",
            "#1e90b3",
            "#d6ffff",
            "#c2ffff",
            "#6bb6e9",
            "#89daef",
            "#6ca4c2",
            "#528aaa",
            "#befbff",
        ]
        return grade(hues[round(u * 10) % 10], 0.43 + 0.5 * t + 0.13 * sin(5 * t))

    net("Glass spearhead", 10, 14, form, crystal, name, m=wisp, smooth=False, keep=True)
    for s in SIDES:
        shaft(
            "Wing of the spear",
            [
                (0, -0.023, 2.871),
                (0.089 * s, -0.034, 2.98),
                (0.174 * s, -0.017, 3.083),
                (0.225 * s, 0.017, 3.286),
                (0.248 * s, 0.074, 3.341),
            ],
            [0.041, 0.069, 0.048, 0.029, 0.003],
            EDGE,
            n=7,
            k=9,
            d=0.56,
            paint=paint_shaft(DENIM, COBALT, BRIGHT),
        )
        shaft(
            "Gilt channel on the spear",
            [
                (0.023 * s, -0.055, 2.91),
                (0.112 * s, -0.069, 3.015),
                (0.174 * s, -0.049, 3.091),
                (0.219 * s, 0.013, 3.258),
            ],
            [0.006, 0.011, 0.012, 0.003],
            PEARL,
            n=5,
            k=7,
        )
    diamond("Keeper of the lance", at(0, -0.085, 3.008), 0.094, 0.166, 0.063, BRASS, name)
    diamond(
        "Point within the point", at(0, -0.143, 3.016), 0.051, 0.093, 0.031, FLAME, name, m=wisp
    )
    for j in (0, 1):
        line(
            "Spectral tassel",
            [
                at(*p)
                for p in [
                    (0, 0.021, 2.839),
                    (0.148, 0.057, 2.782),
                    (0.296, 0.071, 2.694 - 0.084 * j),
                    (0.317, 0.144, 2.403 - 0.157 * j),
                    (0.448, 0.262, 2.324 - 0.127 * j),
                ]
            ],
            [0.041, 0.062, 0.057, 0.032, 0.003],
            AUBERGINE,
            "pennant",
            m=cloth,
            n=7,
            k=11,
            d=0.286,
            paint=paint_shaft("#7d3960" if j else "#497398", "#201b3b", "#9c9dd1"),
        )


def cloak():
    # Three staggered lengths of mourning velvet. Characters have distinct
    # resting silhouettes: a bell for the Keeper and a forked comet for the knight.
    for s in SIDES:

        def back(u, t):
            w = 0.5 - 0.5 * cos(TAU * u)
            U = 0.108 + 0.243 * t
            x = -0.026 + U * t + w * (0.565 + 0.174 * t) + 0.062 * sin(4 * t - 0.65) * t
            y = (
                0.274
                + 0.493 * t**1.5
                + 0.124 * (1 - w)
                + 0.054 * sin(13 * w + t * 4)
                + 0.024 * sin(TAU * u)
            )
            z = (
                2.211
                - 1.997 * t
                + 0.109 * w * t
                - 0.13 * s * t**2
                + 0.103 * sin(3 * pi * w) * t**3
                + 0.248 * gauss(w, 0.418, 0.075) * t**3
            )
            return (s * x, y, z)

        def velvet(u, t, p):
            w = 0.5 - 0.5 * cos(TAU * u)
            return mix(
                "#211832",
                "#743658",
                clamp(0.39 + 0.19 * t + 0.28 * sin(13 * w + t * 4) + 0.14 * sin(17 * w - t)),
            )

        def hang(u, t, p):
            f = smooth((t - 0.103) / 0.443)
            low = smooth((t - 0.54) / 0.363)
            return {"chest": 1 - f, ref("veil", s): f * (1 - low), ref("edge", s): low}

        net("Wing of the funeral comet", 26, 15, back, velvet, hang, m=cloth)

        def border(u, t):
            p = V(back(0.476, t))
            return p + V((0.011 * cos(TAU * u), 0.011 * sin(TAU * u) + 0.001, 0))

        net(
            "River of brass in the cloak",
            5,
            15,
            border,
            lambda u, t, p: grade(BRASS, 0.74 - 0.32 * sin(TAU * u)),
            hang,
        )

        # Repeat the tall diamond of the breastplate at the back in faded
        # thread, interrupted where the two ends of the hanging cloth diverge.
        def comet(u, t):
            v = 0.214 + 0.047 * cos(t * TAU)
            p = V(back(v, 0.29 + 0.484 * t))
            return p + V((0.009 * cos(TAU * u), 0.012 + 0.006 * sin(TAU * u), 0))

        net(
            "Broken orbit embroidered in the cape",
            5,
            19,
            comet,
            lambda u, t, p: grade(BRASS, 0.54 + 0.28 * sin(TAU * u)),
            lambda u, t, p: hang(u, 0.29 + 0.484 * t, p),
        )

        def front(u, t):
            w = 0.5 - 0.5 * cos(TAU * u)
            x = 0.024 + 0.119 * t * t + w * (0.157 - 0.054 * t)
            y = -0.325 - 0.079 * sin(5 * t + 0.22) + 0.016 * sin(TAU * u) + 0.033 * w
            z = 1.233 - (0.63 - 0.08 * s) * t + 0.149 * w * t**3 - 0.061 * sin(5 * w) * t**3
            return (s * x, y, z)

        def tabard(u, t, p):
            f = smooth((t - 0.18) / 0.73)
            return {"hip": 1 - f, ref("thigh", s): f}

        net(
            "Split banner at the saddle",
            14,
            13,
            front,
            lambda u, t, p: mix("#281930", "#813756", 0.48 + 0.24 * sin(TAU * u) + 0.19 * t),
            tabard,
            m=cloth,
        )

        def tip(u, t):
            p = V(front(0.426, t))
            return p + V((0.008 * cos(TAU * u), -0.014 + 0.005 * sin(TAU * u), 0))

        net(
            "Wire along the banner",
            5,
            12,
            tip,
            lambda u, t, p: grade(BRASS, 0.77 + 0.21 * cos(TAU * u)),
            tabard,
        )
        line(
            "Boyar clasp",
            [
                (s * 0.18, -0.235, 2.221),
                (s * 0.324, -0.212, 2.272),
                (s * 0.412, -0.077, 2.263),
                (s * 0.46, 0.108, 2.279),
                (s * 0.445, 0.254, 2.183),
            ],
            [0.034, 0.061, 0.094, 0.079, 0.045],
            "#63375c",
            "chest",
            m=cloth,
            n=9,
            k=8,
            d=0.73,
        )
    # A comet's split train flows from the broken visor over the cape.
    line(
        "Comet streamer on the helm",
        [
            (0, 0.179, 3.178),
            (-0.06, 0.319, 3.279),
            (-0.03, 0.512, 3.18),
            (0.143, 0.483, 2.904),
            (0.193, 0.454, 2.614),
            (0.328, 0.595, 2.43),
        ],
        [0.043, 0.116, 0.149, 0.11, 0.074, 0.003],
        "#63305b",
        "head",
        m=cloth,
        d=0.61,
        normal=(0, 1, 0),
        k=14,
        n=8,
        paint=paint_shaft("#843c64", "#211329", "#c18b97"),
    )


def build():
    helm()
    cuirass()
    armor()
    greaves()
    lance()
    cloak()
