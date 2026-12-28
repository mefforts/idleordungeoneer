"""Bake the silk shuttle and rune graver on the shared Iron Vigil rig."""

import math, sys
from pathlib import Path
from mathutils import Vector as V

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
sys.path.insert(0, str(here.parent / "timber"))
from warding_motion import (
    Warding,
    rotation,
    SHUTTLE,
    CATCH,
    BEATER,
    BEAT,
    LIFT,
    DISK,
    TOP,
    U,
    VDEPTH,
    TAB,
    TAB_AXIS,
    MARKS,
    TIMES,
    stroke,
    shuttle,
)
from warding_tools import sculpt
from station_bake import bake

KINDS = {"ward": "pass and beat", "rune": "inscribe the kite"}
NAMES = {"ward": "swallow shuttle", "rune": "star graver"}


def contact_ledger(kind):
    if kind == "ward":
        return dict(
            referencePhase=0.3125,
            referenceFrame=21,
            frame=dict(origin=gl(SHUTTLE), normal=[0, 1, 0], u=[1, 0, 0], v=[0, 0, 1]),
            shuttle=dict(
                fromPoint=gl(SHUTTLE),
                toPoint=gl(CATCH),
                axis=[1, 0, 0],
                phases=[0.125, 0.3125, 0.5],
                liftPhases=[0.5, 0.625, 1, 1.125],
                lift=LIFT,
                tip=0.207,
                heel=-0.102,
            ),
            beater=dict(
                fromPoint=gl(BEATER),
                toPoint=gl(BEAT),
                axis=[1, 0, 0],
                phases=[0.5625, 0.75, 0.9375],
            ),
            easing="smoothstep",
        )
    return dict(
        referencePhase=0.5,
        referenceFrame=33,
        frame=dict(origin=gl(DISK), normal=gl(TOP), u=gl(U), v=gl(VDEPTH)),
        radius=0.143,
        thickness=0.020,
        grip=gl(TAB),
        gripAxis=gl(TAB_AXIS),
        pointsUV=MARKS,
        phases=TIMES,
        points=[gl(stroke(t)) for t in TIMES],
        easing="smoothstep",
    )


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
    feet = []
    grip = []
    low = []
    high = []
    straight = []
    bend = 180
    wrist = 0
    clearance = 10
    for i in range(129):
        t = i / 128
        local, world = s.pose(kind, t)
        poses.append(local)
        right = world["weapon.R"]
        left = world["weapon.L"].translation
        point = right @ V(tool.tip)
        pts = [right @ v for v in tool.pos]
        low.append(min(v.z for v in pts))
        high.append(max(v.z for v in pts))
        feet.append([world["foot." + side].translation for side in "LR"])
        if kind == "ward":
            a, b = shuttle(t)
            grip.append((b.translation - left).length)
            straight.append((point - a @ V(tool.tip)).length)
            if t >= 0.625:
                clearance = min(clearance, min(p.z - BEATER.z for p in pts))
        else:
            grip.append((TAB - left).length)
            if TIMES[0] <= t <= TIMES[-1]:
                straight.append((point - stroke(t)).length)
                clearance = min(clearance, min((p - DISK).dot(TOP) for p in pts))
        for side in "LR":
            a, b, c = [world[n + "." + side].translation for n in ("upper_arm", "forearm", "hand")]
            palm = s.rest["hand." + side].inverted() @ s.rest["middle.01." + side].translation
            forward = world["hand." + side].to_3x3() @ palm.normalized()
            bend = min(bend, math.degrees((a - b).angle(c - b)))
            wrist = max(wrist, math.degrees((c - b).angle(forward)))
    drift = max((p[q] - feet[0][q]).length for p in feet for q in (0, 1))
    closure = pose_error(poses[0], poses[-1])
    assert drift < 0.00001 and max(grip) < 0.00001 and max(straight) < 0.00001
    assert closure < 0.0001 and clearance > -0.0001
    assert bend > 37 and wrist < 35
    return poses, dict(
        contact=contact_ledger(kind),
        top=max(high),
        bottom=min(low),
        bootDrift=drift,
        guideError=max(grip),
        contactError=max(straight),
        loopError=closure,
        minimumElbow=bend,
        maximumWrist=wrist,
        minimumClearance=clearance,
    )


if __name__ == "__main__":
    bake("warding", Warding, sculpt, KINDS, NAMES, validate)
