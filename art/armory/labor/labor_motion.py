"""Offline skeletal poses for the Iron Vigil labor tools.

All frame math is evaluated in common Oathbound space. Foot anchors stay fixed
while the pelvis leads the shoulder arc. Wrists and leading hand are solved
from the socket frame, retaining the sculpted glove's fitted grasp.
"""

import math, re
from math import sin, cos, radians, pi, sqrt
from mathutils import Vector as V, Matrix, Quaternion as Q
from collections import defaultdict


def clamp(q, a=0, b=1):
    return min(b, max(a, q))


def rotation(axis, a):
    return Q({"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis], radians(a))


def matrix(p, q):
    m = q.to_matrix().to_4x4()
    m.translation = p
    return m


def curve(path, t):
    # Cubic tangents preserve velocity through a moving key and stop at
    # extrema. Deliberately sharp reversal at strike, then a small rebound.
    for j in range(len(path) - 1):
        a, b = path[j : j + 2]
        if a[0] <= t <= b[0]:
            h = b[0] - a[0]
            f = (t - a[0]) / h

            def tangent(i, k):
                if i == 0 or i == len(path) - 1:
                    return 0.0
                x, y, z = path[i - 1 : i + 2]
                l = (y[k] - x[k]) / (y[0] - x[0])
                r = (z[k] - y[k]) / (z[0] - y[0])
                return 0.0 if l * r <= 0 else 2 * l * r / (l + r)

            return [
                (1 - f * f * (3 - 2 * f)) * a[k]
                + f * f * (3 - 2 * f) * b[k]
                + h * f * ((1 - f) ** 2 * tangent(j, k) - f * (1 - f) * tangent(j + 1, k))
                for k in range(1, len(a))
            ]
    raise ValueError(t)


# Right socket, haft elevation and local yaw, left-hand offset.
STROKES = {
    "mine": [
        (0, -0.114, -0.309, 1.015, 20, 15, 0.159),
        (0.125, -0.135, -0.301, 1.153, 49, 15, 0.169),
        (0.25, -0.145, -0.284, 1.413, 85, 12, 0.187),
        (0.375, -0.121, -0.286, 1.542, 115, 8, 0.210),
        (0.438, -0.099, -0.323, 1.521, 108, 6, 0.208),
        (0.500, -0.083, -0.380, 1.411, 87, 8, 0.182),
        (0.563, -0.068, -0.434, 1.171, 45, 11, 0.146),
        (0.625, -0.071, -0.429, 0.864, -15, 8, 0.111),
        (0.666, -0.074, -0.433, 0.914, -8, 8, 0.112),
        (0.716, -0.080, -0.417, 0.888, -12, 7, 0.119),
        (0.82, -0.098, -0.343, 0.916, -3, 8, 0.145),
        (1, -0.114, -0.309, 1.015, 20, 15, 0.159),
    ],
    "forge": [
        (0, -0.203, -0.353, 1.006, 13, 10, 0),
        (0.17, -0.223, -0.314, 1.259, 54, 12, 0),
        (0.328, -0.264, -0.220, 1.520, 100, 15, 0),
        (0.407, -0.240, -0.214, 1.544, 108, 14, 0),
        (0.51, -0.214, -0.380, 1.303, 75, 12, 0),
        (0.575, -0.180, -0.454, 1.099, 35, 9, 0),
        (0.625, -0.171, -0.441, 0.925, 0, 8, 0),
        (0.679, -0.177, -0.430, 0.980, 11, 9, 0),
        (0.742, -0.185, -0.426, 0.954, 6, 10, 0),
        (1, -0.203, -0.353, 1.006, 13, 10, 0),
    ],
}
# Pelvis origin, hip angle, spine angle, chest pitch, chest yaw, head pitch.
BODY = {
    "mine": [
        (0, 0.0, -0.013, 0.817, 5, 9, 12, -6, 27),
        (0.18, -0.012, 0.018, 0.822, 2, 2, 3, -10, 15),
        (0.343, -0.032, 0.035, 0.834, 1, -3, -11, -18, 7),
        (0.438, -0.022, 0.022, 0.813, 3, 3, -7, -16, 9),
        (0.55, 0.008, -0.043, 0.762, 9, 17, 20, -4, 17),
        (0.625, 0.034, -0.081, 0.731, 14, 26, 38, 7, 33),
        (0.684, 0.038, -0.084, 0.726, 15, 27, 39, 9, 34),
        (0.81, 0.013, -0.052, 0.765, 10, 20, 28, 5, 32),
        (1, 0, -0.013, 0.817, 5, 9, 12, -6, 27),
    ],
    "forge": [
        (0, 0, -0.012, 0.829, 4, 8, 11, 2, 23),
        (0.20, -0.011, 0.008, 0.839, 2, 5, 4, -7, 17),
        (0.36, -0.016, 0.014, 0.841, 1, 1, -2, -14, 12),
        (0.48, -0.018, -0.010, 0.817, 4, 9, 7, -10, 16),
        (0.625, 0.016, -0.054, 0.773, 11, 19, 26, 13, 27),
        (0.695, 0.014, -0.049, 0.779, 11, 18, 25, 12, 27),
        (0.82, 0.005, -0.026, 0.801, 7, 12, 18, 7, 25),
        (1, 0, -0.012, 0.829, 4, 8, 11, 2, 23),
    ],
}


class Swing:
    def __init__(self, rig):
        self.rig = rig
        self.rest = {b.name: b.matrix_local.copy() for b in rig.data.bones}
        self.parents = {b.name: b.parent.name if b.parent else None for b in rig.data.bones}
        self.length = {b.name: b.length for b in rig.data.bones}
        self.local = {
            k: (self.rest[self.parents[k]].inverted() @ v if self.parents[k] else v.copy())
            for k, v in self.rest.items()
        }
        self.names = list(self.rest)
        self.error = defaultdict(list)
        self.grip = {}
        self.digits = {}
        for side in ("R", "L"):
            self.grasp(side)

    def grasp(self, side):
        # Align the line of metacarpals with the haft, rather than passing it
        # through the palm. The four proximal knuckles lie along one rail,
        # then each finger rolls around the leather at its own joint lengths.
        d = 1 if side == "R" else -1
        hs = "hand." + side
        bases = [
            self.rest[f + ".01." + side].translation for f in ("index", "middle", "ring", "little")
        ]
        mid = sum(bases, V()) * 0.25
        y = (bases[0] - bases[-1]).normalized()
        h = mid - self.rest[hs].translation
        x = (h - y * h.dot(y)).normalized()
        z = x.cross(y).normalized()
        local = Matrix((x, y, z)).to_quaternion()
        roll = rotation("y", -16 if side == "R" else 193)
        q = roll @ local
        origin = roll @ V((0.004, 0, -0.0235 * d))
        T = matrix(origin - q @ mid, q)
        self.grip[side] = T @ self.rest[hs]
        solved = {hs: self.grip[side]}
        for digit in ("index", "middle", "ring", "little", "thumb"):
            for seg in range(1, 4):
                key = digit + ".0" + str(seg) + "." + side
                parent = solved[self.parents[key]]
                base = parent @ self.local[key]
                p = base.translation
                u = base.to_3x3() @ V((0, 1, 0))
                r = V((p.x, 0, p.z)).normalized()
                t = V((-r.z * d, 0, r.x * d))
                half = math.atan(self.length[key] / 0.039)
                desired = t * cos(half) - r * sin(half)
                if digit == "thumb":
                    aim = roll @ V(
                        (
                            [(-0.020, 0.031, -0.005), (-0.013, 0.024, 0.018), (-0.004, 0.017, 0.022)][
                                seg - 1
                            ]
                        )
                    )
                    localAim = roll.inverted() @ aim
                    localAim.z *= d
                    desired = (roll @ localAim - p).normalized()
                delta = u.rotation_difference(desired)
                solved[key] = matrix(p, delta @ base.to_quaternion())
                self.digits[key] = base.inverted() @ solved[key]
            print(
                "FITTED GRIP",
                side,
                digit,
                [
                    tuple(
                        round(q * 1000)
                        for q in (
                            roll.inverted() @ solved[digit + ".0" + str(i) + "." + side].translation
                        )
                    )
                    for i in range(1, 4)
                ],
            )

    def pose(self, kind, t):
        mine = kind == "mine"
        I = Matrix.Identity(4)
        world = {None: I}

        def parent(key):
            return world[self.parents[key]]

        def anchor(key):
            return parent(key) @ self.local[key].translation

        def orient(key, q, pos=None):
            world[key] = matrix(anchor(key) if pos is None else pos, q @ self.rest[key].to_quaternion())

        def point(key, target, roll=0.0):
            delta = (target - anchor(key)).normalized()
            q = (self.rest[key].to_3x3() @ V((0, 1, 0))).rotation_difference(delta)
            orient(key, Q(delta, roll) @ q)

        def chain(start, mid, end, pole):
            shoulder = anchor(start)
            axis = end - shoulder
            reach = axis.length
            axis.normalize()
            u, v = self.length[start], self.length[mid]
            length = clamp(reach, abs(u - v) + 0.003, u + v - 0.002)
            self.error[start].append((abs(length - reach), kind, t))
            along = (u * u - v * v + length * length) / (2 * length)
            bend = V(pole) - shoulder
            bend -= axis * bend.dot(axis)
            elbow = (
                shoulder + axis * along + bend.normalized() * sqrt(max(0.00001, u * u - along * along))
            )
            point(start, elbow)
            # Transport the upper limb orientation to the elbow/knee first.
            # Rotating the forearm straight from its bind direction risks a
            # near-antipodal flip partway through a steep downward strike.
            inherited = world[start].to_quaternion() @ self.rest[start].to_quaternion().inverted()
            forward = inherited @ (self.rest[mid].to_3x3() @ V((0, 1, 0)))
            swing = forward.rotation_difference((shoulder + axis * length - elbow).normalized())
            orient(mid, swing @ inherited)

        ax, ay, az, theta, twist, separation = curve(STROKES[kind], t)
        x, y, z, hip, spine, pitch, yaw, gaze = curve(BODY[kind], t)
        # The planted legs receive the weight before the acceleration of the
        # hands. The center of mass never drifts away from the two foot anchors.
        world["root"] = self.rest["root"].copy()
        orient("pelvis", rotation("z", yaw * 0.28) @ rotation("x", hip), V((x, y, z)))
        orient("spine", rotation("z", yaw * 0.65) @ rotation("x", spine))
        chest = rotation("z", yaw) @ rotation("x", pitch) @ rotation("y", yaw * 0.18)
        orient("chest", chest)
        orient("neck", rotation("z", yaw * 0.47) @ rotation("x", pitch * 0.7 + gaze * 0.3))
        orient("head", rotation("z", (-5 if mine else -10) + yaw * 0.14) @ rotation("x", gaze))
        G = matrix(V((ax, ay, az)), rotation("z", twist) @ rotation("x", 180 - theta))
        for side, sign in [("R", -1), ("L", 1)]:
            s = "." + side
            ankle = V((sign * (0.16 if mine else 0.142), -sign * (0.149 if mine else 0.105), 0.112))
            chain("thigh" + s, "shin" + s, ankle, (sign * 0.245, -0.62, 0.45))
            orient("foot" + s, rotation("z", sign * (11 if sign > 0 else 23)))
            lift = clamp((az - 0.97) / 0.58)
            if not mine and sign > 0:
                lift = 0
            orient(
                "clavicle" + s,
                chest @ rotation("z", -sign * (9 - 6 * lift)) @ rotation("y", -sign * (1 + 12 * lift)),
            )
            if sign < 0 or mine:
                target = G @ Matrix.Translation((0, separation if sign > 0 else 0, 0))
                # Follow the tool into pronation with a small roll through
                # impact. Only rotate around the haft; finger clearance stays
                # unchanged and the contact landmark remains on its surface.
                roll = (
                    -29
                    if not mine
                    else (
                        -18
                        if sign > 0
                        else curve(
                            [
                                (0, -16),
                                (0.34, -18),
                                (0.48, -9),
                                (0.566, 6),
                                (0.64, 0),
                                (0.79, -7),
                                (1, -16),
                            ],
                            t,
                        )[0]
                    )
                )
                palm = target @ rotation("y", roll).to_matrix().to_4x4() @ self.grip[side]
                pole = V((sign * (0.57 + 0.07 * lift), 0.12 - 0.16 * lift, 1.07 + 0.10 * lift))
                middle = self.rest["hand" + s].inverted() @ self.rest["middle.01" + s].translation
                line = palm.to_3x3() @ middle.normalized()
                pole = pole.lerp(palm.translation - 0.46 * line, 0.40)
            else:
                # Free arm counters the swing and retracts clear of the hot
                # blank. It never closes on an imaginary second tool.
                reach = curve(
                    [
                        (0, (0.255), -0.225, 1.03),
                        (0.366, 0.304, -0.34, 1.075),
                        (0.625, 0.365, -0.112, 1.003),
                        (1, 0.255, -0.225, 1.03),
                    ],
                    t,
                )
                palm = matrix(
                    V(reach),
                    rotation("x", -38) @ rotation("z", -21) @ self.rest["hand.L"].to_quaternion(),
                )
                target = palm @ self.local["weapon.L"]
                pole = (0.60, 0.22, 1.19)
            chain("upper_arm" + s, "forearm" + s, palm.translation, pole)
            # No scaling or bone length changes. Clamp errors are audited
            # when baking rather than hidden by detached wrist translations.
            palm.translation = anchor("hand" + s)
            world["hand" + s] = palm
            world["weapon" + s] = target

        for key in self.names:
            if key in world:
                continue
            b = self.local[key]
            if key in self.digits:
                q = self.digits[key] if not (key.endswith(".L") and not mine) else Matrix.Identity(4)
                world[key] = parent(key) @ b @ q
            elif key.startswith("cloth."):
                # A damped arc trails the shoulder and waist. Every existing
                # panel row, including the inset hem rails, moves on its own
                # follow-through, fixed at the sewn row.
                parts = key.split(".")
                row = int(parts[-2])
                col = int(parts[-1])
                cape = self.parents[key] == "chest"
                steps = 3 if "stream" in key else 5 if cape else 4
                w = clamp(row / steps)
                lag = (t - 0.100 * w) % 1
                _, _, _, old_hip, _, old_pitch, old_yaw, _ = curve(BODY[kind], lag)
                position = anchor(key)
                if cape:
                    v = self.rest[key].translation - self.rest["chest"].translation
                    partial = rotation("z", old_yaw * (1 - 0.50 * w)) @ rotation(
                        "x", old_pitch * (1 - 0.55 * w)
                    )
                    q = world["chest"].translation + partial @ v
                    q += (
                        V(
                            (
                                0.018 * sin(2 * pi * lag + 0.3 * col),
                                0.041 + 0.038 * sin(pi * (t + 0.10)) ** 2,
                                0.005 * cos(2 * pi * lag + col),
                            )
                        )
                        * w
                    )
                    position = position.lerp(q, w)
                else:
                    left = "L" in key
                    sign = 1 if left else -1
                    suffix = "L" if left else "R"
                    knee = world["shin." + suffix].translation
                    thigh = world["thigh." + suffix].translation
                    # Seat the first row on the original waistband. Drape
                    # following rows around the posed thigh capsule and then
                    # release the frayed lower edge just below the knee.
                    weight = clamp(w * 2)
                    along = clamp((thigh.z - position.z) / max(0.10, thigh.z - knee.z))
                    bone = thigh.lerp(knee, along)
                    if "front" in key:
                        position.y += min(0, bone.y - 0.123 - position.y) * weight
                        position.z += (0.027 if left else 0.010) * w
                    else:
                        position.x += sign * max(0, abs(bone.x) + 0.057 - abs(position.x)) * weight
                        position.y += sign * 0.017 * w
                    position.x += sign * w * (0.017 + 0.011 * sin(2 * pi * lag))
                o = parent(key) @ b
                o.translation = position
                world[key] = o
            else:
                world[key] = parent(key) @ b
        return {k: parent(k).inverted() @ world[k] for k in self.names}, world
