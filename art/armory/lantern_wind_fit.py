"""Replay the actual browser wind offsets on the native Wayfarer.
The chest owns every stream control, so the six parent-space translation
deltas commute with linear skinning. Check the resulting full triangles
against the moving sleeve, shoulder, rear cape and the other scarf end.
Run tests/travel-wind.cjs first. Its output directory is the argument.
"""

import bpy, json, sys
from mathutils.bvhtree import BVHTree
from pathlib import Path

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(exist_ok=True, parents=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
scene = bpy.context.scene
assert len(bpy.data.actions) == 21
for track in rig.animation_data.nla_tracks:
    track.mute = True
for work in ("watch/Ash-Branch.blend", "cut/Ash-Fall.blend", "labor/Iron-Vigil.blend"):
    file = Path(__file__).resolve().parent / work

    with bpy.data.libraries.load(str(file)) as (source, target):
        target.actions = list(source.actions)
assert len(bpy.data.actions) == 25


def piece(tag):
    return next(
        o for o in bpy.data.objects if tag in o.name and o.get("asset_set") in ("wayfarer", "base")
    )


tails = [piece("Wayfarer scarf " + side) for side in ("L", "R")]
blocks = [
    piece("L forged crown"),
    piece("Continuous sleeve L"),
    piece("wayfarer cloak • double-sided tailored textile"),
]

import numpy as np


def active(a):
    label = a.name.split(" • ")[1]
    return (
        label.endswith(" stance")
        or label.endswith(" advance")
        or label in ("forward", "drawn weapon")
    ) and not a.name.startswith("Idle •")


motion = json.loads((out / "motion.json").read_text())
channels = list(motion["forward"][0].keys())
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_viewport = o not in tails + blocks
for o in [rig] + tails + blocks:
    o.hide_viewport = False
    o.hide_set(False)


def bulk(o):
    return np.array(
        [
            [
                sum(g.weight for g in v.groups if o.vertex_groups[g.group].name == key)
                for key in channels
            ]
            for v in o.data.vertices
        ]
    )


weights = [bulk(o) for o in tails]
faces = [[tuple(f.vertices) for f in o.data.polygons] for o in tails]
snags = []
excursions = {}
trials = 0
for a in bpy.data.actions:
    if not active(a):
        continue
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    lo, hi = map(int, a.frame_range)
    gait = "forward" if a.name.endswith(("advance", "forward")) else "drawn weapon"
    sweep = motion[gait]
    wind = []
    for f in range(lo, hi + 1):
        scene.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        basis = np.array(rig.evaluated_get(deps).pose.bones["chest"].matrix.to_3x3())
        obstacles = [BVHTree.FromObject(o, deps) for o in blocks]
        p = []
        for panel in tails:
            points = np.empty((len(panel.data.vertices) * 3,), dtype=np.float32)
            panel.evaluated_get(deps).data.vertices.foreach_get("co", points)
            p.append(points.reshape((-1, 3)))
        for off in (0, 133):
            k = (f * 7 + off) % len(sweep)
            delta = np.array([sweep[k][c] for c in channels]) @ basis.T
            atlas = []
            for i, panel in enumerate(tails):
                q = weights[i] @ delta
                if i == 0:
                    wind.append(float(q[(41 * 17) + 9, 2]))
                cloth = BVHTree.FromPolygons((p[i] + q).tolist(), faces[i])
                atlas.append(cloth)
                for body, b in zip(blocks, obstacles):
                    contact = cloth.overlap(b)
                    if contact:
                        high = max((v % 782) // 17 for j, _ in contact for v in faces[i][j])
                        snags.append((a.name, f, k, i, body.name, high, len(contact)))
            crosses = atlas[0].overlap(atlas[1])
            if crosses:
                high = max((v % 782) // 17 for j, _ in crosses for v in faces[0][j])
                if high > 15:
                    snags.append((a.name, f, k, 0, "other scarf", high, len(crosses)))
            trials += 1
    excursions[a.name] = max(wind) - min(wind)
    print(
        "SWEEP", a.name, len(wind), round(max(wind) - min(wind), 4), "snags", len(snags), flush=True
    )
print("UNCLEAR", len(snags), snags[:6])
(out / "clearance.json").write_text(
    json.dumps({"samples": trials, "contacts": snags, "excursions": excursions}, indent=2) + "\n"
)
assert len(excursions) == 12 and trials == 920
assert all(0.025 < d < 0.09 for d in excursions.values())
assert not snags
