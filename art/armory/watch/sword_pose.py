"""A living one-handed sword guard. Authoring is in Blender meters.
The grip and analytic limb lengths come from the existing Iron Vigil rig.
"""

import math, sys
from math import pi, sin, cos, sqrt
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "labor"))
from labor_motion import Swing, rotation, matrix, clamp


def basis(out, across):
    x = V(out).normalized()
    y = V(across) - x * V(across).dot(x)
    y.normalize()
    return Matrix((x, y, x.cross(y))).transposed().to_quaternion()


class BladeWatch(Swing):
    def pose(self, t, blade, roll):
        kind = "watch"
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

        a = 2 * pi * t
        breath = sin(a - 0.75) + 0.24 * sin(2 * a + 0.16)
        shift = cos(a + 0.36)
        lift = sin(a - 0.11) + 0.22 * sin(2 * a - 0.91)
        check = sin(a - 1.15) + 0.31 * sin(2 * a + 0.51)
        yaw = -32 + 2.86 * shift
        pitch = 12.8 - 1.6 * breath
        world["root"] = self.rest["root"].copy()
        pelvis = V((0.026 - 0.009 * shift, -0.018 + 0.009 * breath, 0.799 + 0.006 * breath))
        orient("pelvis", rotation("z", -17 + 1.4 * shift) @ rotation("x", 4.8 - 0.42 * breath), pelvis)
        orient("spine", rotation("z", -23 + 1.6 * shift) @ rotation("x", 8.4 - 0.98 * breath))
        chest = rotation("z", yaw) @ rotation("x", pitch) @ rotation("y", -4 - 0.85 * shift)
        orient("chest", chest)
        orient("neck", rotation("z", yaw * 0.57) @ rotation("x", 4 - 0.6 * breath))
        orient(
            "head",
            rotation("z", -6 + 2.94 * check)
            @ rotation("x", -7.2 - 1.25 * lift)
            @ rotation("y", 3.4 - 0.93 * shift),
        )
        for side, sign in [("R", -1), ("L", 1)]:
            suffix = "." + side
            R = sign < 0
            ankle = V((-0.252, 0.190, 0.112)) if R else V((0.187, -0.203, 0.112))
            chain("thigh" + suffix, "shin" + suffix, ankle, (sign * (0.44 if R else 0.31), -0.68, 0.5))
            orient("foot" + suffix, rotation("z", -31 if R else 8))
            clav = (
                chest
                @ rotation("z", -(2 if R else 12) + 0.55 * check)
                @ rotation("y", -sign * ((0.6 if R else 5.9) + 0.55 * lift))
            )
            orient("clavicle" + suffix, clav)
            if R:
                direction = V(blade) + V((0.023 * shift, 0.027 * breath, 0.046 * lift))
                direction.normalize()
                eye = V((0.17, -0.90, 0.54))
                edge = direction.cross(eye).normalized()
                steel = basis(edge, direction) @ rotation("y", 8 + 0.9 * lift)
                socket = V((-0.413 - 0.014 * shift, -0.246 + 0.022 * breath, 1.069 + 0.020 * lift))
                target = matrix(socket, steel)
                palm = target @ rotation("y", roll).to_matrix().to_4x4() @ self.grip["R"]
                middle = self.rest["hand.R"].inverted() @ self.rest["middle.01.R"].translation
                line = palm.to_3x3() @ middle.normalized()
                pole = V((-0.53, 0.15, 0.89)).lerp(palm.translation - 0.40 * line, 0.43)
            else:
                wrist = V((0.275 + 0.022 * shift, -0.614 + 0.018 * breath, 1.285 + 0.023 * lift))
                out = V((-0.43 + 0.042 * shift, -0.89, 0.215 + 0.06 * lift))
                index = self.rest["index.01.L"].translation
                pinky = self.rest["little.01.L"].translation
                mid = self.rest["middle.01.L"].translation
                relative = basis(mid - self.rest["hand.L"].translation, index - pinky)
                desired = basis(out, (0.46 + 0.10 * shift, -0.16, 0.78 + 0.13 * shift))
                palm = matrix(
                    wrist, desired @ relative.inverted() @ self.rest["hand.L"].to_quaternion()
                )
                target = palm @ self.local["weapon.L"]
                pole = V((0.68, 0.03, 0.89))
            chain("upper_arm" + suffix, "forearm" + suffix, palm.translation, pole)
            palm.translation = anchor("hand" + suffix)
            world["hand" + suffix] = palm
            world["weapon" + suffix] = target

        for key in self.names:
            if key in world:
                continue
            p = self.local[key]
            if key in self.digits:
                finger = self.digits[key].to_quaternion()
                if key.endswith(".L"):
                    digit, segment, side = key.split(".")
                    amount = {
                        "index": 0.08,
                        "middle": 0.19,
                        "ring": 0.27,
                        "little": 0.39,
                        "thumb": 0.18,
                    }[digit]
                    q = Q().slerp(finger, amount + 0.048 * sin(a - 0.61 * int(segment)))
                    if segment == "01":
                        span = {"index": -9, "middle": -2, "ring": 5, "little": 13, "thumb": -5}[digit]
                        q = rotation("z", span) @ q
                    finger = q
                world[key] = parent(key) @ p @ finger.to_matrix().to_4x4()
            elif key.startswith("cloth."):
                parts = key.split(".")
                row = int(parts[-2])
                col = int(parts[-1])
                cape = self.parents[key] == "chest"
                ribbon = "stream" in key
                extent = 3 if ribbon else 5 if cape else 4
                w = clamp(row / extent)
                position = anchor(key)
                lag = a - 1.45 * w + 0.29 * col
                if cape:
                    v = self.rest[key].translation - self.rest["chest"].translation
                    partial = rotation("z", yaw * (1 - 0.44 * w)) @ rotation(
                        "x", pitch * (1 - 0.77 * w)
                    )
                    drape = world["chest"].translation + partial @ v
                    gust = V(
                        (
                            0.023 + 0.028 * sin(lag),
                            0.091 + 0.028 * cos(lag - 0.29),
                            0.014 + 0.015 * cos(2 * lag - 0.61),
                        )
                    )
                    if ribbon:
                        gust += V(
                            (
                                0.026 * sin(lag),
                                0.021 * cos(lag),
                                0.077 * sin(2 * lag + 0.47) + 0.05 * cos(lag),
                            )
                        )
                    position = position.lerp(drape + gust * w, w)
                else:
                    left = "L" in key
                    sign = 1 if left else -1
                    suffix = "L" if left else "R"
                    knee = world["shin." + suffix].translation
                    thigh = world["thigh." + suffix].translation
                    along = clamp((thigh.z - position.z) / max(0.10, thigh.z - knee.z))
                    bone = thigh.lerp(knee, along)
                    if "front" in key:
                        position.y += min(0, bone.y - 0.123 - position.y) * clamp(w * 2)
                        position.z += (0.023 if left else 0.014) * w
                    else:
                        position.x += (
                            sign * max(0, abs(bone.x) + 0.057 - abs(position.x)) * clamp(w * 2)
                        )
                        position.y += sign * 0.016 * w
                    position.x += sign * w * (0.019 + 0.008 * sin(lag))
                o = parent(key) @ p
                o.translation = position
                world[key] = o
            else:
                world[key] = parent(key) @ p
        return {k: parent(k).inverted() @ world[k] for k in self.names}, world
