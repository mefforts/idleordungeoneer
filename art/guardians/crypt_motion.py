"""Independent Blackglass actions, with clean loop closure and explicit contact poses."""

from reliquary import *
import guardian_export as ge

KEYS = {
    "idle": list(range(0, 81, 10)),
    "travel": list(range(0, 49, 6)),
    "attack": [0, 6, 12, 18, 22, 25, 28, 30, 32, 34, 36, 38, 40],
    "invocation": [0, 8, 16, 24, 30, 36, 42, 48, 51, 54, 57, 60],
    "stagger": [0, 3, 6, 10, 14, 19, 24],
}


def animate(rig):
    knight = rig["creature"] == "spectral_knight"
    for label, frames in KEYS.items():
        if knight and label in ("travel", "attack"):
            frames = list(range(0, frames[-1] + 1, 2))
        fn = sentinel if knight else keeper
        ge.action(rig, label, frames, lambda f, t: fn(rig, label, t))


def drive(rig):
    # Target the weapon in world space after all shoulder and elbow rotations.
    # A scythe or lance must move with the fingers that grip it at any time.
    rotation = {}

    def place(b, angles=(0, 0, 0), shift=(0, 0, 0), absolute=False):
        joint = rig.pose.bones[rig["creature"] + "_" + b]
        parent = rotation[joint.parent.name] if joint.parent else Matrix.Identity(3)
        R = Euler(tuple(map(radians, angles)), "XYZ").to_matrix()
        if absolute:
            rotation[joint.name] = R
            R = parent.inverted() @ R
        else:
            rotation[joint.name] = parent @ R
        local = joint.bone.matrix_local.to_3x3()
        joint.rotation_euler = (local.inverted() @ R @ local).to_euler("XYZ")
        joint.location = local.inverted() @ V(shift)

    return place


def keeper(rig, label, t):
    # drawing, cutting, follow-through, peal, recoil, glide
    loop = label in ("idle", "travel")
    M = float(label == "travel")
    phase = TAU * t if loop else 0
    pulse = sin(phase)
    turn = sin(phase - 0.66) + sin(0.66)

    def ramp(start, end):
        return smooth((t - start) / (end - start))

    def strike(x):
        return x if label == "attack" else 0.0

    def call(x):
        return x if label == "invocation" else 0.0

    A = strike(ramp(0.045, 0.423) * (1 - ramp(0.429, 0.72)))
    C = strike(ramp(0.42, 0.796) * (1 - ramp(0.79, 1.0)))
    D = strike(ramp(0.704, 0.821) * (1 - ramp(0.821, 1.0)))
    R = call(ramp(0.02, 0.65) * (1 - ramp(0.85, 1.16)))
    S = call(ramp(0.44, 0.84) * (1 - ramp(0.88, 1.14)))
    F = ramp(0.03, 0.185) * (1 - ramp(0.26, 0.988)) if label == "stagger" else 0
    setbone = drive(rig)
    lift = 0.059 + 0.051 * pulse + 0.042 * turn + 0.209 * R + 0.096 * A + 0.082 * F
    setbone("root", shift=(0.034 * turn + 0.095 * C, -0.118 * C + 0.13 * F, lift))
    setbone(
        "hip",
        (
            1 + 2 * pulse + 4 * M + 2 * A - 4 * C,
            2 - 2 * turn - 4 * F,
            -8 + 2 * pulse + 8 * A - 4 * C,
        ),
    )
    setbone(
        "chest",
        (
            1 + 0.71 * turn - 9 * A + 16 * C - 12 * F - 3 * R,
            -3 + 1.7 * turn + 2 * C - 4 * A,
            2 + 1.6 * pulse + 6 * A - 4 * C - 3 * D + 8 * R,
        ),
    )
    setbone(
        "head",
        (
            -13 - 1.9 * turn + 4 * C - 9 * R - 17 * F,
            2 + 2 * pulse + 2.7 * S - 7 * F,
            1 + 3.1 * pulse + 6 * A - 9 * D,
        ),
        absolute=True,
    )
    setbone("jaw", (4 + 3 * turn + 4 * M + 15 * A + 12 * C + 18 * R - 6 * S + 8 * F, 1.6 * turn, 0))
    # Raise the haft outside the crown, arc through the space in front of
    # the chest, then decelerate past the player's line. Keep the butt clear.
    setbone(
        "upperL",
        (
            -7 - 4 * pulse - 8 * M - 29 * A - 22 * C + 9 * F - 37 * R,
            -5 + 2 * turn - 28 * A - 38 * C - 13 * R,
            2 - 4 * A + 4 * C + 3 * turn,
        ),
    )
    setbone(
        "elbowL", (-6 + 4 * turn - 22 * A - 7 * C - 12 * R + 5 * F, -3 - 11 * A - 6 * C, -3 + 4 * C)
    )
    setbone(
        "handL",
        (
            -3 + 3 * turn - 13 * A + 109 * C + 7 * D - 4 * R - 10 * F,
            2 + 2 * pulse + 18 * A - 6 * C - 2 * D - 8 * R + 11 * F,
            1 + 4 * pulse + 4 * A - 26 * C - 1 * D - 12 * R,
        ),
        absolute=True,
    )
    setbone("relic")
    setbone(
        "pennant",
        (
            12 * turn + 39 * M - 12 * A + 55 * C - 26 * D + 21 * R,
            12 * pulse - 21 * C,
            9 * pulse - 12 * A + 19 * F,
        ),
    )
    # The other wrist hangs loose. During invocation the bell lofts, then
    # its lip rolls down and out independently of the upper arm.
    setbone(
        "upperR",
        (
            -4 + 3 * turn + 6 * M + 7 * A - 12 * C - 64 * R - 8 * S + 10 * F,
            5 + 4 * pulse + 9 * C + 11 * R + 6 * F,
            -4 - 6 * pulse + 6 * R,
        ),
    )
    setbone("elbowR", (-3 - 4 * pulse - 13 * M - 16 * R - 13 * S + 13 * F, 3 + 6 * turn, -7 * R))
    setbone("handR", (-7 + 4 * turn - 15 * R - 16 * S, 3 * turn - 10 * C, -10 * R), absolute=True)
    setbone(
        "bell",
        (
            9 * pulse + 13 * M - 7 * F - 12 * R - 25 * S + 16 * C,
            -7 * turn - 15 * C - 18 * R,
            7 * turn,
        ),
    )
    setbone(
        "train",
        (3 + 5 * pulse + 19 * M - 8 * A + 8 * R + 6 * C, -3 * turn + 3 * F, -3 * pulse - 4 * A),
    )
    for side in SIDES:
        wave = sin(phase + side * 0.65)
        setbone(
            ref("veil", side),
            (
                3 + wave * 5 + 19 * M - 8 * A + 8 * R + 6 * C,
                side * (-3 + 2 * turn - 8 * R - 6 * F),
                side * (7 * pulse + 5 * A + 11 * D),
            ),
        )
        setbone(
            ref("edge", side),
            (
                8 + 6 * cos(phase - 0.51 + side * 0.42) + 11 * M - 7 * F + 11 * R + 11 * D,
                -side * (5 + 3 * wave + 9 * R + 4 * D),
                12 * turn + 13 * D,
            ),
        )


def sentinel(rig, label, t):
    loop = label in ("idle", "travel")
    M = float(label == "travel")
    phase = TAU * t if loop else 0
    pulse = sin(phase)
    step = cos(phase)
    turn = sin(phase - 0.66) + sin(0.66)

    def raft(a, b):
        return smooth((t - a) / (b - a))

    def pulse_at(labelkey, a, b, c, d):
        return raft(a, b) * (1 - raft(c, d)) if label == labelkey else 0

    A = pulse_at("attack", 0.04, 0.42, 0.469, 0.731)
    C = pulse_at("attack", 0.41, 0.793, 0.794, 1.0)
    blade = pulse_at("attack", 0.009, 0.573, 0.79, 1.0)
    contact = pulse_at("attack", 0.586, 0.808, 0.81, 1.0)
    R = pulse_at("invocation", 0.02, 0.623, 0.89, 1.17)
    S = pulse_at("invocation", 0.40, 0.841, 0.87, 1.127)
    F = pulse_at("stagger", 0.014, 0.206, 0.285, 0.97)
    footfall = pulse_at("attack", 0.415, 0.637, 0.639, 0.782)
    home = pulse_at("attack", 0.793, 0.899, 0.90, 1.0)
    shift = V(
        (
            -0.022 + 0.046 * M * pulse + 0.05 * contact,
            0.05 + 0.056 * A - 0.271 * C + 0.082 * F,
            -0.073 - 0.007 * pulse - 0.03 * M * step * step - 0.086 * C - 0.023 * A - 0.051 * F,
        )
    )
    hipAngles = (
        0.6 * turn + 2 * M + 3 * C,
        -1.6 * pulse + 2 * F,
        -8 + 2 * pulse + 6 * step * M + 17 * A - 8 * C + 6 * F,
    )
    place = drive(rig)
    place("root", shift=shift)
    place("hip", hipAngles)
    place(
        "chest",
        (
            2 - 1.7 * pulse + 3 * M + 8 * C - 10 * A - 16 * F - 5 * R,
            -2 + turn + 7 * C,
            -4 + 1.6 * pulse - 9 * M * step + 16 * A - 10 * C - 7 * F,
        ),
    )
    place(
        "head",
        (
            -12 - 2 * pulse + 2 * M + 5 * C - 6 * A - 10 * R - 9 * F,
            2 + 1.8 * turn - 7 * F,
            1 + 2 * pulse + 4 * A - 4 * C,
        ),
        absolute=True,
    )
    place(
        "jaw", (3 + 1.6 * turn + 4 * M + 12 * A + 5 * C + 10 * F + 17 * R - 6 * S, 0.9 * pulse, 0)
    )
    glow = 1 + 0.021 * pulse + 0.22 * R + 0.082 * C + 0.114 * S
    place("heart", (0, 3 * turn, 0), shift=(0, -0.023 * R, 0), absolute=False)
    rig.pose.bones["spectral_knight_heart"].scale = (glow, glow, glow)
    # A low, powerful couched thrust. Aim with the rear hand before
    # dropping the point, then use the leading knee and shoulder together.
    place(
        "upperL",
        (
            -1 - 3 * turn - 5 * M + 18 * A - 17 * C - 19 * R + 11 * F,
            -6 - 2 * pulse - 17 * A - 36 * C - 11 * R + 4 * F,
            -1 + 2 * turn + 4 * C,
        ),
    )
    place(
        "elbowL",
        (
            -13 - 4 * turn - 9 * M - 11 * A + 2 * C - 15 * R,
            -4 - 6 * A - 19 * C,
            -1 - 2 * R + 21 * C,
        ),
    )
    place(
        "handL",
        (
            1 + 3 * turn + 83 * blade + 8 * contact - 10 * F - 9 * R,
            6 + 2 * pulse - 6 * blade - 8 * C - 4 * R,
            5 + 2 * turn - 32 * blade + 8 * C - 7 * F,
        ),
        absolute=True,
    )
    place("relic")
    place(
        "pennant",
        (
            9 * turn + 26 * M + 13 * A + 33 * C + 29 * R,
            8 * pulse + 31 * blade,
            -9 * F + 11 * turn - 17 * contact,
        ),
    )
    place(
        "upperR",
        (
            -11 + 10 * M * step - 15 * A + 21 * C - 61 * R - 13 * S + 8 * F,
            7 + 2 * pulse + 11 * R + 10 * C,
            2 + turn - 6 * R,
        ),
    )
    place(
        "elbowR",
        (-11 - 3 * turn - 11 * M * step - 24 * A + 5 * C - 17 * R, 3 + 3 * pulse, -3 + 16 * A),
    )
    place(
        "handR",
        (-146 + 124 * R + 14 * S - 4 * turn, -18 + 17 * R, 28 - 21 * R - 11 * C),
        absolute=True,
    )
    for i in range(4):
        degree = 67 + i * 3 + 4 * turn - 64 * R - 8 * S + 8 * A - 17 * C
        place("digit" + str(i), (degree, (i - 1.5) * 4 * R, 0))
    # Keep the cloak behind the planted leg and whip the trailing points
    # a few frames later, when the shoulder has already recovered.
    for s in SIDES:
        wave = sin(phase + 0.54 * s)
        place(
            ref("veil", s),
            (
                4 + 3 * wave + 18 * M + 9 * R + 7 * C,
                -s * (2 + 2 * turn + 7 * R + 4 * F),
                s * (2 * pulse + 3 * A + 7 * contact),
            ),
        )
        place(
            ref("edge", s),
            (
                3 + 3 * turn + 9 * M + 2 * F + 8 * R + 13 * contact,
                -s * (2 + 2 * wave + 7 * R + 3 * contact),
                6 * turn + 4 * contact,
            ),
        )
    # Analytic two-link legs. Solve the knee from the current pelvis and an
    # authored ankle path. During stance, the outsole stays flat on the floor.
    hipRot = Euler(tuple(map(radians, hipAngles)), "XYZ").to_matrix()
    for s in SIDES:
        base = V((0.24 * s, 0.035, 1.23))
        pivot = V((0, 0.04, 1.21))
        start = shift + pivot + hipRot @ (base - pivot)
        middle = V((0.353 * s, -0.104, 0.68))
        end = V((0.416 * s, 0.01, 0.22))
        side = M * s
        rise = max(0, side * pulse) ** 2
        weapon = float(s > 0)
        target = V(
            (
                s * (0.441 + 0.012 * rise + 0.046 * C * weapon),
                -0.006 - 0.086 * s + 0.241 * step * side + weapon * (-0.418 * C),
                0.22 + 0.148 * rise + weapon * 0.102 * (footfall + home),
            )
        )
        up = middle - base
        down = end - middle
        reach = target - start
        length = reach.length
        assert abs(up.length - down.length) < length < up.length + down.length, (
            label,
            t,
            s,
            length,
            up.length + down.length,
        )
        aim = reach / length
        pole = V((0.223 * s, -1, 0.056))
        lateral = (pole - aim * aim.dot(pole)).normalized()
        h = (length**2 + up.length**2 - down.length**2) / (2 * length)
        knee = start + aim * h + lateral * sqrt(max(0, up.length**2 - h * h))
        for label1, direction, path in [("thigh", up, knee - start), ("knee", down, target - knee)]:
            angles = tuple(
                math.degrees(a) for a in direction.rotation_difference(path).to_euler("XYZ")
            )
            place(ref(label1, s), angles, absolute=True)
        place(
            ref("ankle", s),
            (-11 * rise * step * s - 7 * footfall * weapon, 0, s * 5),
            absolute=True,
        )
