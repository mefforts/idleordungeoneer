"""Measure the raised bail, finger clearance and arm paths in both hero tiers.

Run from a checkout with the candidate Warding motion and assembled
armory. The inspection only reads the assets. It samples the native
action on the reduced vertices, independently of runtime quantization.
"""

import argparse
from copy import copy
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parent/"crosswind")]
from packed_contacts import ASSETS, PACK, Surface
from warding_motion import Warding, DISK, TOP, U, VDEPTH, TAB, TAB_AXIS
from warding_tools import sculpt

DIGITS=("thumb","index","middle","ring","little")


def vertices(obj,mats):
    points=np.zeros_like(obj.rest)
    for key,(ids,rows) in obj.groups.items():
        points[ids]+=rows @ mats[key][:3].T
    return points


def hand_labels(body,side):
    # Include flesh from the wrist up. Glove and bracer meshes are
    # separate from this connected skin, even on an unarmored hero.
    weights=np.zeros(len(body.rest))
    tags=np.full(len(body.rest),-1)
    for key,(idx,v) in body.groups.items():
        name=key.split(".")[0]
        if key.endswith("."+side) and name in DIGITS+("hand",):
            weights[idx]+=v[:,3]
            if name in DIGITS:
                tags[idx[v[:,3]>.45]]=DIGITS.index(name)
    mask=weights>.5
    assert all((tags[mask]==i).any() for i in range(5))
    return mask,tags[mask]


def millimeters(p):
    return p*1000


def grip_fit(pts,tags):
    delta=millimeters(pts-np.array(DISK))
    r=np.hypot(delta @ np.array(U),delta @ np.array(VDEPTH))
    h=delta @ np.array(TOP)
    # The gilt rim slopes away from the disk. Bounding both by cylinders
    # gives a conservative upper bound for solid overlap.
    rim=np.minimum(np.maximum(h,r-143),np.maximum(h+20,r-182))
    rel=millimeters(pts-np.array(TAB))
    axial=rel @ np.array(TAB_AXIS)
    radius=np.linalg.norm(rel-axial[:,None]*np.array(TAB_AXIS),axis=1)
    result=[rim.min(),59-np.max(abs(axial)),radius.min()-11.7]
    result.extend([(radius[tags==i]-11.7).min() for i in range(5)])
    return result


def graver_fit(points,tags,world):
    # The graver binding has a nominal 15.4 mm radius. Separate the
    # palm weight from each finger to inspect the nearest pad.
    grip=world["weapon.R"]
    rel=millimeters(points-np.array(grip.translation))
    axis=np.array(grip.to_3x3())[:,1]
    along=rel @ axis
    radius=np.linalg.norm(rel-along[:,None]*axis,axis=1)
    return [radius.min()-15.4]+[radius[tags==i].min()-15.4 for i in range(5)]


def twist(m):
    q=m.to_quaternion()
    return (math.degrees(2*math.atan2(q.y,q.w))+540)%360-180


def inspect(key,model,poses,s,tool):
    # Existing Surface objects name the chosen wardrobe by default.
    shard=copy(model)
    shard.primitive=lambda k:model.primitive(("base",k[1]))
    body=Surface(shard,"body")
    hand,tags=hand_labels(body,"L")
    right_hand,right_tags=hand_labels(body,"R")
    handle=[]
    contact_faces=[f for f in body.faces if all(hand[i] for i in f)]
    shoulders=[Surface(model,"shoulders."+side) for side in ("L","R")]
    sleeves=[Surface(model,"hands."+side) for side in ("L","R")]
    neck=Surface(model,"neck")
    inv={n:b.inverted() for n,b in s.rest.items()}
    used=set().union(*(set(o.groups) for o in [body,neck,*shoulders,*sleeves]))
    geometry=[]
    pair_counts=[]
    anatomy=[]
    tool_points=np.array([tuple(v)+(1.,) for v in tool.pos])
    for world in poses:
        mats={k:np.array(world[k] @ inv[k]) for k in used}
        points=vertices(body,mats)
        geometry.append(grip_fit(points[hand],tags))
        handle.append(graver_fit(points[right_hand],right_tags,world))
        upper_l,upper_r=[item.tree(mats) for item in shoulders]
        left,right=[item.tree(mats) for item in sleeves]
        scarf=neck.tree(mats)
        fingers=BVHTree.FromPolygons(points.tolist(),contact_faces,all_triangles=True)
        blade=tool_points @ np.array(world["weapon.R"])[:3].T
        graver=BVHTree.FromPolygons(blade.tolist(),sum(tool.faces,[]),all_triangles=True)
        pair_counts.append([len(a.overlap(b)) for a,b in (
             (scarf,upper_l),(scarf,upper_r),(upper_l,upper_r),
             (left,right),(left,upper_r),(right,upper_l),(fingers,graver),
             (left,graver),(fingers,right))])
        row=[]
        for side in ("L","R"):
            shoulder=world["upper_arm."+side].translation
            forearm=world["forearm."+side]
            palm=world["hand."+side]
            elbow=forearm.translation
            wrist=palm.translation
            f=world["middle.01."+side].translation-wrist
            row.extend((math.degrees((shoulder-elbow).angle(wrist-elbow)),
                        math.degrees((wrist-elbow).angle(f)),
                        twist(forearm.inverted() @ palm),
                        (elbow.x-shoulder.x)*(1000 if side=="L" else -1000),
                        (shoulder.z-elbow.z)*1000))
        anatomy.append(row)
    pairs=np.array(pair_counts)
    formats=lambda arr:np.round(np.array(arr),2).tolist()
    print("FIT",key,"minimum signed gaps in mm",formats(np.min(geometry,axis=0)),flush=True)
    print("FIT",key,"graver all, thumb to pinky",formats(np.min(handle,axis=0)),flush=True)
    print("PAIRS",key,"contact frames",np.sum(pairs>0,axis=0).tolist(),"max pairs",np.max(pairs,axis=0).tolist(),flush=True)
    print("FORM",key,"min",formats(np.min(anatomy,axis=0)),"max",formats(np.max(anatomy,axis=0)),flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--assets",type=Path,default=ASSETS)
    p.add_argument("--armory",type=Path,default=HERE.parent/"native/Oathbound-Armory.blend")
    p.add_argument("--dictionary",type=Path,default=ASSETS/"shared-images.bin")
    p.add_argument("--step",type=int,choices=(1,2,4,8,16),default=2)
    a=p.parse_args()
    bpy.ops.wm.open_mainfile(filepath=str(a.armory.resolve()),load_ui=False,use_scripts=False)
    rig,=[o for o in bpy.data.objects if o.type=="ARMATURE"]
    s=Warding(rig)
    bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.type=="MESH"])
    tool=sculpt("rune")
    poses=[s.pose("rune",j/128)[1] for j in range(0,129,a.step)]
    print("SAMPLES",len(poses))
    print("FIT ORDER rim, end supports, handle, thumb, index, middle, ring, pinky")
    print("PAIRS ORDER cowl to left/right, shoulders, sleeves, sleeve to opposite shoulder left/right, left fingers and left sleeve to graver, left fingers to right sleeve")
    print("FORM ORDER bend, wrist angle, wrist twist, elbow out, elbow drop for left then right")
    manifest=json.loads((a.assets/"manifest.json").read_text())
    dictionary=a.dictionary.read_bytes()
    for key in ("heroCombat","hero"):
        model,_=PACK["load_catalog"](a.assets/(key+".glb.gz"),manifest[key],dictionary)
        inspect(key,model,poses,s,tool)


if __name__=="__main__":
    main()
