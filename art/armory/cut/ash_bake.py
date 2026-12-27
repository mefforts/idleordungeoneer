"""Build the optional Ash Fall slash on the existing 213-bone hero.
The source native library, rest pose and 21 actions are never saved over.
"""

from pathlib import Path
from math import pi
import bpy, json, math, hashlib, struct, base64, sys
from mathutils import Vector as V

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
from ash_pose import AshFall

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(parents=True, exist_ok=True)
scene = bpy.context.scene
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
assert len(rig.data.bones) == 213 and len(bpy.data.actions) == 21
source = Path(bpy.data.filepath)
sourceHash = hashlib.sha256(source.read_bytes()).hexdigest()
oldActions = sorted(a.name for a in bpy.data.actions)
for t in rig.animation_data.nla_tracks:
    t.mute = True
rig.animation_data.action = None
for p in rig.pose.bones:
    p.matrix_basis.identity()
    p.rotation_mode = "QUATERNION"
s = AshFall(rig)


def compact(values, scale=32767):
    result = [round(c * scale) for c in values]
    assert max(result) <= 32767 and min(result) >= -32768
    return struct.pack("<" + "h" * len(result), *result)


def b64(b):
    return base64.b64encode(b).decode("ascii")


def pack(tracks):
    offsets = []
    data = bytearray()
    for name, channels in tracks.items():
        for prop, values in channels.items():
            n = len(values)
            offsets.append([name, prop, n])
            data.extend(compact([q for v in values for q in v], 32767 if prop == "q" else 20000))
    return dict(bones=offsets, curves=b64(data))


def build_action(poses):
    action = bpy.data.actions.new("Ash Fall • crescent slash")
    action.use_fake_user = True
    rig.animation_data.action = action
    tracks = {}
    # Record translation and quaternion tracks only where they differ from
    # the armature rest. Parent-space bone matrices match the exported GLB.
    for key in s.names:
        pose = rig.pose.bones[key]
        base = s.local[key]
        inv = base.inverted()
        if key == "root":
            continue
        p = [v[key].translation for v in poses]
        q = [v[key].to_quaternion() for v in poses]
        for i in range(1, len(q)):
            if q[i].dot(q[i - 1]) < 0:
                q[i].negate()
        mt = {}

        def schedule(values, attribute, rest):
            def distance(a, b):
                return (a - b).length if attribute == "location" else 1 - abs(a.dot(b))

            if max(distance(v, rest) for v in values) < 0.000001:
                return
            static = max(distance(v, values[0]) for v in values) < 0.000001
            stride = (
                4
                if key.startswith("cloth.")
                else 2 if key.startswith(("index.", "middle.", "ring.", "little.", "thumb.")) else 1
            )
            indices = [0] if static else list(range(0, 65, stride))
            isrot = attribute == "rotation_quaternion"
            mt["q" if isrot else "p"] = [
                (values[i].x, values[i].y, values[i].z, values[i].w) if isrot else tuple(values[i])
                for i in indices
            ]
            for i in indices:
                delta = base.to_quaternion().inverted() @ values[i] if isrot else inv @ values[i]
                setattr(pose, attribute, delta)
                pose.keyframe_insert(data_path=attribute, frame=1 + i, group=key)

        schedule(p, "location", base.translation)
        schedule(q, "rotation_quaternion", base.to_quaternion())
        if mt:
            tracks[key] = mt
    assert tuple(action.frame_range) == (1.0, 65.0)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for curve in bag.fcurves:
                    for k in curve.keyframe_points:
                        k.interpolation = "LINEAR"
    rig.animation_data.action = None
    for p in rig.pose.bones:
        p.matrix_basis.identity()
    return action, tracks


poses = []
feet = []
wrists = []
lead = []
anglesMotion = []
edges = []
tips = []
angles = []
knuckles = []
for i in range(65):
    local, world = s.pose_cut(i)
    if i:
        anglesMotion.append(
            max(
                2
                * math.acos(min(1, abs(local[k].to_quaternion().dot(poses[-1][k].to_quaternion()))))
                * 180
                / pi
                for k in s.names
                if not k.startswith("cloth.")
            )
        )
    if 23 <= i <= 40:
        lead.append(world["foot.L"].translation)
    edges.append((world["weapon.R"].to_3x3() @ V((1, 0, 0))).normalized())
    poses.append(local)
    feet.append([world["foot." + side].translation for side in "RL"])
    tips.append(world["weapon.R"] @ V((0, 0.958, 0)))
    inv = world["weapon.R"].inverted()
    rings = []
    for finger in ("index", "middle", "ring", "little"):
        for j in range(1, 4):
            p = inv @ world[finger + ".0" + str(j) + ".R"].translation
            rings.append((p.x, p.y, p.z))
    knuckles.append(rings)
    for side in "RL":
        A, B, C, D = [
            world[k + "." + side].translation for k in ("upper_arm", "forearm", "hand", "middle.01")
        ]
        wrists.append((C - B).angle(D - C) * 180 / pi)
        angles.append((B - A).angle(C - B) * 180 / pi)
pin = max((v[q] - feet[0][q]).length for v in feet for q in range(1))
reach = max(max(vals)[0] for vals in s.error.values())
grip = max((V(v[i]) - V(knuckles[0][i])).length for v in knuckles for i in range(12))
reachSpan = max((p - q).length for p in tips for q in tips)
loop = max(
    max(abs(m[j][i] - poses[-1][k][j][i]) for i in range(4) for j in range(4))
    for k, m in poses[0].items()
)
print("CUT", pin, reach, grip, max(wrists), min(angles), max(angles), reachSpan, loop, flush=True)
plant = max((v - lead[0]).length for v in lead)
assert max(pin, plant, reach, grip, loop) < 0.00001
assert max(wrists) < 29 and min(angles) > 24 and max(angles) < 129 and max(anglesMotion) < 22
assert 0.12 < tips[28].z < 0.23 and -1.7 < tips[28].y < -1.51 and abs(tips[28].x) < 0.001
shear = min(edges[28].angle(tips[29] - tips[27]), edges[28].angle(tips[27] - tips[29])) * 180 / pi
assert shear < 26


action, tracks = build_action(poses)
script = pack(tracks)
assert all(n in bpy.data.actions for n in oldActions)
assert hashlib.sha256(source.read_bytes()).hexdigest() == sourceHash
bpy.data.libraries.write(str(out / "Ash-Fall.blend"), {action}, fake_user=True, compress=True)
js = (
    (here / "cut_player.js")
    .read_text()
    .replace("/*BAKED_CUT*/null", json.dumps(script, separators=(",", ":")))
)
(out / "sword-cut.js").write_text(js)
report = dict(
    sourceSha256=sourceHash,
    originalClips=len(oldActions),
    bones=len(s.names),
    frames=len(poses),
    channels=len(script["bones"]),
    bytes=len(js.encode()),
    maxReachError=reach,
    bootDrift=pin,
    forwardPlantDrift=plant,
    contactFrame=29,
    contactMs=380 * 28 / 64,
    contactTip=list(tips[28]),
    angleToVelocity=shear,
    maxJointStepDegrees=max(anglesMotion),
    maxWristAngle=max(wrists),
    elbowAngles=[min(angles), max(angles)],
    socketDrift=grip,
    tipExcursion=reachSpan,
    loopError=loop,
)
(out / "audit.json").write_text(json.dumps(report, indent=2) + "\n")
print("ASH FALL", report, flush=True)
