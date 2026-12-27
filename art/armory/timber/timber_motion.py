"""Timber work. A split stance and a planted, controlled shaft shaving pass."""

import sys, math
from pathlib import Path
from math import sqrt, sin, cos, pi
from mathutils import Vector as V, Quaternion as Q, Matrix
from timber_tools import AXE_EDGE, KNIFE_EDGE
from labor_motion import Swing, clamp, curve, matrix, rotation

# Body, right grip, haft elevation, bearing and left-hand slide. The hands
# move last. The pelvis commits on the downstroke and holds through the bite.
WOOD = [
    (0, -0.125, -0.352, 1.031, 13, 11, 0.169),
    (0.125, -0.180, -0.297, 1.174, 46, 18, 0.195),
    (0.25, -0.201, -0.245, 1.415, 81, 16, 0.209),
    (0.359375, -0.181, -0.254, 1.541, 111, 9, 0.222),
    (0.4375, -0.138, -0.278, 1.566, 118, 4, 0.219),
    (0.5, -0.077, -0.383, 1.477, 99, 6, 0.164),
    (0.546875, -0.055, -0.456, 1.241, 64, 8, 0.119),
    (0.59375, -0.059, -0.465, 1.007, 21, 8, 0.110),
    (0.625, -0.086, -0.439, 0.890, -9, 7, 0.106),
    (0.65625, -0.089, -0.445, 0.906, -7.3, 7, 0.106),
    (0.703125, -0.089, -0.439, 0.893, -8.9, 7, 0.106),
    (0.75, -0.087, -0.439, 0.893, -8.8, 7, 0.107),
    (0.828125, -0.103, -0.415, 0.961, -0.5, 8, 0.129),
    (1, -0.125, -0.352, 1.031, 13, 11, 0.169),
]
# Pelvis origin, hip, spine, chest pitch, chest yaw, head pitch. Pitching
# from the chest lets the eyes watch the edge without swallowing the chin.
BODY = {
    "wood": [
        (0, 0.008, -0.022, 0.811, 7, 11, 13, -6, 24),
        (0.1875, -0.024, 0.008, 0.829, 2, 4, 1, -15, 16),
        (0.359375, -0.037, 0.032, 0.822, 1, -1, -11, -22, 10),
        (0.4375, -0.025, 0.019, 0.800, 4, 3, -9, -15, 10),
        (0.53125, 0.010, -0.046, 0.756, 9, 17, 17, -1, 16),
        (0.625, 0.032, -0.072, 0.744, 12, 23, 31, 7, 28),
        (0.6875, 0.033, -0.077, 0.734, 14, 24, 32, 8, 30),
        (0.765625, 0.021, -0.065, 0.745, 12, 22, 28, 7, 31),
        (0.859375, -0.007, -0.038, 0.781, 8, 17, 22, 1, 28),
        (1, 0.008, -0.022, 0.811, 7, 11, 13, -6, 24),
    ],
    "fletch": [
        (0, -0.012, 0.003, 0.812, 5, 8, 11, 6, 24),
        (0.125, -0.006, 0.010, 0.818, 4, 7, 9, 10, 23),
        (0.25, 0.005, 0.007, 0.818, 6, 8, 11, 14, 25),
        (0.3125, 0.009, 0.003, 0.815, 6, 9, 14, 14, 26),
        (0.5, -0.009, -0.008, 0.802, 8, 11, 16, 7, 28),
        (0.6875, -0.034, -0.027, 0.785, 10, 14, 20, -4, 25),
        (0.78125, -0.039, -0.032, 0.786, 10, 15, 20, -5, 24),
        (0.875, -0.025, -0.015, 0.800, 7, 11, 16, 0, 24),
        (1, -0.012, 0.003, 0.812, 5, 8, 11, 6, 24),
    ],
}
SHAFT = V((0.064, -0.346, 0.932))
FEED = V((-0.60, -0.80, 0))
START, END = 0.3125, 0.6875
LEFT = SHAFT - 0.166 * FEED
LENGTH = 0.285
THICKNESS = 0.013


def fletch(t):
    # Along the shaft, lift, lateral offset, cant, attack angle.
    if START <= t <= END:
        q = (t - START) / (END - START)
        travel = LENGTH * (q * q * (3 - 2 * q))
        lift = lateral = cant = 0
        rake = -23
    else:
        travel, lift, lateral, cant, rake = curve(
            [
                (0, 0.136, 0.077, -0.034, -7, -14),
                (0.125, 0.038, 0.090, -0.023, -4, -16),
                (0.25, -0.003, 0.025, -0.004, 1, -21),
                (START, 0, 0, 0, 0, -23),
                (END, LENGTH, 0, 0, 0, -23),
                (0.75, 0.296, 0.031, -0.004, 5, -29),
                (0.875, 0.239, 0.082, -0.025, -2, -20),
                (1, 0.136, 0.077, -0.034, -7, -14),
            ],
            t,
        )
    contact = SHAFT + FEED * travel + V((0, 0, THICKNESS + lift)) + V((0.8, -0.6, 0)) * lateral
    q = (
        rotation("z", math.degrees(math.atan2(0.8, 0.6)))
        @ rotation("x", 180 - cant)
        @ rotation("y", rake)
    )
    return matrix(contact - q @ V(KNIFE_EDGE), q)


class Timber(Swing):
    def pose(self, kind, t):
        axe = kind == "wood"
        I = Matrix.Identity(4)
        world = {None: I}

        def parent(key):
            return world[self.parents[key]]

        def anchor(key):
            return parent(key) @ self.local[key].translation

        def orient(key, q, pos=None):
            world[key] = matrix(
                anchor(key) if pos is None else pos, q @ self.rest[key].to_quaternion()
            )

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
                shoulder
                + axis * along
                + bend.normalized() * sqrt(max(0.00001, u * u - along * along))
            )
            point(start, elbow)
            # Transport the upper limb orientation to the elbow/knee first.
            # Rotating the forearm straight from its bind direction risks a
            # near-antipodal flip partway through a steep downward strike.
            inherited = world[start].to_quaternion() @ self.rest[start].to_quaternion().inverted()
            forward = inherited @ (self.rest[mid].to_3x3() @ V((0, 1, 0)))
            swing = forward.rotation_difference((shoulder + axis * length - elbow).normalized())
            orient(mid, swing @ inherited)

        if axe:
            ax, ay, az, tilt, direction, space = curve(WOOD, t)
            grip = matrix(V((ax, ay, az)), rotation("z", direction) @ rotation("x", 180 - tilt))
        else:
            grip = fletch(t)
            az = grip.translation.z
        x, y, z, hip, spine, pitch, yaw, gaze = curve(BODY[kind], t)
        world["root"] = self.rest["root"].copy()
        orient("pelvis", rotation("z", yaw * 0.28) @ rotation("x", hip), V((x, y, z)))
        orient("spine", rotation("z", yaw * 0.65) @ rotation("x", spine))
        chest = rotation("z", yaw) @ rotation("x", pitch) @ rotation("y", yaw * 0.17)
        orient("chest", chest)
        orient("neck", rotation("z", yaw * 0.46) @ rotation("x", pitch * 0.67 + gaze * 0.33))
        look = -3 + yaw * 0.14 if axe else -8 + 7 * sin(2 * pi * (t - 0.08))
        orient("head", rotation("z", look) @ rotation("x", gaze))
        for side, sign in [("R", -1), ("L", 1)]:
            s = "." + side
            ankle = V((sign * (0.164 if axe else 0.144), -sign * (0.143 if axe else 0.047), 0.112))
            chain("thigh" + s, "shin" + s, ankle, (sign * 0.24, -0.62, 0.45))
            orient("foot" + s, rotation("z", sign * (12 if sign > 0 else 21)))
            lift = clamp((az - 0.96) / 0.58) if axe else 0
            orient(
                "clavicle" + s,
                chest
                @ rotation("z", -sign * (9 - 6 * lift))
                @ rotation("y", -sign * (1 + 12 * lift)),
            )
            if axe:
                target = grip @ Matrix.Translation((0, space if sign > 0 else 0, 0))
                roll = (
                    -18
                    if sign > 0
                    else curve(
                        [
                            (0, -16),
                            (0.35, -17),
                            (0.5, -9),
                            (0.58, 3),
                            (0.65, 1),
                            (0.78, -9),
                            (1, -16),
                        ],
                        t,
                    )[0]
                )
            elif sign > 0:
                # The fingertips clamp the shaft, away from the path of the edge.
                target = matrix(
                    LEFT, rotation("z", -math.degrees(math.atan2(0.6, 0.8))) @ rotation("x", 180)
                )
                roll = 32
            else:
                target = grip
                roll = -118
            palm = target @ rotation("y", roll).to_matrix().to_4x4() @ self.grip[side]
            pole = V((sign * (0.57 + 0.07 * lift), 0.12 - 0.16 * lift, 1.07 + 0.10 * lift))
            middle = self.rest["hand" + s].inverted() @ self.rest["middle.01" + s].translation
            line = palm.to_3x3() @ middle.normalized()
            pole = pole.lerp(palm.translation - 0.46 * line, 0.40 if axe else 0.86)
            chain("upper_arm" + s, "forearm" + s, palm.translation, pole)
            palm.translation = anchor("hand" + s)
            world["hand" + s] = palm
            world["weapon" + s] = target

        for key in self.names:
            if key in world:
                continue
            b = self.local[key]
            if key in self.digits:
                q = self.digits[key]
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
                                (0.026 if axe else 0.009) * sin(2 * pi * lag + 0.3 * col),
                                0.041 + (0.057 if axe else 0.011) * sin(pi * (t + 0.10)) ** 2,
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
