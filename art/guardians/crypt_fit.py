"""Measure weapon clearance, sampled motion, loop closure and facial readability."""

from pathlib import Path
import os, sys, json, bpy
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from reliquary import *
import guardian_export as ge


def prepare(rig):
    data = rig.animation_data_create()
    for tr in data.nla_tracks:
        tr.mute = True
    for o in rig.children_recursive:
        o.hide_viewport = False
        o.hide_set(False)
    rig.hide_viewport = False
    rig.hide_set(False)
    rig.location = (0, 0, 0)
    return data


def edges(pointset):
    return [
        [min(p[i] for p in pointset) for i in range(3)],
        [max(p[i] for p in pointset) for i in range(3)],
    ]


def audit(rig, fast=False):
    data = prepare(rig)
    k = rig["creature"]
    scene = bpy.context.scene
    props = [o for o in rig.children_recursive if o.type == "MESH"]
    blade = "Crooked moon scythe" if k == "crypt_keeper" else "Glass spearhead"
    pole = "Smoke-black crooked snath" if k == "crypt_keeper" else "Vow of the watch"
    weight = "Bronze counterweight" if k == "crypt_keeper" else "Ferrule of ice"
    grip = "Bell handle" if k == "crypt_keeper" else "Vow of the watch"
    targets = [
        "Hollowed temporal vault",
        "Vest of empty linen",
        "Bell of windblown burial linen",
        "Split burial stole",
        "Crenellated spike",
        "Lobed funeral bell shoulder",
        "Stiffened mourning collar",
        "Sanctuary chain",
        "Pale lantern ember",
        "Supraorbital shelf",
        "Curved clavicle",
        "Intercostal arch",
        "Silk of the last toll",
        "Side lapel with mourning vent",
        "Jaw at the chin",
        "Ramus behind teeth",
    ]
    if k == "spectral_knight":
        targets = [
            "Indigo sallet",
            "Beaked nasal bar",
            "Leading point of the star",
            "Frozen slit",
            "Wing of the funeral comet",
            "Breastplate of the fallen star",
            "Gorget of the abdomen",
            "Scalloped guard of the leg",
            "Quilt beneath the breastplate",
            "Quilted sleeve",
            "Sweeping lame of the star",
            "Patella of the watch",
            "Plate sweeping into the boot",
            "Sliding fan of the foot",
            "Fitted chausses",
            "Silver lower arris",
        ]

    def gather(labels):
        return [o for o in props if any(tag in o.name for tag in labels)]

    def strain(deps, items):
        return [v.co.copy() for o in items for v in o.evaluated_get(deps).data.vertices]

    obstructions = gather(targets)
    outline = gather(
        [
            "Flat steel outsole",
            "Wing of the funeral comet",
            "Leading point of the star",
            "Bell of windblown burial linen",
            "Ragged tail upon the hip",
            "Split burial stole",
            "Toll of the last watcher",
            "Frozen clapper",
            weight,
            blade,
            "Weighted temple drop",
            "Crenellated spike",
        ]
    )
    edge = gather([blade])
    weapon = gather([blade, pole, weight])
    soles = gather(["Flat steel outsole"])
    anchors = gather(["Toll of the last watcher"])
    handle = gather([grip])
    assert edge and weapon and obstructions
    results = []
    for name in ge.CLIPS:
        a = bpy.data.actions[k + " • " + name]
        data.action = a
        data.action_slot = a.slots[0]
        first, last = map(int, a.frame_range)
        metrics = dict(clip=name, samples=0, hits={}, low=9, edgeLow=9, high=-9, deltaMax=0)
        reference = None
        previous = None
        start = None
        for fr in range(first, last + 1, 2 if fast else 1):
            scene.frame_set(fr)
            deps = bpy.context.evaluated_depsgraph_get()
            metrics["samples"] += 1
            bodies = [(o, BVHTree.FromObject(o, deps)) for o in obstructions]
            for element in weapon:
                tree = BVHTree.FromObject(element, deps)
                for o, body in bodies:
                    if tree.overlap(body):
                        slot = element.name.split(" • ")[1] + "/" + o.name.split(" • ")[1]
                        metrics["hits"].setdefault(slot, []).append(fr)
            marker = strain(deps, edge)
            boundary = strain(deps, outline)
            if previous is not None:
                moved = max((p - q).length for p, q in zip(marker, previous))
                if moved > metrics["deltaMax"]:
                    metrics.update(deltaMax=moved, largestDelta=fr)
            if start is None:
                start = boundary
            previous = marker
            floor = min(p.z for p in boundary)
            if floor < metrics["low"]:
                metrics["floorObject"] = min(
                    outline, key=lambda o: min(v.co.z for v in o.evaluated_get(deps).data.vertices)
                ).name
                metrics["floorFrame"] = fr
                metrics["low"] = floor
            metrics["high"] = max(metrics["high"], max(p.z for p in boundary))
            metrics["edgeLow"] = min(metrics["edgeLow"], min(p.z for p in marker))
            if name in ("attack", "invocation") and fr == round(0.8 * last):
                metrics["contactBounds"] = edges(marker)
            if soles:
                if name in ("idle", "stagger", "invocation"):
                    planted = strain(deps, soles)
                    if reference is None:
                        reference = planted
                    displacement = max((p - q).length for p, q in zip(reference, planted))
                    metrics["slip"] = max(metrics.get("slip", 0), displacement)
                tops = []
                for o in soles:
                    shoe = strain(deps, [o])
                    tops.append(min(v.z for v in shoe))
                metrics["planted"] = max(metrics.get("planted", 0), min(tops))
            if anchors:
                bell = BVHTree.FromObject(anchors[0], deps)
                minim = (
                    0
                    if bell.overlap(BVHTree.FromObject(handle[0], deps))
                    else min(bell.find_nearest(p)[3] for p in strain(deps, handle))
                )
                metrics["handleGap"] = max(minim, metrics.get("handleGap", 0))
        if name in ("idle", "travel"):
            metrics["closure"] = max((p - q).length for p, q in zip(start, boundary))
        print(
            "FIT",
            k,
            name,
            "clearance",
            round(metrics["low"], 3),
            round(metrics["edgeLow"], 3),
            round(metrics["high"], 3),
            "delta",
            round(metrics["deltaMax"], 3),
            metrics.get("largestDelta"),
            "handle",
            round(metrics.get("handleGap", 0), 3),
            "closure",
            round(metrics.get("closure", 0), 6),
            "hits",
            [
                (slot, len(frames), frames[0], frames[-1])
                for slot, frames in metrics["hits"].items()
            ],
            flush=True,
        )
        results.append(metrics)
        data.action = None
        ge.reset(rig)
    return results


if __name__ == "__main__":
    out = Path(sys.argv[sys.argv.index("--") + 1]).resolve()
    out.mkdir(exist_ok=True, parents=True)
    actors = os.getenv("DUSK_ACTORS", "crypt_keeper").split(",")
    rigs = [o for o in bpy.data.objects if o.type == "ARMATURE" and o.get("creature") in actors]
    if not rigs:
        sk.clear()
        from crypt_guardians import sculpt

        rigs = [sculpt(k) for k in actors]
    for rig in rigs:
        result = audit(rig, bool(os.getenv("DUSK_FAST")))
        (out / (rig["creature"] + ".json")).write_text(json.dumps(result, indent=2) + "\n")
