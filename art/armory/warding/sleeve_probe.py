"""Screen rune grips on the production bone lengths and reduced glove vertices.

Use the original station source for this comparison. A grip is specified
by disk tangent and normal distances in mm, axial roll in degrees, thumb
reversal, elbow-pole weight and orbit around the workpiece normal in degrees.
"""

import argparse
from copy import copy
from collections import Counter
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
from warding_motion import Warding, rotation, curve, BODY, engraving
from warding_motion import DISK, TOP, U, VDEPTH, CHISEL
from labor_motion import matrix, clamp


def frames(s):
    out=[]
    for i in range(129):
        t=i/128
        _,world=s.pose("rune",t)
        _,_,_,_,_,pitch,yaw,_=curve(BODY["rune"],t)
        chest=rotation("z",yaw) @ rotation("x",pitch) @ rotation("y",yaw*.14)
        tool,tab=engraving(t)
        out.append((world,chest,tool,tab))
    return out


def turn(q):
    return (math.degrees(2*math.atan2(q.y,q.w))+540)%360-180


def solve(s,side,f,spec):
    world,chest,tool,tab=f
    x,h,roll,flip,pole_weight,back=spec
    sign=1 if side=="L" else -1
    suffix="."+side
    align=Q(TOP,math.radians(back)).to_matrix().to_4x4()
    if side=="L":
        thrust=align @ tab
        thrust.translation=(DISK+(align.to_3x3()@U)*(x*.001)+TOP*(h*.001)) if x else tab.translation
    else:
        thrust=align @ tool
        thrust.translation=(tool @ CHISEL) - thrust.to_3x3() @ CHISEL
    reach=clamp((-thrust.translation.y-.278)/.25)
    shoulder_name="clavicle"+suffix
    upper="upper_arm"+suffix
    lower="forearm"+suffix
    hand="hand"+suffix
    q=(chest @ rotation("z",-sign*(8+9*reach)) @ rotation("y",-sign*(1+2*reach)))
    clavicle=matrix(world[shoulder_name].translation,q @ s.rest[shoulder_name].to_quaternion())
    shoulder=clavicle @ s.local[upper].translation
    grasp=thrust @ rotation("x",flip).to_matrix().to_4x4() @ rotation("y",roll).to_matrix().to_4x4()
    palm=grasp @ s.grip[side]
    mid=s.rest[hand].inverted() @ s.rest["middle.01"+suffix].translation
    forward=palm.to_3x3() @ mid.normalized()
    pole=V((sign*.59,.1,1.1)).lerp(palm.translation-.46*forward,pole_weight)
    end=palm.translation
    axis=end-shoulder
    length=axis.length
    axis.normalize()
    u,v=s.length[upper],s.length[lower]
    if length<abs(u-v)+.003 or length>u+v-.002:
        return "reach"
    along=(u*u-v*v+length*length)/(2*length)
    bend=pole-shoulder
    bend-=axis*bend.dot(axis)
    elbow=shoulder+axis*along+bend.normalized()*math.sqrt(max(.00001,u*u-along*along))
    delta=(elbow-shoulder).normalized()
    rest=s.rest[upper]
    aim=(rest.to_3x3() @ V((0,1,0))).rotation_difference(delta)
    arm=matrix(shoulder,aim @ rest.to_quaternion())
    inherited=arm.to_quaternion() @ rest.to_quaternion().inverted()
    fore=s.rest[lower]
    first=inherited @ (fore.to_3x3() @ V((0,1,0)))
    swing=first.rotation_difference((end-elbow).normalized())
    elbow_pos=arm @ s.local[lower].translation
    forearm=matrix(elbow_pos,swing @ inherited @ fore.to_quaternion())
    tip=forearm @ s.local[hand].translation
    if (tip-end).length>.00001:
        return "drift"
    wrist=math.degrees((tip-elbow_pos).angle(forward))
    angle=math.degrees((shoulder-elbow_pos).angle(tip-elbow_pos))
    if wrist>=34.99 or angle<=37:
        return "wrist"
    twist=turn(forearm.to_quaternion().inverted() @ palm.to_quaternion())
    outside=sign*(elbow.x-shoulder.x)
    drop=shoulder.z-elbow.z
    change={shoulder_name:clavicle,upper:arm,lower:forearm,hand:palm,"weapon"+suffix:thrust}
    return change,(angle,wrist,twist,outside*1000,drop*1000,sign*elbow.x*1000,elbow.y*1000)


def summarize(s,side,frames,spec):
    bodies=[]
    for f in frames:
        pose=solve(s,side,f,spec)
        if isinstance(pose,str):
            return pose
        bodies.append(pose)
    a,w,t,x,z,d,y=map(list,zip(*(r[1] for r in bodies)))
    turns=max(abs(q) for q in t)
    # Keep some daylight between the sleeve and lower chest. The elbow
    # belongs outside its shoulder, slightly forward of the side seam.
    score=(max(w)*.9+turns*.32 + .62*max(0,44-min(x)) +
           .42*max(0,max(x)-192) + .60*max(0,172-min(z)) +
           .23*max(0,195-min(d)) + .04*max(0,-325-min(y)) +
           .22*max(0,57-min(a)) + .16*max(0,max(a)-145))
    row=[min(a),max(a),max(w),min(t),max(t),min(x),max(x),min(z),max(z),min(d)]
    return score,[round(v,1) for v in row]


def gloves(model):
    items=[]
    print("SLOTS",sorted(model.slots),flush=True)
    for kit,slot in model.slots:
        if kit not in ("base","wayfarer"):
            continue
        if not all("WEIGHTS_0" in p["attributes"] for p in model.primitive((kit,slot))):continue
        shard=copy(model)
        shard.primitive=lambda k:model.primitive((kit,k[1]))
        item=Surface(shard,slot)
        if any(k.startswith(("hand.","index.","ring.","middle.","thumb.","little.")) for k in item.groups):
            print("GLOVE",kit,slot,len(item.rest),sorted(item.groups),flush=True)
            items.append(item)
    return items


def fit_hand(s,items,base,mats,side):
    suffix="."+side
    world=base.copy()
    world.update(mats)
    for digit in ("index","middle","ring","little","thumb"):
        for i in range(1,4):
            name=digit+".0"+str(i)+suffix
            world[name]=world[s.parents[name]] @ s.local[name] @ s.digits[name]
    center=world["weapon"+suffix].translation
    points=[]
    labels=[]
    ranges={}
    for obj in items:
        weights=np.zeros(len(obj.rest))
        xyz=np.zeros_like(obj.rest)
        tags=np.full(len(obj.rest),-1)
        for key,(idx,v) in obj.groups.items():
            m=world[key] @ s.rest[key].inverted()
            xyz[idx]+=v @ np.array(m)[:3].T
            if key.endswith(suffix) and (key in s.digits or key.startswith("hand.")):
                weights[idx]+=v[:,3]
                if key in s.digits:
                    tags[idx[v[:,3]>.45]]=["thumb","index","middle","ring","little"].index(key.split(".")[0])
        mask=weights>.5
        points.extend(xyz[mask].tolist())
        labels.extend(tags[mask].tolist())
    if not points:
        return None
    pts=np.array(points)
    markers=np.array(labels)
    disk=(pts-np.array(DISK))*1000
    u=disk @ np.array(U)
    v=disk @ np.array(VDEPTH)
    h=disk @ np.array(TOP)
    radius=np.hypot(u,v)
    # Distance outside both the inlaid disk and the brass rim envelope.
    slate=np.maximum(h, radius-143)
    rim=np.maximum(h+20,radius-182)
    edge=np.minimum(slate,rim)
    tab=(pts-np.array(center))*1000
    a=tab @ np.array(world["weapon"+suffix].to_3x3() @ V((0,1,0)))
    gap=np.sqrt(np.maximum(0,(tab*tab).sum(1)-a*a))
    for i in range(5):
        m=markers==i
        if np.any(m):
            ranges[i]=round(float(gap[m].min()),1)
    return [round(float(edge.min()),1),int((edge<0).sum()),round(float(gap.min()),1),
            round(float(a.min()),1),round(float(a.max()),1),ranges]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--assets",type=Path,default=ASSETS)
    parser.add_argument("--armory",type=Path,default=HERE.parent/"native/Oathbound-Armory.blend")
    parser.add_argument("--dictionary",type=Path,default=ASSETS/"shared-images.bin")
    args=parser.parse_args()
    bpy.ops.wm.open_mainfile(filepath=str(args.armory.resolve()),load_ui=False,use_scripts=False)
    rig,=[o for o in bpy.data.objects if o.type=="ARMATURE"]
    s=Warding(rig)
    bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.type=="MESH"])
    timeline=frames(s)
    manifest=json.loads((args.assets/"manifest.json").read_text())
    model,_=PACK["load_catalog"](args.assets/"heroCombat.glb.gz",manifest["heroCombat"],args.dictionary.read_bytes())
    items=gloves(model)
    print("PROFILE elbow min/max, wrist peak, twist min/max, out min/max, drop min/max, xMin")
    print("FIT disk min margin, overlaps, shaft centerline min, axial range, finger nearest in mm")
    for side in ("L","R"):
        baseline=(0,0,105 if side=="L" else -158,0,.8,0)
        print("BASE",side,summarize(s,side,timeline,baseline),flush=True)
        for i in (0,32,64,80):
            p=solve(s,side,timeline[i],baseline)
            if not isinstance(p,str):
                print("REF",side,i,p[1],fit_hand(s,items,timeline[i][0],p[0],side),flush=True)
        if side=="L":
            centers=[(x,h,z) for x,h in ((230,15),(235,32),(228,-8)) for z in (10,20,30,40,50,60,70)]
        else:
            centers=[(0,0,z) for z in range(0,360,15)]
        scored=[]
        bad=Counter()
        for (x,h,back),roll,flip,k in product(centers,range(-180,180,10),(0,180),(.38,.53,.68,.83,.94)):
            spec=(x,h,roll,flip,k,back)
            q=summarize(s,side,timeline[::16],spec)
            if isinstance(q,str):
                bad[q]+=1
                continue
            scored.append((q[0],spec))
        print("VALID",side,len(scored),dict(bad),flush=True)
        finalists=[]
        for _,spec in sorted(scored):
            x,h,roll,flip,k,back=spec
            if len(finalists)>=24:break
            if sum(p[1][-1]==back and p[1][3]==flip for p in finalists)>=3:
                continue
            if any(p[1][-1]==back and p[1][3]==flip and abs(p[1][2]-roll)<9 for p in finalists):
                continue
            q=summarize(s,side,timeline,spec)
            if isinstance(q,str):continue
            p=solve(s,side,timeline[64],spec)
            fit=fit_hand(s,items,timeline[64][0],p[0],side)
            finalists.append((q[0],spec,q[1],fit))
        for score,spec,row,fit in sorted(finalists):
            print("GRIP",side,round(score,1),spec,row,"FIT",fit,flush=True)


if __name__=="__main__":
    main()
