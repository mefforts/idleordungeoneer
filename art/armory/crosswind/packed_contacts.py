"""Review reduced cowl and offhand shoulder geometry at native motion samples.

This optional diagnostic checks the decoded shipping triangles against each
other. It reports contact frames, not camera visibility, and is independent
of the full resolution cloth shell test in contacts.py.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import runpy

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
ARMORY = HERE.parent
ASSETS = ARMORY.parents[1] / "assets/sculpture"
PACK = runpy.run_path(str(HERE / "fit_slots.py"))
arrays = PACK["arrays"]
EXTRA = [
    ("watch/Ash-Branch.blend", 1), ("cut/Ash-Fall.blend", 1),
    ("parry/Lantern-Parry.blend", 1), ("labor/Iron-Vigil.blend", 2),
    ("timber/Timber-Stations.blend", 2), ("warding/Warding-Stations.blend", 2),
    ("salvage/Salvage-Stations.blend", 3),
]


def controls(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False, use_scripts=False)
    rig, = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    assert len(rig.data.bones) == 213 and len(bpy.data.actions) == 21
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    rig.hide_set(False)
    rig.hide_viewport = False
    bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.type == "MESH"])
    for extra, n in EXTRA:
        src = ARMORY / extra
        if extra.startswith("salvage/") and not src.is_file():
            continue
        count = len(bpy.data.actions)
        with bpy.data.libraries.load(str(src), link=False) as (a, b):
            b.actions = list(a.actions)
        assert len(bpy.data.actions) == count + n
    assert len(bpy.data.actions) in (30, 33)
    return rig


class Surface:
    def __init__(self, model, slot):
        vertices, triangles, labels, transforms = [], [], [], {}
        first = 0
        for part in model.primitive(("wayfarer", slot)):
            attrs = part["attributes"]
            mat = model.doc["materials"][part["material"]]["name"]
            # Reverse the exact Y-up export. Positions in the GLB use
            # the armature's rest frame, with positive Z toward the viewer.
            pos = arrays(model, attrs["POSITION"])[:, [0, 2, 1]] * np.array([1., -1., 1.])
            indices = arrays(model, part["indices"]).reshape(-1, 3).astype(np.int64)
            assert indices.min() >= 0 and indices.max() < len(pos)
            vertices.append(pos)
            triangles.extend((indices + first).tolist())
            labels.extend([mat] * len(indices))
            weights = arrays(model, attrs["WEIGHTS_0"]).astype(float)
            assert np.max(abs(weights.sum(axis=1) - 1)) < .002
            weights /= weights.sum(axis=1)[:, None]
            joints = arrays(model, attrs["JOINTS_0"])
            for index in np.unique(joints[weights > 0]):
                name = model.names[int(index)]
                weight = np.sum(weights * (joints == index), axis=1)
                use = np.flatnonzero(weight > 0)
                transforms.setdefault(name, []).append((first + use, weight[use, None]))
            first += len(pos)
        self.rest = np.vstack(vertices)
        self.labels = labels
        self.faces = triangles
        self.groups = {}
        for name, pieces in transforms.items():
            ids = np.concatenate([p[0] for p in pieces])
            weights = np.vstack([p[1] for p in pieces])
            rows = np.column_stack((self.rest[ids], np.ones(len(ids))))
            self.groups[name] = (ids, rows * weights)

    def tree(self, matrices):
        xyz = np.zeros_like(self.rest)
        for name, (ids, weighted) in self.groups.items():
            xyz[ids] += weighted @ matrices[name][:3].T
        return BVHTree.FromPolygons(xyz.tolist(), self.faces, all_triangles=True)


def review(rig, models, step):
    names = set().union(*(set(s.groups) for pair in models.values() for s in pair))
    controls = {k: (rig.pose.bones[k], rig.data.bones[k].matrix_local.inverted()) for k in names}
    results = []
    for action in bpy.data.actions:
        rig.animation_data.action = None
        for p in rig.pose.bones:
            p.matrix_basis.identity()
        rig.animation_data.action = action
        if action.slots:
            rig.animation_data.action_slot = action.slots[0]
        first, last = map(int, action.frame_range)
        frames = sorted(set(range(first, last + 1, step)) | {last})
        row = dict(name=action.name, frames=len(frames), hits={})
        for f in frames:
            bpy.context.scene.frame_set(f)
            mats = {name: np.array(p.matrix @ bind) for name, (p, bind) in controls.items()}
            for tier, (neck, shoulder) in models.items():
                pairs = neck.tree(mats).overlap(shoulder.tree(mats))
                if not pairs:
                    continue
                counts = Counter(neck.labels[i] + " / " + shoulder.labels[j] for i, j in pairs)
                indices = sorted({v for i, _ in pairs for v in neck.faces[i]})
                center = (neck.rest[indices].mean(axis=0) * 1000).round(2).tolist()
                row["hits"].setdefault(tier, []).append(
                    dict(frame=f, pairs=len(pairs), surfaces=counts, restMm=center))
        results.append(row)
        for tier, subset in row["hits"].items():
            peak = max(subset, key=lambda s: s["pairs"])
            print(tier, action.name, len(subset), "frames, peak at", peak["frame"],
                  "rest center mm", peak["restMm"], dict(peak["surfaces"]), flush=True)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=ASSETS)
    parser.add_argument("--dictionary", type=Path, default=ASSETS / "shared-images.bin")
    parser.add_argument("--armory", type=Path, default=ARMORY / "native/Oathbound-Armory.blend")
    parser.add_argument("--step", type=int, choices=range(1, 13), default=1)
    parser.add_argument("--output", type=Path, help="Optional JSON report")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use enabled assertions")
    if args.output and args.output.suffix != ".json":
        parser.error("Expected a JSON report path")
    manifest = json.loads((args.assets / "manifest.json").read_text())
    dictionary = args.dictionary.read_bytes()
    rig = controls(args.armory)
    models = {}
    for name in ("hero", "heroCombat"):
        model, _ = PACK["load_catalog"](args.assets / (name + ".glb.gz"), manifest[name], dictionary)
        assert len(model.names) == 213 and set(model.names) == set(rig.data.bones.keys())
        models[name] = Surface(model, "neck"), Surface(model, "shoulders.L")
    poses = review(rig, models, args.step)
    total = {key: sum(len(p["hits"].get(key, [])) for p in poses) for key in models}
    n = sum(p["frames"] for p in poses)
    print("PACKED CONTACTS", len(poses), "actions", n, "frames", total)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(json.dumps(dict(step=args.step, actions=len(poses), frames=n,
                                               summary=total, poses=poses), indent=2,
                                          ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
