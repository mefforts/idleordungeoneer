"""Ash Fall native low sword lunge in common Blender meters."""

import math, sys
from math import pi, sin, cos, sqrt, radians
from pathlib import Path
from mathutils import Vector as V, Quaternion as Q, Matrix

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "watch"))
from sword_pose import BladeWatch, basis, rotation, matrix, clamp
from labor_motion import curve

# Hip center, hip yaw, chest pitch, chest yaw, chest bank, gaze pitch.
BODY = [
    (0, 0.018, -0.023, 0.795, -16, 12, -30, -5, -7),
    (9, -0.022, 0.008, 0.768, -24, 9, -43, -7, -3),
    (13, -0.032, -0.018, 0.746, -21, 11, -46, -10, 1),
    (20, -0.019, -0.114, 0.712, -7, 23, -29, -12, 9),
    (24, -0.009, -0.189, 0.657, 5, 35, -4, -9, 17),
    (28, 0.008, -0.255, 0.566, 14, 49, 18, -4, 23),
    (33, 0.024, -0.263, 0.568, 19, 45, 39, 5, 21),
    (39, 0.039, -0.217, 0.638, 13, 34, 48, 10, 15),
    (46, 0.034, -0.148, 0.704, 4, 23, 35, 6, 9),
    (52, 0.032, -0.081, 0.753, -6, 19, 9, 3, 3),
    (58, 0.027, -0.041, 0.786, -13, 14, -15, -2, -4),
    (64, 0.018, -0.023, 0.795, -16, 12, -30, -5, -7),
]
# Grip position, blade bearing/elevation, roll about the blade, elbow pole.
# fmt: off
PATH=[
 (0,-0.426122,-0.259983,1.062578,-75.487359,53.317644,-114.026968,-0.380588,0.039641,1.107172),
 (1,-0.426974,-0.258644,1.06548,-75.872672,53.425728,-115.051927,-0.383697,0.041682,1.10843),
 (2,-0.42824,-0.256507,1.072636,-77.006799,53.642019,-118.659145,-0.390149,0.045872,1.11027),
 (3,-0.431023,-0.252971,1.083067,-78.616422,53.968184,-122.692683,-0.398817,0.051432,1.112563),
 (4,-0.436116,-0.247954,1.095317,-80.467708,54.422712,-126.229984,-0.408829,0.05784,1.115394),
 (5,-0.443762,-0.241796,1.108078,-82.415781,55.0025,-129.057949,-0.41953,0.064668,1.118876),
 (6,-0.453763,-0.23507,1.120393,-84.382935,55.672467,-131.23572,-0.430442,0.071497,1.123025),
 (7,-0.465697,-0.228396,1.131637,-86.329093,56.372173,-132.891578,-0.441258,0.077911,1.127731),
 (8,-0.479165,-0.22232,1.141436,-88.239258,57.025752,-134.156101,-0.451849,0.083528,1.132798),
 (9,-0.493946,-0.217241,1.149635,-90.131897,57.54675,-135.149792,-0.462249,0.088038,1.138033),
 (10,-0.510501,-0.213486,1.155823,-92.064571,57.871962,-136.018195,-0.473871,0.091116,1.142131),
 (11,-0.528878,-0.211263,1.160156,-94.128797,57.90519,-136.807745,-0.486927,0.092503,1.144883),
 (12,-0.548108,-0.21087,1.16335,-96.319352,57.542585,-137.425781,-0.499686,0.091832,1.147529),
 (13,-0.566804,-0.213039,1.16575,-98.422002,56.729096,-137.735387,-0.510586,0.08834,1.150912),
 (14,-0.584134,-0.219106,1.166653,-100.041756,55.440662,-137.66235,-0.520501,0.08091,1.154116),
 (15,-0.599304,-0.230907,1.164702,-100.723756,53.561473,-137.156399,-0.530652,0.068151,1.155589),
 (16,-0.61095,-0.250363,1.158696,-100.118112,50.814649,-136.151651,-0.540236,0.048438,1.154614),
 (17,-0.618083,-0.278749,1.147613,-98.193936,46.994348,-134.693677,-0.548637,0.020541,1.150314),
 (18,-0.619853,-0.316463,1.13072,-95.24162,42.1134,-132.957044,-0.555326,-0.016126,1.141627),
 (19,-0.615021,-0.363427,1.107208,-91.586986,36.301806,-131.198128,-0.559652,-0.061732,1.127228),
 (20,-0.601462,-0.419416,1.075956,-87.324474,29.631626,-129.704886,-0.560567,-0.116334,1.105615),
 (21,-0.575856,-0.483944,1.035831,-82.260642,22.033766,-128.77758,-0.555322,-0.180137,1.075594),
 (22,-0.534649,-0.555419,0.986917,-76.180739,13.606608,-128.74822,-0.539667,-0.252778,1.037451),
 (23,-0.475359,-0.630154,0.930335,-68.947248,4.788895,-129.976835,-0.511149,-0.332072,0.99215),
 (24,-0.396226,-0.701697,0.867603,-60.213064,-4.029039,-132.640324,-0.469961,-0.413887,0.940317),
 (25,-0.297141,-0.760403,0.800818,-49.152545,-12.790901,-136.598594,-0.419875,-0.49289,0.88032),
 (26,-0.181012,-0.796268,0.737998,-34.992935,-21.524011,-141.330491,-0.362607,-0.565304,0.815253),
 (27,-0.059758,-0.803808,0.695132,-18.889705,-29.159291,-146.787209,-0.297612,-0.626072,0.757418),
 (28,0.044282,-0.791345,0.689611,-3.605493,-33.55875,-155.081377,-0.230619,-0.667687,0.726053),
 (29,0.124403,-0.77468,0.71932,10.973411,-35.704371,-164.784938,-0.169188,-0.6972,0.721449),
 (30,0.182115,-0.762439,0.761886,26.279518,-37.209387,-173.572408,-0.116747,-0.726179,0.727481),
 (31,0.222597,-0.745312,0.813902,40.289423,-37.158933,-178.041918,-0.071194,-0.754962,0.740745),
 (32,0.255294,-0.726594,0.854737,51.017929,-37.219942,-177.721429,-0.02585,-0.782502,0.757713),
 (33,0.283184,-0.703303,0.882662,59.239683,-36.61245,-174.391125,0.01975,-0.804398,0.775447),
 (34,0.307801,-0.673305,0.904286,65.310082,-35.312565,-169.851494,0.064276,-0.813933,0.797026),
 (35,0.330593,-0.637682,0.925268,69.519094,-33.740164,-165.621283,0.104677,-0.807527,0.824053),
 (36,0.351153,-0.600791,0.947274,72.434668,-32.357316,-162.732068,0.137747,-0.788179,0.8522),
 (37,0.368479,-0.566598,0.971091,74.624175,-31.441056,-161.507058,0.161223,-0.760179,0.878319),
 (38,0.38179,-0.537367,0.99577,76.315748,-30.95962,-161.754402,0.175209,-0.727845,0.900265),
 (39,0.390666,-0.511597,1.018215,77.239795,-30.668777,-163.077888,0.182072,-0.694643,0.916676),
 (40,0.394942,-0.487628,1.037817,77.113127,-30.430364,-164.803774,0.182665,-0.661794,0.929993),
 (41,0.394551,-0.464466,1.055108,75.964231,-30.16135,-166.214952,0.177069,-0.629848,0.943732),
 (42,0.389665,-0.442866,1.069241,74.141203,-29.694442,-166.630895,0.166417,-0.600773,0.958075),
 (43,0.380526,-0.423491,1.079704,71.773683,-28.872336,-165.832928,0.151536,-0.576431,0.972844),
 (44,0.367663,-0.407439,1.085553,68.813642,-27.513155,-163.682713,0.132826,-0.557986,0.987585),
 (45,0.35199,-0.395976,1.085602,65.106108,-25.452285,-160.116805,0.110556,-0.545421,1.001849),
 (46,0.334357,-0.39,1.079326,60.67387,-22.635635,-155.293829,0.085169,-0.537453,1.015299),
 (47,0.314442,-0.388699,1.06862,55.688793,-19.21687,-149.814076,0.056387,-0.530961,1.029004),
 (48,0.291012,-0.391389,1.056355,50.434222,-15.429363,-144.225193,0.023524,-0.522471,1.043303),
 (49,0.262665,-0.397825,1.044694,45.019567,-11.447227,-138.904713,-0.013982,-0.510195,1.056584),
 (50,0.228496,-0.406749,1.03439,39.14313,-7.320306,-134.094505,-0.056367,-0.493019,1.067677),
 (51,0.188322,-0.41708,1.025317,32.49533,-3.131573,-129.892909,-0.102795,-0.470311,1.076258),
 (52,0.142751,-0.427695,1.017067,25.046697,0.870884,-126.294256,-0.150873,-0.441883,1.082626),
 (53,0.092957,-0.436715,1.009717,16.865884,4.336549,-123.217971,-0.197194,-0.406968,1.088202),
 (54,0.040412,-0.442629,1.003447,7.950798,7.026096,-120.618468,-0.238336,-0.366133,1.093722),
 (55,-0.013552,-0.44535,0.998366,-1.736031,9.025426,-118.542306,-0.272291,-0.322222,1.098508),
 (56,-0.068012,-0.444661,0.995031,-11.809834,10.81661,-117.059278,-0.298804,-0.277891,1.101956),
 (57,-0.122221,-0.438517,0.993982,-21.582459,13.218682,-116.216508,-0.319668,-0.233817,1.103424),
 (58,-0.175635,-0.424521,0.995554,-30.929855,17.127316,-115.986394,-0.337461,-0.188496,1.102579),
 (59,-0.228741,-0.402054,1.000916,-40.248215,22.943797,-116.199189,-0.35284,-0.14026,1.10109),
 (60,-0.282283,-0.372864,1.011306,-49.679279,30.305058,-116.563642,-0.365276,-0.090779,1.101024),
 (61,-0.334845,-0.339739,1.026167,-58.821062,38.254184,-116.699958,-0.374546,-0.044265,1.102783),
 (62,-0.380748,-0.305537,1.041955,-67.013235,45.575605,-116.219293,-0.379951,-0.004463,1.105231),
 (63,-0.413516,-0.276262,1.055214,-73.070784,51.014956,-115.05533,-0.381815,0.024646,1.107156),
 (64,-0.42686,-0.260166,1.062535,-75.544428,53.356482,-114.094072,-0.381205,0.039432,1.107626),
]
# fmt: on
# Front foot step and instep loft.
STEP = [
    (0, 0, 0),
    (9, 0, 0),
    (16, 0.37, 0.091),
    (23, 1, 0),
    (38, 1, 0),
    (43, 1, 0),
    (52, 0.44, 0.059),
    (59, 0, 0),
    (64, 0, 0),
]
# Counterweight free hand.
FREE = [
    (0, 0.29, -0.626, 1.28),
    (12, 0.224, -0.661, 1.39),
    (20, 0.396, -0.589, 1.34),
    (24, 0.569, -0.361, 1.24),
    (28, 0.627, -0.204, 1.19),
    (35, 0.638, -0.027, 1.15),
    (42, 0.613, 0.147, 1.19),
    (50, 0.617, -0.039, 1.20),
    (57, 0.436, -0.393, 1.19),
    (64, 0.29, -0.626, 1.28),
]


class AshFall(BladeWatch):
    def pose_cut(self, frame):
        # Spend more of the 380 ms in the loaded swing; the center is 28/64.
        i = curve(
            [
                (0, 0),
                (10, 13),
                (18, 21),
                (24, 25.45),
                (28, 28),
                (34, 32.74),
                (42, 43.71),
                (48, 50.24),
                (57, 57.62),
                (62, 62.43),
                (64, 64),
            ],
            frame,
        )[0]
        endpoint = clamp(min(i, 64 - i) / 6)
        endpoint = endpoint * endpoint * (3 - 2 * endpoint)
        # Recover the exact Ash Branch stance and unchanged glove/haft transform.
        reference, guard = super().pose(0, (-0.59, -0.13, 0.8), -119)
        if endpoint == 0:
            return reference, guard
        world = {None: Matrix.Identity(4)}

        def parent(key):
            return world[self.parents[key]]

        def anchor(key):
            return parent(key) @ self.local[key].translation

        def orient(key, q, pos=None):
            world[key] = matrix(anchor(key) if pos is None else pos, q @ self.rest[key].to_quaternion())

        def point(key, target, roll=0):
            delta = (target - anchor(key)).normalized()
            q = (self.rest[key].to_3x3() @ V((0, 1, 0))).rotation_difference(delta)
            orient(key, Q(delta, roll) @ q)

        def chain(start, mid, end, pole):
            shoulder = anchor(start)
            axis = end - shoulder
            reach = axis.length
            axis.normalize()
            u, v = self.length[start], self.length[mid]
            length = clamp(reach, abs(u - v) + 0.003, u + v - 0.001)
            self.error[start].append((abs(length - reach), "cut", i))
            along = (u * u - v * v + length * length) / (2 * length)
            b = V(pole) - shoulder
            b -= axis * b.dot(axis)
            elbow = shoulder + axis * along + b.normalized() * sqrt(max(1e-7, u * u - along * along))
            point(start, elbow)
            inherited = world[start].to_quaternion() @ self.rest[start].to_quaternion().inverted()
            forward = inherited @ (self.rest[mid].to_3x3() @ V((0, 1, 0)))
            swing = forward.rotation_difference((shoulder + axis * length - elbow).normalized())
            orient(mid, swing @ inherited)

        x, y, z, hip, pitch, yaw, bank, head = curve(BODY, i)
        step, loft = curve(STEP, i)
        sway = sin(pi * i / 64) ** 2
        world["root"] = self.rest["root"].copy()
        orient("pelvis", rotation("z", hip) @ rotation("x", pitch * 0.45), V((x, y, z)))
        orient("spine", rotation("z", hip * 0.45 + yaw * 0.55) @ rotation("x", pitch * 0.70))
        chest = rotation("z", yaw) @ rotation("x", pitch) @ rotation("y", bank)
        orient("chest", chest)
        orient("neck", rotation("z", yaw * 0.58) @ rotation("x", pitch * 0.64))
        orient("head", rotation("z", yaw * 0.18) @ rotation("x", head) @ rotation("y", -bank * 0.5))
        for side, sign in [("R", -1), ("L", 1)]:
            sf = "." + side
            R = sign < 0
            ankle = (
                V((-0.252, 0.190, 0.112))
                if R
                else V((0.187 - 0.067 * step, -0.203 - 0.315 * step, 0.112 + loft))
            )
            chain("thigh" + sf, "shin" + sf, ankle, (sign * (0.46 if R else 0.34), -0.95, 0.46))
            orient("foot" + sf, rotation("z", -31 if R else 8 - 4 * step) @ rotation("x", -loft * 2.5))
            clav = (
                chest
                @ rotation("z", (11 * sway - 2 if R else -12 + 24 * sway))
                @ rotation("y", -sign * (0.6 if R else 5.9))
            )
            orient("clavicle" + sf, clav)
            if R:
                # A tiny cross-body correction centers the forged point over the aim ray.
                hx, hy, hz, az, el, ro, px, py, pz = curve(PATH, i)
                az += 0.426 * math.exp(-(((i - 28) / 4.5) ** 2))
                a = radians(az)
                b = radians(el)
                direction = V((sin(a) * cos(b), -cos(a) * cos(b), sin(b)))
                axis = V((cos(a), sin(a), 0))
                steel = basis(axis, direction) @ rotation("y", -ro)
                target = matrix(V((hx, hy, hz)), steel)
                palm = target @ rotation("y", -119).to_matrix().to_4x4() @ self.grip["R"]
                pole = (px, py, pz)
            else:
                wrist = V(curve(FREE, i))
                shoulder = anchor("upper_arm.L")
                offset = V((0.03, 0.06, -0.61))
                offset = offset.lerp(V((0.54, 0.22, -0.5)), clamp((i - 52) / 12) ** 2)
                pole = V((0.68, 0.03, 0.89)).lerp(shoulder + offset, clamp(i / 12))
            if R:
                chain("upper_arm" + sf, "forearm" + sf, palm.translation, pole)
                target.translation += anchor("hand.R") - palm.translation
                palm.translation = anchor("hand.R")
            else:
                chain("upper_arm" + sf, "forearm" + sf, wrist, pole)
                wrist = anchor("hand.L")
                line = (wrist - world["forearm.L"].translation).normalized()
                out = (line + V((-0.19, 0.02, 0.14 - 0.33 * sway))).normalized()
                index = self.rest["index.01.L"].translation
                pinky = self.rest["little.01.L"].translation
                mid = self.rest["middle.01.L"].translation
                relative = basis(mid - self.rest["hand.L"].translation, index - pinky)
                desired = basis(out, (0.46 - 0.44 * sway, -0.16, 0.78))
                palm = matrix(
                    wrist, desired @ relative.inverted() @ self.rest["hand.L"].to_quaternion()
                )
                target = palm @ self.local["weapon.L"]
            world["hand" + sf] = palm
            world["weapon" + sf] = target
        for key in self.names:
            if key in world:
                continue
            p = reference[key]
            o = parent(key) @ p
            if key.startswith("cloth."):
                row, col = [int(n) for n in key.split(".")[-2:]]
                cape = self.parents[key] == "chest"
                ribbon = "stream" in key
                w = clamp(row / (3 if ribbon else 5 if cape else 4))
                lag = i - w * (11 if ribbon else 7) + 0.33 * col
                base = anchor(key)
                if cape:
                    # Waist, cape and scarf each carry a separate damped delay along the hem.
                    _, _, _, _, last_pitch, last_yaw, last_bank, _ = curve(BODY, clamp(lag, 0, 64))
                    v = self.rest[key].translation - self.rest["chest"].translation
                    turn = (
                        rotation("z", last_yaw * (1 - 0.34 * w))
                        @ rotation("x", last_pitch * (1 - 0.58 * w))
                        @ rotation("y", last_bank * 0.47)
                    )
                    flow = (last_yaw - yaw) * 0.0021
                    late = sin(pi * clamp(lag / 64)) ** 2
                    wave = sin(0.196 * lag + 0.29 * col - 0.53 * w)
                    gust = V(
                        (
                            flow + 0.041 * wave,
                            0.084 + 0.226 * late + 0.042 * wave,
                            0.041 + 0.083 * late + 0.034 * cos(0.27 * lag + 0.2 * col),
                        )
                    )
                    if ribbon:
                        gust += V(
                            (
                                0.179 * cos(0.155 * lag) + 0.094 * wave,
                                0.063 * late,
                                0.178 * wave - 0.103 * late,
                            )
                        )
                    rest = world["chest"].translation + turn @ v + gust * w
                    o.translation = base.lerp(rest, w)
                else:
                    side = "L" if "L" in key else "R"
                    sign = 1 if side == "L" else -1
                    knee, thigh = [world[k + "." + side].translation for k in ("shin", "thigh")]
                    t = clamp((thigh.z - base.z) / max(0.1, thigh.z - knee.z))
                    bone = thigh.lerp(knee, t)
                    if "front" in key:
                        base.y += min(0, bone.y - 0.122 - base.y) * clamp(w * 2.1)
                        base.z += w * (0.021 + 0.024 * step if side == "L" else 0.011)
                    else:
                        base.x += sign * max(0, abs(bone.x) + 0.068 - abs(base.x)) * clamp(w * 2.1)
                        base.y += w * (sign * 0.017 + 0.054 * sway)
                    base.x += sign * w * (0.016 + 0.012 * sin(lag * 0.22))
                    # Lift the leading tabard over the bent leg; the last row falls over the knee.
                    if side == "L" and "front" in key and row:
                        alpha = math.atan2(thigh.y - knee.y, thigh.z - knee.z)
                        normal = V((0, -cos(alpha), sin(alpha)))
                        rest = self.rest[key].translation
                        front = thigh.lerp(knee, (0, 0.20, 0.52, 0.84, 1.04)[row]) + normal * (
                            0.14 + 0.01 * step
                        )
                        front.x += rest.x - (0.096, 0.117, 0.154, 0.191, 0.212)[row] + 0.05 * w
                        front.y -= 0.033 * w
                        if row == 4:
                            front += V((0.011, -0.04, -0.053))
                        base = base.lerp(front, step)
                        turn = rotation("x", -math.degrees(alpha) * (1 if row < 4 else 0.50))
                        adjusted = turn @ self.rest[key].to_quaternion()
                        o = o.lerp(matrix(base, adjusted), step)
                    o.translation = base
            if key in self.digits and key.endswith(".L"):
                digit, segment, _ = key.split(".")
                amount = {"index": 0.07, "middle": 0.20, "ring": 0.29, "little": 0.39, "thumb": 0.19}[
                    digit
                ]
                q = Q().slerp(
                    self.digits[key].to_quaternion(),
                    amount + 0.13 * sway + 0.066 * sin(i * 0.14 - 0.52 * int(segment)),
                )
                if segment == "01":
                    ang = {"index": -9, "middle": -2, "ring": 5, "little": 13, "thumb": -5}[digit]
                    q = rotation("z", ang * (1 + 0.32 * sway)) @ q
                o = parent(key) @ self.local[key] @ q.to_matrix().to_4x4()
            world[key] = o
        local = {k: parent(k).inverted() @ world[k] for k in self.names}
        if endpoint < 1:
            for key in self.names:
                if key.startswith(("thigh.", "shin.", "foot.")) or key in ("pelvis", "root"):
                    continue
                local[key] = reference[key].lerp(local[key], endpoint)
            for key in self.names:
                world[key] = parent(key) @ local[key]
        return local, world
