"""Evaluate fitted panels and brass in chest local space on the real rig."""

import bpy, math, sys, json
from pathlib import Path
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

dst = Path(sys.argv[sys.argv.index("--") + 1])
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
scene = bpy.context.scene
chest = {
    int(o.name.split("__")[3]): o
    for o in bpy.data.objects
    if o.name.startswith("EQ__wayfarer__chest__")
}
assert len(chest) == 21
for tr in rig.animation_data.nla_tracks:
    tr.mute = True
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_viewport = o not in chest.values()
for o in list(chest.values()) + [rig]:
    o.hide_viewport = False
    o.hide_set(False)


def measure():
    now = [(j, k) for j in (1, 8) for k in range(0, 135, 3)]
    now.extend((j, k) for j in (15, 18) for k in range(2, 280, 10))
    now.extend((j, k) for j in (4, 5, 6, 7, 11, 12, 13, 14) for k in (5, 24, 44, 61))
    return now


marks = measure()
results = []
for a in bpy.data.actions:
    rig.animation_data.action = a
    if a.slots:
        rig.animation_data.action_slot = a.slots[0]
    lo, hi = map(int, a.frame_range)
    report = dict(name=a.name, frames=hi - lo + 1, samples=0, deep=0, minDepth=0, worstDistance=0)
    for frame in range(lo, hi + 1):
        scene.frame_set(frame)
        deps = bpy.context.evaluated_depsgraph_get()
        under = BVHTree.FromObject(chest[0], deps)
        pts = {j: o.evaluated_get(deps).data.vertices for j, o in chest.items()}
        for j, k in marks:
            p = pts[j][k].co
            hit, N, i, d = under.find_nearest(p)
            assert d is not None and math.isfinite(d)
            depth = (p - hit).dot(N)
            report["samples"] += 1
            report["minDepth"] = min(report["minDepth"], depth)
            report["worstDistance"] = max(report["worstDistance"], d)
            if depth < -0.003:
                report["deep"] += 1
    print("DOUBLET", report, flush=True)
    results.append(report)
audit = dict(
    clips=len(results),
    frames=sum(r["frames"] for r in results),
    samples=sum(r["samples"] for r in results),
    deep=sum(r["deep"] for r in results),
    minDepth=min(r["minDepth"] for r in results),
    worstDistance=max(r["worstDistance"] for r in results),
)
print("FIT AUDIT", audit, flush=True)
dst.write_text(json.dumps({**audit, "rows": results}, indent=2) + "\n")
