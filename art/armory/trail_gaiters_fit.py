# Evaluate the two outer skirts, knee plates and their relation to the rig
# at each native sample, including the guard, slash, quarry and forge.
import bpy, json, sys, os
from pathlib import Path
from mathutils.bvhtree import BVHTree

out = Path(sys.argv[sys.argv.index("--") + 1])
out.mkdir(exist_ok=True, parents=True)
rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
scene = bpy.context.scene
for tr in rig.animation_data.nla_tracks:
    tr.mute = True
assert len(bpy.data.actions) == 21
for file in [
    "watch/Ash-Branch.blend",
    "cut/Ash-Fall.blend",
    "labor/Iron-Vigil.blend",
    "parry/Lantern-Parry.blend",
]:
    with bpy.data.libraries.load(str(Path(__file__).resolve().parent / file)) as (source, target):
        target.actions = list(source.actions)
assert len(bpy.data.actions) == 26


def find(name):
    return next(o for o in bpy.data.objects if name in o.name)


items = {}
for q, side, i in [(1, "L", 35), (-1, "R", 8)]:
    items[side] = dict(
        leg=find("Continuous fitted leg " + side),
        upper=find(f"wayfarer__waist__{i:02}__"),
        lower=find(f"wayfarer__waist__{i+12:02}__"),
        knee=find(f"wayfarer__legs.{side}__00__"),
    )


def select(v):
    v.hide_viewport = False
    v.hide_set(False)


for o in bpy.data.objects:
    if o.type == "MESH":
        o.hide_viewport = True
for row in items.values():
    for o in row.values():
        select(o)
select(rig)
hinge = bpy.data.objects.get("Trail • folded thigh hinges")
if hinge:
    select(hinge)
report = []
fast = bool(os.environ.get("VOW_FIT_FAST"))
for a in bpy.data.actions:
    if fast and not any(
        k in a.name
        for k in ["Lantern", "Ash", "Run", "quarry", "forge", "sidestep", "cleave", "collapse"]
    ):
        continue
    rig.animation_data.action = a
    rig.animation_data.action_slot = a.slots[0]
    lo, hi = map(int, a.frame_range)
    row = dict(name=a.name, frames=0)
    for side in items:
        row[side + "joint"] = dict(
            anchorDistance=0,
            largestOpening=0,
            overlaps=0,
            maxIntersections=0,
            faceCrossings=0,
            maxCrossings=0,
        )
        for group in ["upper", "lower", "knee"]:
            row[side + group] = dict(contact=0, maxFaces=0, frame=-1, nearest=1, worst=0, deep=0)
    for f in range(lo, hi + 1, 4 if fast else 1):
        row["frames"] += 1
        scene.frame_set(f)
        deps = bpy.context.evaluated_depsgraph_get()
        for side, geo in items.items():
            leg = BVHTree.FromObject(geo["leg"], deps)
            for group, o in geo.items():
                if group == "leg":
                    continue
                r = row[side + group]
                half = len(o.data.vertices) // 2
                cloth = BVHTree.FromObject(o, deps)
                if group == "upper":
                    # This sleeve slides over the lower panel. Measure changes in rim
                    # contact separately from skin breakthrough, to catch floating plates.
                    apron = geo["lower"]
                    join = row[side + "joint"]
                    inner = BVHTree.FromObject(apron, deps)
                    seam = min(
                        cloth.find_nearest(v.co)[3]
                        for v in apron.evaluated_get(deps).data.vertices[90:105]
                    )
                    join["largestOpening"] = max(join["largestOpening"], seam)
                    if hinge:
                        verts = hinge.evaluated_get(deps).data.vertices
                        for column in range(2):
                            offset = (0 if side == "R" else 96) + 48 * column
                            for edge, bvh in ((0, cloth), (40, inner)):
                                loop = verts[offset + edge : offset + edge + 8]
                                dist = min(bvh.find_nearest(v.co)[3] for v in loop)
                                join["anchorDistance"] = max(join["anchorDistance"], dist)
                    crossed = cloth.overlap(inner)
                    if crossed:
                        join["overlaps"] += 1
                        join["maxIntersections"] = max(join["maxIntersections"], len(crossed))
                    # Keep the front-facing edges independent. Interior fitting faces at
                    # the sides may touch, but overlapping outside leather can flicker.
                    exposed = set(
                        i
                        for i, j in crossed
                        if max(o.data.polygons[i].vertices) < 105
                        and max(apron.data.polygons[j].vertices) < 105
                    )
                    if exposed:
                        join["faceCrossings"] += 1
                        join["maxCrossings"] = max(join["maxCrossings"], len(exposed))
                hits = {i for i, j in cloth.overlap(leg) if max(o.data.polygons[i].vertices) < half}
                if hits:
                    r["contact"] += 1
                    if len(hits) > r["maxFaces"]:
                        r["maxFaces"] = len(hits)
                        r["frame"] = f
                vs = o.evaluated_get(deps).data.vertices
                for j in range(0, half, 4):
                    point = vs[j].co
                    h, n, _, d = leg.find_nearest(point)
                    r["nearest"] = min(r["nearest"], d)
                    # Rim of the leg is open next to the hip. Penetration counts
                    # use the nearest surface only as a local signed-depth measure.
                    depth = (h - point).dot(n)
                    if depth > 0.002 and d < 0.055:
                        r["deep"] += 1
                        r["worst"] = max(r["worst"], depth)
    print(
        "SKIRT",
        a.name,
        *(
            k
            + ":"
            + str(r["contact"])
            + "/"
            + str(r["maxFaces"])
            + "/"
            + str(round(r["nearest"] * 1000))
            for k, r in row.items()
            if isinstance(r, dict) and "contact" in r
        ),
        flush=True,
    )
    print(
        "SEAMS",
        a.name,
        *(
            s
            + ":"
            + str(row[s + "joint"]["faceCrossings"])
            + "/"
            + str(row[s + "joint"]["maxCrossings"])
            + "/"
            + str(round(row[s + "joint"]["largestOpening"] * 1000))
            + "/"
            + str(round(row[s + "joint"]["anchorDistance"] * 1000, 1))
            for s in items
        ),
        flush=True,
    )
    report.append(row)
summary = dict(actions=len(report), frames=sum(r["frames"] for r in report), poses=report)
(out / "fit.json").write_text(json.dumps(summary, indent=2) + "\n")
