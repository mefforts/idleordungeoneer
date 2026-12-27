"""Measure tail motion from actual Blender evaluated vertices, in chest space.
Keep the original action tracks untouched. Run on a disposable scene."""

from pathlib import Path
import bpy, sys, json, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

out = Path(sys.argv[sys.argv.index("--") + 1])
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
scene = bpy.context.scene
for track in rig.animation_data.nla_tracks:
    track.mute = True
tails = [o for o in bpy.data.objects if o.name.startswith("Wayfarer scarf ")]
wrap = next(o for o in bpy.data.objects if "stormfold mantle" in o.name)
assert len(tails) == 2 and rig.get("lantern_crest_v1") and len(bpy.data.actions) == 21
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_viewport = o not in tails + [wrap]
rig.hide_viewport = False
for o in tails + [wrap, rig]:
    o.hide_set(False)
for o in tails:
    assert len(o.data.vertices) == 46 * 17 * 2
    assert all(g.name == "chest" or g.name.startswith("cloth.stream") for g in o.vertex_groups)
stats = []
for action in bpy.data.actions:
    rig.animation_data.action = action
    if action.slots:
        rig.animation_data.action_slot = action.slots[0]
    lo, hi = map(int, action.frame_range)
    row = dict(clip=action.name, frames=hi - lo + 1, tails=[])
    trajectories = [[], []]
    strain = [[], []]
    attachment = [[], []]
    for frame in range(lo, hi + 1):
        scene.frame_set(frame)
        deps = bpy.context.evaluated_depsgraph_get()
        posed = rig.evaluated_get(deps)
        chest = posed.pose.bones["chest"].matrix.inverted() @ posed.matrix_world.inverted()
        atlas = BVHTree.FromObject(wrap, deps)
        for i, o in enumerate(tails):
            mr = o.evaluated_get(deps)
            vs = mr.data.vertices
            root = vs[8].co
            gap = atlas.find_nearest(root)[3]
            assert gap is not None
            attachment[i].append(gap)
            tip = chest @ mr.matrix_world @ vs[45 * 17 + 8].co
            trajectories[i].append(tip)
            path = [j * 17 + 8 for j in range(0, 46, 3)]

            def length(points):
                return sum((points[a].co - points[b].co).length for a, b in zip(path, path[1:]))

            strain[i].append(length(vs) / length(o.data.vertices))
    for i, o in enumerate(tails):
        points = trajectories[i]
        movement = max((p - points[0]).length for p in points)
        assert all(math.isfinite(v) for p in points for v in p)
        row["tails"].append(
            dict(
                panel=o.name,
                maxExcursion=movement,
                maxAttachmentDistance=max(attachment[i]),
                shortest=min(strain[i]),
                longest=max(strain[i]),
            )
        )
    print("TAIL FIT", row, flush=True)
    stats.append(row)
record = dict(clips=stats, frames=sum(r["frames"] for r in stats))
record["maxAttachment"] = max(x["maxAttachmentDistance"] for r in stats for x in r["tails"])
record["minLengthRatio"] = min(x["shortest"] for r in stats for x in r["tails"])
record["maxLengthRatio"] = max(x["longest"] for r in stats for x in r["tails"])
record["minActionExcursion"] = min(x["maxExcursion"] for r in stats for x in r["tails"])
print("TAIL AUDIT", {k: v for k, v in record.items() if k != "clips"}, flush=True)
out.write_text(json.dumps(record, indent=2) + "\n")
