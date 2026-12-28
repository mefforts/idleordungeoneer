"""Sample projected radial support on the outside of each bent elbow.

Compare both packed tiers at integer animation frames. This is a study
of the guard silhouette. A ray missing the guard can still hit the shirt.
"""
from argparse import ArgumentParser
from pathlib import Path
import json, sys

import bpy
from mathutils import Quaternion as Q
import numpy as np

ARMORY=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ARMORY/"crosswind"))
from packed_contacts import controls, ASSETS, PACK, Surface


def frames(rig,step):
    names=[k+"."+side for k in ("upper_arm","forearm","hand") for side in ("L","R")]
    pose={k:rig.pose.bones[k] for k in names}
    inv={k:rig.data.bones[k].matrix_local.inverted() for k in names}
    for action in bpy.data.actions:
        rig.animation_data.action=None
        for b in rig.pose.bones:b.matrix_basis.identity()
        rig.animation_data.action=action
        if action.slots:rig.animation_data.action_slot=action.slots[0]
        lo,hi=map(int,action.frame_range)
        for f in sorted({*range(lo,hi+1,step),hi}):
            bpy.context.scene.frame_set(f)
            m={k:np.array(v.matrix @ inv[k]) for k,v in pose.items()}
            for side in ("L","R"):
                shoulder,hinge,wrist=[pose[n+"."+side].matrix.translation for n in ("upper_arm","forearm","hand")]
                along=(wrist-hinge).normalized()
                up=(shoulder-hinge).normalized()
                angle=up.angle(along)
                if angle>2.65:continue
                outer=-(up+along).normalized()
                normal=up.cross(along).normalized()
                fan=[Q(normal,x*(3.14159265-angle)*.39) @ outer for x in (-1,-.5,0,.5,1)]
                yield side,m,hinge,fan,action.name,f


def profile(tree,pivot,directions):
    widths=[]
    for d in directions:
        point=tree.ray_cast(pivot+d*.108,-d,.108)[0]
        widths.append((point-pivot).length*1000 if point else 0.)
    return widths


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("build",type=Path)
    parser.add_argument("--step",type=int,default=4)
    args=parser.parse_args()
    rig=controls(args.build/"native/Oathbound-Armory.blend")
    dictionary=(ASSETS/"shared-images.bin").read_bytes()
    for tier in ("heroCombat","hero"):
        pairs=[]
        for root in (ASSETS,args.build/"assets/sculpture"):
            record=json.loads((root/"manifest.json").read_text())[tier]
            model,_=PACK["load_catalog"](root/(tier+".glb.gz"),record,dictionary)
            pairs.append({side:Surface(model,"hands."+side) for side in ("L","R")})
        stats=[]
        for side,m,e,d,action,f in frames(rig,args.step):
            values=[profile(p[side].tree(m),e,d) for p in pairs]
            if f in (1,41) and "inscribe" in action:
                print("RUNE",tier,side,f,np.round(values,1).tolist(),flush=True)
            stats.append(values)
        rows=np.array(stats)
        print("HIND",tier,"poses",len(rows),"maximum",np.round(rows.max(axis=(0,2)),1).tolist(),
              "rays over 65 mm",(rows>65).sum(axis=(0,2)).tolist(),
              "central misses",(rows[:,:,2]<32).sum(axis=0).tolist(),flush=True)


if __name__=="__main__":
    main()
