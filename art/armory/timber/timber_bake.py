"""Bake an independent Timber Stations control rig from Iron-Vigil.blend.
The original rig may also be supplied from Oathbound-Armory.blend.
No source actions, meshes or external texture files are modified.
"""

import json, math, sys
from mathutils import Vector as V
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from timber_tools import sculpt
from timber_motion import Timber, rotation, FEED, SHAFT, START, END, LENGTH, LEFT, THICKNESS

KINDS = {"wood": "coppice split", "fletch": "shave the shaft"}
NAMES = {"wood": "bearded axe", "fletch": "fletcher's knife"}

from station_bake import bake


def gl(point):
    # Right-handed Y-up coordinates as in the Oathbound runtime skeleton.
    return [round(q, 7) for q in rotation("x", -90) @ V(point)]


def pose_error(first, last):
    return max(
        abs(first[label][r][c] - last[label][r][c])
        for label in first
        for r in range(4)
        for c in range(4)
    )


def validate(kind, s, tool):
    poses = []
    sockets = []
    impacts = []
    feet = []
    low = []
    high = []
    grip = []
    travel = []
    minimum_elbow = 180
    maximum_wrist = 0
    # Half-frame arm solves keep the second palm on the shaft in the fast part of the cut.
    rate = 128 if kind == "wood" else 64
    for frame in range(rate + 1):
        t = frame / rate
        local, world = s.pose(kind, t)
        poses.append(local)
        socket = world["weapon.R"]
        sockets.append(socket)
        tip = socket @ V(tool.tip)
        impacts.append(tip)
        pts = [socket @ v for v in tool.pos]
        low.append(min(v.z for v in pts))
        high.append(max(v.z for v in pts))
        feet.append([world["foot." + side].translation for side in "RL"])
        for side in "LR":
            a, b, c = [world[n + "." + side].translation for n in ("upper_arm", "forearm", "hand")]
            palm = s.rest["hand." + side].inverted() @ s.rest["middle.01." + side].translation
            u = world["hand." + side].to_3x3() @ palm.normalized()
            minimum_elbow = min(minimum_elbow, math.degrees((a - b).angle(c - b)))
            maximum_wrist = max(maximum_wrist, math.degrees((c - b).angle(u)))
        if kind == "wood":
            guide = socket.inverted() @ world["weapon.L"].translation
            assert 0.094 < guide.y < 0.237
            grip.append(math.hypot(guide.x, guide.z))
        else:
            grip.append((world["weapon.L"].translation - LEFT).length)
            if START <= t <= END:
                q = (t - START) / (END - START)
                marker = SHAFT + FEED * (LENGTH * q * q * (3 - 2 * q)) + V((0, 0, THICKNESS))
                travel.append((tip - marker).length)
                # Confirm no second part of the steel bites deeper into the shaft.
                assert (
                    min((p - SHAFT - FEED * (p - SHAFT).dot(FEED)).length for p in pts)
                    >= THICKNESS - 0.0005
                )
    boot_drift = max((p[q] - feet[0][q]).length for p in feet for q in range(2))
    closure = pose_error(poses[0], poses[-1])
    assert boot_drift < 0.00001 and max(grip) < 0.00001 and closure < 0.0001
    if kind == "wood":
        assert min(range(rate + 1), key=lambda i: impacts[i].z) == 80
        assert abs(min(low) - impacts[80].z) < 0.0001
        contact = dict(
            phase=0.625,
            point=gl(impacts[80]),
            tangent=gl(
                sockets[80].to_3x3()
                @ V((0, math.cos(math.radians(-9)), math.sin(math.radians(-9))))
            ),
            normal=gl(sockets[80].to_3x3() @ V((1, 0, 0))),
        )
    else:
        assert len(travel) == 25 and max(travel) < 0.00001
        q = sockets[20].to_3x3()
        contact = dict(
            start=START,
            end=END,
            fromPoint=gl(impacts[20]),
            toPoint=gl(impacts[44]),
            tangent=gl(q @ V((0, 1, 0))),
            normal=gl(q @ V((-1, 0, 0))),
            shaftOrigin=gl(SHAFT),
            shaftAxis=gl(FEED),
            shaftRadius=THICKNESS,
            grip=gl(LEFT),
            easing="smoothstep",
        )
    return poses, dict(
        contact=contact,
        top=max(high),
        bottom=min(low),
        bootDrift=boot_drift,
        guideError=max(grip),
        contactError=max(travel, default=0),
        loopError=closure,
        minimumElbow=minimum_elbow,
        maximumWrist=maximum_wrist,
    )


if __name__ == "__main__":
    bake("timber", Timber, sculpt, KINDS, NAMES, validate)
