"""Fit the fingers on two different shaft diameters in the native hand space."""
from pathlib import Path
from itertools import product
from copy import copy
import math, sys, json
import bpy
from mathutils import Vector as V
import numpy as np

HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE.parent/"crosswind"),str(HERE.parent/"labor")]
from packed_contacts import ASSETS, PACK, Surface
from labor_motion import Swing, rotation, matrix

DIGITS=("thumb","index","middle","ring","little")


def wrap(s,side,offset,widths,thumb):
    d=1 if side=="R" else -1
    axis=rotation("y",-16 if d>0 else 193)
    palm=s.grip[side].copy()
    palm.translation+=axis @ V((0,0,-d*offset*.001))
    channels={}
    for digit in DIGITS:
        previous=palm
        for i in (1,2,3):
            name=f"{digit}.{i:02}.{side}"
            base=previous @ s.local[name]
            p=base.translation
            first=base.to_3x3() @ V((0,1,0))
            if digit=="thumb":
                x,y,z=thumb[i-1]
                aim=axis @ (V((x,y,z*d))*.001)
                target=(aim-p).normalized()
            else:
                radius=V((p.x,0,p.z)).normalized()
                tangent=V((-radius.z*d,0,radius.x*d))
                diameter=widths[DIGITS.index(digit)-1]*.001
                delta=math.atan(s.length[name]/diameter)
                target=tangent*math.cos(delta)-radius*math.sin(delta)
            turn=first.rotation_difference(target)
            previous=matrix(p,turn @ base.to_quaternion())
            channels[name]=base.inverted() @ previous
    return palm,channels


def bind(s,body,side):
    part=np.zeros(len(body.rest))
    tags=np.full(len(body.rest),-1)
    maps={}
    for key,(ids,v) in body.groups.items():
        if not key.endswith("."+side) or key not in s.digits and key!="hand."+side:
            continue
        part[ids]+=v[:,3]
        if key in s.digits:
            tags[ids[v[:,3]>.45]]=DIGITS.index(key.split(".")[0])
        maps[key]=ids,v @ np.array(s.rest[key].inverted()).T
    use=part>.99
    shaft=15.4 if side=="R" else 11.7
    def measure(pose):
        palm,digits=pose
        world={"hand."+side:palm}
        xyz=np.zeros((len(body.rest),3))
        for digit in DIGITS:
            for i in range(1,4):
                k=f"{digit}.{i:02}.{side}"
                world[k]=world[s.parents[k]] @ s.local[k] @ digits[k]
        for k,(ids,rows) in maps.items():
            xyz[ids]+=rows @ np.array(world[k])[:3].T
        radius=1000*np.hypot(xyz[:,0],xyz[:,2])-shaft
        result=[]
        for i in range(-1,5):
            mask=use&(tags==i)
            pts=xyz[mask]
            angles=np.sort(np.arctan2(pts[:,2],pts[:,0]))
            sweep=360-np.max(np.diff(angles,append=angles[0]+2*math.pi))*180/math.pi
            result.append((round(float(radius[mask].min()),2),int((radius[mask]<-1.6).sum()),round(float(sweep))))
        return result
    return measure


def main():
    bpy.ops.wm.open_mainfile(filepath=str(HERE.parent/"native/Oathbound-Armory.blend"),load_ui=False,use_scripts=False)
    rig,=[o for o in bpy.data.objects if o.type=="ARMATURE"]
    s=Swing(rig)
    bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.type=="MESH"])
    manifest=json.loads((ASSETS/"manifest.json").read_text())
    dictionary=(ASSETS/"shared-images.bin").read_bytes()
    bodies=[]
    for key in ("heroCombat","hero"):
        model,_=PACK["load_catalog"](ASSETS/(key+".glb.gz"),manifest[key],dictionary)
        shard=copy(model)
        shard.primitive=lambda k:model.primitive(("base",k[1]))
        bodies.append(Surface(shard,"body"))
    for side in ("L","R"):
        check=[bind(s,b,side) for b in bodies]
        cases=(0,.5,1,1.5,2) if side=="L" else (2.5,3,3.5,4,4.5,5,5.5)
        first=((-23,32,1),(-14,28,21),(1,22,22))
        base=wrap(s,side,0,[39]*4,first) if side=="L" else (s.grip[side],s.digits)
        print("CURRENT",side,*[f(base) for f in check],flush=True)
        for offset in cases:
            best=[(1e9,None,None)]*6
            def rate(spec,pose,idx):
                stats=[f(pose) for f in check]
                for i in idx:
                    results=[v[i] for v in stats]
                    cost=sum(abs(g+.47)+.05*min(n,12)+.035*max(0,(0,103,107,110,107,85)[i]-w) for g,n,w in results)
                    if cost<best[i][0]:
                        best[i]=(round(cost,2),spec,results)
            for span in range(29,69):
                rate(span,wrap(s,side,offset,[span]*4,first),range(2,6))
            for dx,dz in product(range(-1,13),range(-6,8,2)):
                thumb=((-23-dx,32,1+dz),(-14-.5*dx,28,21+dx),(1,22,22+dx))
                rate((dx,dz),wrap(s,side,offset,[39]*4,thumb),(0,1))
            print("FIT",side,offset,best,flush=True)


if __name__=="__main__":main()
