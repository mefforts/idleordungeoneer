"""Check offhand support poses on decoded Wayfarer surfaces.

Run with the two assembled catalogs and a matching armory. This study
only examines the star graver action. Neither the authored animation
nor the build artifacts are changed. Run warding_check.cjs against each
published tier separately after baking a selected adjustment.
"""

import argparse
from itertools import product
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V, Quaternion as Q
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "crosswind")]
from packed_contacts import ASSETS, PACK, Surface
from warding_motion import Warding, rotation, curve, BODY, TAB, TIMES, stroke, engraving, CHISEL
from labor_motion import matrix, clamp


def frame(s, t):
    _, world = s.pose("rune",t)
    _, _, _, _, _, pitch, yaw, _ = curve(BODY["rune"],t)
    chest = rotation("z", yaw) @ rotation("x", pitch) @ rotation("y", yaw * 0.14)
    _, tab = engraving(t)
    palm = tab @ rotation("y",105).to_matrix().to_4x4() @ s.grip["L"]
    finger = s.rest["hand.L"].inverted() @ s.rest["middle.01.L"].translation
    forward = palm.to_3x3() @ finger.normalized()
    pole = V((.59,.1,1.1)).lerp(palm.translation - .46 * forward,.80)
    assert (world["weapon.L"].translation - TAB).length < 1e-5
    if TIMES[0] <= t <= TIMES[-1]:
        assert (world["weapon.R"] @ CHISEL - stroke(t)).length < 1e-5
    return world, chest, palm.translation, forward, pole


def support(s, pose, spec):
    # Re-solve only the left clavicle, upper arm and forearm. The end
    # effector is exactly the same palm frame used by Warding.pose.
    world, chest, end, forward, baseline_pole = pose
    back, down, lateral, twist = spec
    reach = clamp((-TAB.y - .278) / .25)
    q = (chest @ rotation("z", -(8 + 9 * reach) + back)
         @ rotation("y", -(1 + 2 * reach) + down))
    clavicle = matrix(world["clavicle.L"].translation,
                      q @ s.rest["clavicle.L"].to_quaternion())
    shoulder = clavicle @ s.local["upper_arm.L"].translation
    axis = end - shoulder
    length = axis.length
    axis.normalize()
    u = s.length["upper_arm.L"]
    v = s.length["forearm.L"]
    if length < abs(u - v) + .003 or length > u + v - .002:
        return None
    along = (u*u-v*v+length*length)/(2*length)
    bend = baseline_pole + V((lateral*.001,0,0)) - shoulder
    bend -= axis * bend.dot(axis)
    elbow = shoulder + axis*along + bend.normalized() * math.sqrt(max(.00001,u*u-along*along))
    delta = (elbow-shoulder).normalized()
    rest = s.rest["upper_arm.L"]
    aim = (rest.to_3x3() @ V((0,1,0))).rotation_difference(delta)
    arm = matrix(shoulder,Q(delta,math.radians(twist)) @ aim @ rest.to_quaternion())
    inherited = arm.to_quaternion() @ rest.to_quaternion().inverted()
    fore = s.rest["forearm.L"]
    first = inherited @ (fore.to_3x3() @ V((0,1,0)))
    swing = first.rotation_difference((end-elbow).normalized())
    elbow_pos = arm @ s.local["forearm.L"].translation
    forearm = matrix(elbow_pos,swing @ inherited @ fore.to_quaternion())
    palm = forearm @ s.local["hand.L"].translation
    wrist = math.degrees((palm-elbow_pos).angle(forward))
    angle = math.degrees((shoulder-elbow_pos).angle(palm-elbow_pos))
    guide_mm = (palm-world["hand.L"].translation).length*1000
    elbow_mm = (elbow_pos-world["forearm.L"].translation).length*1000
    shoulder_mm = (shoulder-world["upper_arm.L"].translation).length*1000
    matrices = {"clavicle.L":clavicle, "upper_arm.L":arm, "forearm.L":forearm}
    if not any(spec):
        for k,m in matrices.items():
            assert np.max(abs(np.array(m)-np.array(world[k]))) < .00005, k
    return matrices, wrist, angle, guide_mm, elbow_mm, shoulder_mm


def compare(s, poses, spec):
    result = []
    for pose in poses:
        p = support(s,pose,spec)
        if not p:
            return None
        matrices, wrist, angle, error, elbow_mm, shoulder_mm = p
        if wrist >= 35 or angle <= 37 or error >= .01 or elbow_mm > 55 or shoulder_mm > 35:
            return None
        result.append(p)
    for name in result[0][0]:
        assert np.max(abs(np.array(result[0][0][name])-np.array(result[-1][0][name]))) < .0001
    metrics = [max(p[i] for p in result) for i in (1,3,4,5)]
    metrics.insert(1,min(p[2] for p in result))
    return [p[0] for p in result], [round(x,4) for x in metrics]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets", type=Path, default=ASSETS)
    parser.add_argument("--armory", type=Path, default=HERE.parent / "native/Oathbound-Armory.blend")
    parser.add_argument("--dictionary", type=Path, default=ASSETS / "shared-images.bin")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Use enabled assertions")
    bpy.ops.wm.open_mainfile(filepath=str(args.armory.resolve()),load_ui=False,use_scripts=False)
    rig, = [o for o in bpy.data.objects if o.type=="ARMATURE"]
    assert len(rig.data.bones)==213
    s = Warding(rig)
    bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.type=="MESH"])
    poses = [frame(s,i/128) for i in range(129)]
    models = {}
    dictionary = args.dictionary.read_bytes()
    manifest = json.loads((args.assets / "manifest.json").read_text())
    for name in ("hero","heroCombat"):
        model,_ = PACK["load_catalog"](args.assets/(name+".glb.gz"),manifest[name],dictionary)
        models[name]=(Surface(model,"neck"), Surface(model,"shoulders.L"))
        print("JOINTS",name,[sorted(item.groups) for item in models[name]],flush=True)
    names = set().union(*(set(o.groups) for slots in models.values() for o in slots))
    inverse = {k:s.rest[k].inverted() for k in names}
    control = {}
    for i, (world,*_) in enumerate(poses):
        control[i]={k:np.array(world[k] @ inverse[k]) for k in names}
    necks = {}
    for id_,(neck,arm) in models.items():
        if set(neck.groups).isdisjoint(("clavicle.L","upper_arm.L","forearm.L")):
            necks[id_]=[neck.tree(row) for row in control.values()]
    print("PARAMETERS retraction and drop in degrees, guide shift in mm, humeral roll in degrees",flush=True)
    print("ARM maximum wrist, minimum elbow, guide error mm, elbow shift mm, shoulder shift mm")
    print("CONTACT all frames, leather or trim frames, hard pairs, sleeve pairs",flush=True)
    candidates = []
    specs = list(product((0,),(0,-2,-4),(0,25,45,60),(0,-6,6,-12,12,-18,18,-24,24)))
    for spec in specs:
        trial = compare(s,poses,spec)
        if trial:
            candidates.append((spec,*trial))
    assert candidates and candidates[0][0]==(0,0,0,0)
    print("VALID",len(candidates),"of",len(specs),flush=True)

    def counts(trial, sample):
        rows = np.zeros((2,4),dtype=int)
        for i in sample:
            mats = control[i].copy()
            for k,m in trial[i].items():
                if k in inverse:
                    mats[k] = np.array(m @ inverse[k])
            for j,(tier,(neck,arm)) in enumerate(models.items()):
                fixed = necks[tier][i] if tier in necks else neck.tree(mats)
                pairs = fixed.overlap(arm.tree(mats))
                if pairs:
                    soft = sum(arm.labels[b]=="Cloth" for _,b in pairs)
                    rows[j] += (1,int(soft<len(pairs)),len(pairs)-soft,soft)
        return rows

    def report(tag, i, sample):
        spec,trial,angles = candidates[i]
        rows = counts(trial,sample)
        print(tag,spec,"ARM",angles,"CONTACT",rows.tolist(),flush=True)
        return rows.sum(axis=0)

    coarse = []
    for i in range(len(candidates)):
        _,_,metrics = candidates[i]
        total = report("SCOUT",i,range(0,129,8))
        coarse.append((total[1],total[2],total[0],total[3],metrics[-2],i))
    # Check the best options plus modest adjustments at half and full frames.
    ranked = sorted(coarse)
    mild = [r for r in ranked if r[-2]<25]
    fixed = [r for r in ranked if r[-2]<.01]
    best = {0} | {r[-1] for r in ranked[:6]+mild[:4]+fixed[:2]}
    for i in sorted(best):
        report("BRACE",i,range(129))


if __name__ == "__main__":
    main()
