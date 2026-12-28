"""Read-only survey of forearm forms, slot coverage and flexion axes."""

from argparse import ArgumentParser
from collections import Counter
import math
from pathlib import Path
import sys

import bpy
from mathutils import Vector as V

ARMORY=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ARMORY/"crosswind"),str(ARMORY/"warding")]
from packed_contacts import controls
from warding_motion import Warding


def axes(bone):
    axis=(bone.tail_local-bone.head_local).normalized()
    x=bone.matrix_local.to_3x3() @ V((1,0,0))
    z=bone.matrix_local.to_3x3() @ V((0,0,1))
    return axis,x,z


def profile(rig,side):
    slot="hands."+side
    bone=rig.data.bones["forearm."+side]
    axis,x,z=axes(bone)
    def coord(p):
        delta=p-bone.head_local
        radial=delta-axis*delta.dot(axis)
        return (round(delta.dot(axis)*1000,1),round(radial.length*1000,1),
                round(math.degrees(math.atan2(delta.dot(z),delta.dot(x)))))
    print("BONE",side,round(bone.length*1000,2),[tuple(round(c,4) for c in u)
          for u in (bone.head_local,bone.tail_local,x,z)],flush=True)
    for o in sorted(bpy.data.objects,key=lambda q:q.name):
        if o.type!="MESH" or o.get("asset_set")!="wayfarer":
            continue
        if o.get("equip_slot") not in (slot,"shoulders."+side):
            continue
        m=o.data
        measurements=[coord(v.co) for v in m.vertices]
        a,b,c=zip(*measurements)
        label=o.name.replace("EQ__wayfarer__","")
        weights=set(o.vertex_groups[g.group].name for v in m.vertices for g in v.groups if g.weight>.0001)
        if o.get("equip_slot")!=slot and min(a)>25:continue
        if o.get("equip_slot")!=slot and max(a)<-75:continue
        print("PIECE",label,len(a),len(m.polygons),
             (min(a),max(a)),(min(b),max(b)),sorted(weights),[v.name for v in m.materials],flush=True)
        if o.get("equip_slot")==slot and min(a)<150:
            print("SLICES",label,Counter(a).most_common(15),flush=True)
            print("ROWS",label,measurements[:6],measurements[::max(1,len(a)//12)],flush=True)
            print("TOPO",label,[list(f.vertices) for f in list(m.polygons)[:3]],list(m.color_attributes.keys()))
    print("MATERIALS",sorted(k for k in bpy.data.materials.keys() if any(x in k.lower() for x in
          ("cloth","leather","welt","brass","linen","stitch"))),flush=True)


def flex(rig,side,world):
    lower="forearm."+side
    upper="upper_arm."+side
    q=world[lower]
    tip=world["hand."+side].translation
    shoulder=world[upper].translation
    elbow=q.translation
    delta=shoulder-elbow
    bend=math.degrees(delta.angle(tip-elbow))
    direction=q.to_3x3().inverted() @ delta
    return (round(bend),round(math.degrees(math.atan2(direction.z,direction.x))))


def motion(path):
    rig=controls(path)
    solver=Warding(rig)
    for phase in [0,.1875,.34375,.5,.625,.8125]:
        _,m=solver.pose("rune",phase)
        print("INSCRIBE",phase,[flex(rig,side,m) for side in ("L","R")])
    for action in bpy.data.actions:
        rig.animation_data.action=None
        for p in rig.pose.bones:
            p.matrix_basis.identity()
        rig.animation_data.action=action
        if action.slots:rig.animation_data.action_slot=action.slots[0]
        first,last=map(int,action.frame_range)
        keys=("upper_arm","forearm","hand")
        frames=[]
        for f in sorted({round(first+j*(last-first)/8) for j in range(9)}):
            bpy.context.scene.frame_set(f)
            world={k+"."+side:rig.pose.bones[k+"."+side].matrix for k in keys for side in ("L","R")}
            frames.append([flex(rig,side,world) for side in ("L","R")])
        print("BEND",action.name,*[sorted(q)[:4] for q in zip(*frames)],flush=True)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--armory",type=Path,default=ARMORY/"native/Oathbound-Armory.blend")
    a=parser.parse_args()
    bpy.ops.wm.open_mainfile(filepath=str(a.armory.resolve()),load_ui=False,use_scripts=False)
    rig,=[o for o in bpy.data.objects if o.type=="ARMATURE"]
    for side in ("L","R"):
        profile(rig,side)
    motion(a.armory)


if __name__=="__main__":
    main()
