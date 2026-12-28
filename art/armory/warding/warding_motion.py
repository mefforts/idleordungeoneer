"""Loom and inscription poses on the common Iron Vigil workshop rig."""

from pathlib import Path
import math, sys
from math import sin, cos, pi, sqrt
from mathutils import Vector as V, Matrix, Quaternion as Q

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "labor"))
from labor_motion import Swing, rotation, curve, clamp, matrix

SHUTTLE = V((-0.302, -0.410, 0.973))
CATCH = V((0.040, -0.410, 0.973))
BEATER = V((0.238, -0.532, 0.996))
BEAT = V((0.238, -0.278, 0.996))
LIFT = 0.113
EYE = V((0, 0.207, 0))
CHISEL = V((0, 0.166, 0))
DISK = V((-0.018, -0.423, 0.993))
TOP = V((-0.35, 0, sqrt(1 - 0.35**2)))
U = V((TOP.z, 0, 0.35))
VDEPTH = V((0, -1, 0))
# A forged bail follows the rim on the side nearest the supporting arm.
# Its straight section sits clear of both the brass edge and the work.
TAB_TURN = Q(TOP, math.radians(50))
TAB = DISK + (TAB_TURN @ U) * 0.228 - TOP * 0.008
TAB_AXIS = TAB_TURN @ VDEPTH
GRAVER_TURN = Q(TOP, math.radians(-75))
MARKS = [(0, -0.097), (-0.071, 0), (0, 0.097), (0.071, 0), (0, -0.097)]
TIMES = [0.1875, 0.34375, 0.5, 0.65625, 0.8125]
BODY = {
    "ward": [
        (0, -0.014, -0.059, 0.801, 7, 13, 18, -3, 24),
        (0.125, -0.014, -0.068, 0.792, 9, 14, 21, -3, 27),
        (0.21875, 0.003, -0.074, 0.787, 11, 16, 21, 4, 26),
        (0.3125, 0.031, -0.094, 0.782, 12, 17, 23, 10, 24),
        (0.40625, 0.007, -0.088, 0.784, 11, 16, 22, 3, 24),
        (0.5, -0.012, -0.070, 0.792, 9, 15, 20, -3, 26),
        (0.59375, -0.016, -0.057, 0.803, 7, 12, 17, -5, 25),
        (0.75, -0.019, -0.020, 0.818, 5, 8, 12, 3, 26),
        (0.828125, -0.005, -0.041, 0.811, 6, 11, 14, -2, 25),
        (0.9375, -0.011, -0.063, 0.801, 8, 14, 19, -4, 24),
        (1, -0.014, -0.059, 0.801, 7, 13, 18, -3, 24),
    ],
    "rune": [
        (0, -0.019, -0.031, 0.812, 7, 11, 11, 1, 20),
        (0.1875, -0.016, -0.033, 0.806, 8, 12, 17, 6, 25),
        (0.34375, -0.036, -0.051, 0.801, 8, 14, 19, 2, 26),
        (0.5, -0.019, -0.065, 0.798, 10, 15, 20, 6, 24),
        (0.65625, 0.014, -0.055, 0.802, 9, 13, 18, 13, 23),
        (0.8125, -0.010, -0.035, 0.807, 8, 12, 17, 7, 25),
        (0.90625, -0.018, -0.028, 0.815, 7, 11, 13, 3, 23),
        (1, -0.019, -0.031, 0.812, 7, 11, 11, 1, 20),
    ],
}


def smooth(x):
    q = clamp(x)
    return q * q * (3 - 2 * q)


def shuttle(t):
    slide = smooth((t - 0.125) / 0.1875) - smooth((t - 0.3125) / 0.1875)
    lift = 1 - smooth(t / 0.125) + smooth((t - 0.5) / 0.125)
    push = smooth((t - 0.5625) / 0.1875) - smooth((t - 0.75) / 0.1875)
    q = rotation("z", 90) @ rotation("x", 180)
    r = SHUTTLE.lerp(CATCH, slide) + V((0, 0, LIFT * lift))
    return matrix(r, q), matrix(BEATER.lerp(BEAT, push), q)


def stroke(t):
    # Progress along the four legs of the kite, pausing at each point so
    # a tiny change in chisel pressure can accompany the new direction.
    marker = V(MARKS[0])
    for i, (a, b) in enumerate(zip(TIMES, TIMES[1:])):
        if a <= t <= b:
            marker = V(MARKS[i]).lerp(V(MARKS[i + 1]), smooth((t - a) / (b - a)))
    return DISK + marker.x * U + marker.y * VDEPTH


def engraving(t):
    lift = 0
    if t < TIMES[0] or t > TIMES[-1]:
        lift = sin(pi * ((t - TIMES[-1]) % 1) / (1 + TIMES[0] - TIMES[-1])) ** 2
    tip = stroke(t) + lift * (0.092 * TOP - 0.073 * U + 0.030 * VDEPTH)
    axis = (V((0.46, -0.318, -0.815)) + V((0.13, 0.02, 0.06)) * lift).normalized()
    x = V((1, 0, 0))
    x = (x - axis * x.dot(axis)).normalized()
    q = Matrix((x, axis, x.cross(axis))).transposed().to_quaternion()
    # Orbit the graver around its working point. The bevel keeps its
    # original inclination to the plate on all four cuts and on the lift.
    q = GRAVER_TURN @ q
    return matrix(tip - q @ CHISEL, q), matrix(TAB, TAB_TURN @ rotation("x", 180))


DIGITS = ("thumb", "index", "middle", "ring", "little")


def wrap(s,side,offset,widths,thumb):
    """Close the knuckles around the tool without scaling any phalanges."""
    d=1 if side=="R" else -1
    axis=rotation("y",-16 if d>0 else 193)
    palm=s.grip[side].copy()
    palm.translation+=axis @ V((0,0,-d*offset*.001))
    channels={}
    for digit in DIGITS:
        previous=palm
        for i in (1,2,3):
            name=f"{digit}.{i:02}.{side}"
            base=previous @ s.local[name]
            p=base.translation
            first=base.to_3x3() @ V((0,1,0))
            if digit=="thumb":
                x,y,z=thumb[i-1]
                aim=axis @ (V((x,y,z*d))*.001)
                target=(aim-p).normalized()
            else:
                radius=V((p.x,0,p.z)).normalized()
                tangent=V((-radius.z*d,0,radius.x*d))
                diameter=widths[DIGITS.index(digit)-1]*.001
                delta=math.atan(s.length[name]/diameter)
                target=tangent*math.cos(delta)-radius*math.sin(delta)
            turn=first.rotation_difference(target)
            previous=matrix(p,turn @ base.to_quaternion())
            channels[name]=base.inverted() @ previous
    return palm,channels


class Warding(Swing):
    def __init__(self, rig):
        super().__init__(rig)
        # Fit each rail to its own shaft. The offset, four curl diameters
        # and three successive thumb goals use millimetres in the palm frame.
        self.rune_grip = {}
        self.rune_digits = {}
        for side, fit in {
            "L": (1, (29, 44, 42, 39),
                  ((-29, 32, 7), (-17, 28, 27), (1, 22, 28))),
            "R": (5, (30, 44, 30, 29),
                  ((-30, 32, 7), (-17.5, 28, 28), (1, 22, 29))),
        }.items():
            self.rune_grip[side], channels = wrap(self, side, *fit)
            self.rune_digits.update(channels)

    def pose(self, kind, t):
        loom = kind == "ward"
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

        right, left = shuttle(t) if loom else engraving(t)
        x, y, z, hip, spine, pitch, yaw, gaze = curve(BODY[kind], t)
        world["root"] = self.rest["root"].copy()
        orient("pelvis", rotation("z", yaw * 0.34) @ rotation("x", hip), V((x, y, z)))
        orient("spine", rotation("z", yaw * 0.6) @ rotation("x", spine))
        chest = rotation("z", yaw) @ rotation("x", pitch) @ rotation("y", yaw * 0.14)
        orient("chest", chest)
        target_x = right.translation.x if loom else stroke(t).x
        look = clamp(target_x * (44 if loom else 80), -16, 12)
        # The brow and pale forelock partly hide the eyes in a high, side-on
        # camera. Carry the nod through the shoulders and lead with the chin
        # just as the tool lifts clear for the next pass.
        gaze -= (10 + 2.5 * (1 - sin(pi * t) ** 2)) if loom else (12 + 2 * cos(2 * pi * t))
        if not loom:
            look -= 5
        orient(
            "neck",
            rotation("z", yaw * 0.36 + look * 0.31) @ rotation("x", pitch * 0.61 + gaze * 0.39),
        )
        orient("head", rotation("z", look) @ rotation("x", gaze))
        for side, sign in [("R", -1), ("L", 1)]:
            s = "." + side
            ankle = V((sign * 0.15, -sign * 0.049, 0.112))
            chain("thigh" + s, "shin" + s, ankle, (sign * 0.255, -0.62, 0.474))
            orient("foot" + s, rotation("z", sign * (14 if sign > 0 else 21)))
            thrust = right if sign < 0 else left
            reach = clamp((-thrust.translation.y - 0.278) / 0.25)
            orient(
                "clavicle" + s,
                chest
                @ rotation("z", -sign * (8 + 9 * reach))
                @ rotation("y", -sign * (1 + 2 * reach)),
            )
            # The painter's grip on the tool and overhand grip on the bail
            # turn both thumbs away from the inner elbow. Keep the knuckles
            # on the same cylindrical shaft and the elbows outside the ribs.
            roll = (-146 if sign < 0 else -8) if loom else (50 if sign < 0 else -40)
            socket = thrust if loom else thrust @ rotation("x", 180).to_matrix().to_4x4()
            grasp = self.grip if loom else self.rune_grip
            palm = socket @ rotation("y", roll).to_matrix().to_4x4() @ grasp[side]
            pole = V((sign * 0.59, 0.1, 1.1))
            mid = self.rest["hand" + s].inverted() @ self.rest["middle.01" + s].translation
            finger = palm.to_3x3() @ mid.normalized()
            pole = pole.lerp(palm.translation - 0.46 * finger, 0.80 if loom else 0.94)
            chain("upper_arm" + s, "forearm" + s, palm.translation, pole)
            palm.translation = anchor("hand" + s)
            world["hand" + s] = palm
            world["weapon" + s] = thrust
        for key in self.names:
            if key in world:
                continue
            b = self.local[key]
            if key in self.digits:
                q = self.digits[key] if loom else self.rune_digits[key]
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
                                (0.013 if loom else 0.008) * sin(2 * pi * lag + 0.3 * col),
                                0.041 + (0.014 if loom else 0.009) * sin(pi * (t + 0.10)) ** 2,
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
