"""Measure the new sleeve against the underlying arm and sample tail clearances.
This disposable pose audit reads the same optional actions the game loads."""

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


arm = piece("Continuous sleeve R")
ties = piece("crossed sleeve ties")
knot = piece("oak clasp and split knot")
mantle = piece("stormfold mantle")
tails = [piece("Wayfarer scarf " + side) for side in ("L", "R")]
blocks = [
    piece("L forged crown"),
    piece("Continuous sleeve L"),
    piece("wayfarer cloak • double-sided tailored textile"),
]
for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_viewport = o not in [arm, ties, knot, mantle] + tails + blocks
for o in [rig, arm, ties, knot, mantle] + tails + blocks:
    o.hide_viewport = False
    o.hide_set(False)
results = []
for action in bpy.data.actions:
    rig.animation_data.action = action
    if action.slots:
        rig.animation_data.action_slot = action.slots[0]
    lo, hi = map(int, action.frame_range)
    row = dict(name=action.name, frames=hi - lo + 1)
    gaps = []
    snag = {}
    knot_dist = []
    for f in range(lo, hi + 1):
        scene.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        atlas = BVHTree.FromObject(arm, deps)
        for v in ties.evaluated_get(deps).data.vertices:
            gaps.append(atlas.find_nearest(v.co)[3])
        mantle_atlas = BVHTree.FromObject(mantle, deps)
        clasp = knot.evaluated_get(deps).data.vertices
        knot_dist.append(min(mantle_atlas.find_nearest(clasp[v].co)[3] for v in range(472, 488)))
        obstacles = [BVHTree.FromObject(o, deps) for o in blocks]
        for i, panel in enumerate(tails):
            cloth = BVHTree.FromObject(panel, deps)
            for o, b in zip(blocks, obstacles):
                contact = cloth.overlap(b)
                if contact:
                    key = panel.name[15] + " " + o.name
                    deepest = max(
                        (v % 782) // 17 for k, _ in contact for v in panel.data.polygons[k].vertices
                    )
                    if key not in snag or deepest > snag[key][0]:
                        snag[key] = [deepest, f, len(contact)]
    if gaps:
        row.update(
            samples=len(gaps),
            worst=max(gaps),
            p95=sorted(gaps)[int(0.95 * len(gaps))],
            knot=max(knot_dist),
        )
    row["touch"] = snag
    print("FIT", row, flush=True)
    results.append(row)
report = {
    "frames": sum(v["frames"] for v in results),
    "samples": sum(v.get("samples", 0) for v in results),
    "actions": results,
}
print("REVIEW", report["frames"], report["samples"], flush=True)
(out / "drape.json").write_text(json.dumps(report, indent=2) + "\n")
