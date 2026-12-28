"""Compare optional local tucks against the decoded release triangles.

Use a separate reviewed Crosswind armory and matching assembled catalogs.
No asset is changed here. Confirm the preferred cut with a fresh export.
"""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

import bpy
from mathutils.bvhtree import BVHTree
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from packed_contacts import Surface, PACK, controls, ASSETS

TRIALS = [
    (0, 0, 0, 0, 0, 0),
    (-5, -4, 8, -6, 0, 5),
    (-5, -4, 8, -10, 0, 9),
    (-5, -4, 8, -15, -2, 10),
    (-8, -5, 12, -6, 0, 5),
    (-8, -5, 12, -10, 0, 9),
    (-8, -5, 12, -15, -2, 10),
    (-11, -6, 15, -6, 0, 5),
    (-11, -6, 15, -10, 0, 9),
    (-11, -6, 15, -15, -2, 10),
    (-13, -8, 18, -6, 0, 5),
    (-13, -8, 18, -10, 0, 9),
    (-13, -8, 18, -15, -2, 10),
    (-18, -8, 20, -6, 0, 5),
    (-18, -8, 20, -10, 0, 9),
    (-18, -8, 20, -15, -2, 10),
    (-11, 0, 12, -6, 0, 5),
    (-11, 0, 12, -10, 0, 9),
    (-11, 0, 12, -15, -2, 10),
    (-15, 0, 16, -6, 0, 5),
    (-15, 0, 16, -10, 0, 9),
    (-15, 0, 16, -15, -2, 10),
    (-18, 0, 18, -6, 0, 5),
    (-18, 0, 18, -10, 0, 9),
    (-18, 0, 18, -15, -2, 10),
    (-18, 0, 7, -6, 0, 5),
    (-18, 0, 7, -10, 0, 9),
    (-18, 0, 7, -15, -2, 10),
    (-22, 0, 5, -6, 0, 5),
    (-22, 0, 5, -10, 0, 9),
    (-22, 0, 5, -15, -2, 10),
    (-4, -11, 11, -6, 0, 5),
    (-4, -11, 11, -10, 0, 9),
    (-4, -11, 11, -15, -2, 10),
    (-6, -14, 16, -6, 0, 5),
    (-6, -14, 16, -10, 0, 9),
    (-6, -14, 16, -15, -2, 10),
    (0, 0, 11, -6, 0, 5),
    (0, 0, 11, -10, 0, 9),
    (0, 0, 11, -15, -2, 10),
    (0, 0, 16, -6, 0, 5),
    (0, 0, 16, -10, 0, 9),
    (0, 0, 16, -15, -2, 10),
    (0, 0, 22, -6, 0, 5),
    (0, 0, 22, -10, 0, 9),
    (0, 0, 22, -15, -2, 10),
    (-6, 9, 9, -6, 0, 5),
    (-6, 9, 9, -10, 0, 9),
    (-6, 9, 9, -15, -2, 10),
    (-9, 12, 15, -6, 0, 5),
    (-9, 12, 15, -10, 0, 9),
    (-9, 12, 15, -15, -2, 10),
    (-13, 14, 14, -6, 0, 5),
    (-13, 14, 14, -10, 0, 9),
    (-13, 14, 14, -15, -2, 10),
    (0, 0, -10, -9, 0, 6),
    (0, 0, -10, -13, 2, 11),
    (0, 0, -17, -9, 0, 6),
    (0, 0, -17, -13, 2, 11),
    (-8, 0, -7, -9, 0, 6),
    (-8, 0, -7, -13, 2, 11),
    (-11, -8, -8, -9, 0, 6),
    (-11, -8, -8, -13, 2, 11),
    (-16, 0, 0, -9, 0, 6),
    (-16, 0, 0, -13, 2, 11),
    (-21, -11, 1, -9, 0, 6),
    (-21, -11, 1, -13, 2, 11),
    (-14, 13, 2, -9, 0, 6),
    (-14, 13, 2, -13, 2, 11),
    (0, -15, 0, -9, 0, 6),
    (0, -15, 0, -13, 2, 11),
    (0, 15, 0, -9, 0, 6),
    (0, 15, 0, -13, 2, 11),
    (0, -20, 8, -9, 0, 6),
    (0, -20, 8, -13, 2, 11),
    (0, 20, 8, -9, 0, 6),
    (0, 20, 8, -13, 2, 11),
    (8, -10, 11, -9, 0, 6),
    (8, -10, 11, -13, 2, 11),
    (8, 10, 11, -9, 0, 6),
    (8, 10, 11, -13, 2, 11),
    (0, -11, 21, -9, 0, 6),
    (0, -11, 21, -13, 2, 11),
    (0, 11, 21, -9, 0, 6),
    (0, 11, 21, -13, 2, 11),
]


def free_arm(positions, spec):
    # A smooth pair of tucks. The first rolls up the fold opposite the
    # clasp. The second scoops the concealed return over the shirt sleeve.
    x,y,z = (positions*1000).T
    def smooth(u):
        t = np.clip(u,0,1)
        return t*t*(3-2*t)
    def bell(v,c,w):
        return np.exp(-((v-c)/w)**2)
    a,b,c,d,e,f = spec
    mask = smooth((x-26)/48)*smooth((37-y)/43)*smooth((1576-z)/69)
    face = mask*bell(x,99,68)*bell(y,-109,55)
    side = mask*bell(x,121,57)*bell(y,-28,47)
    return (face[:,None]*np.array((a,b,c)) + side[:,None]*np.array((d,e,f)))*.001


def crossing_pairs(vertices, faces):
    tree = BVHTree.FromPolygons(vertices.tolist(),faces)
    return {(a,b) for a,b in tree.overlap(tree) if a < b and not set(faces[a]) & set(faces[b])}


def native(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False, use_scripts=False)
    item = next(o for o in bpy.data.objects if "stormfold mantle" in o.name and o.get("asset_set")=="wayfarer")
    v = np.array([p.co for p in item.data.vertices])
    faces = [tuple(f.vertices) for f in item.data.polygons]
    before = crossing_pairs(v,faces)
    table = []
    for spec in TRIALS:
        delta = free_arm(v,spec)
        d = np.linalg.norm(delta,axis=1)*1000
        post = crossing_pairs(v+delta,faces)
        table.append((len(post-before),round(float(np.sqrt((d*d).mean())),3),round(float(d.max()),2)))
    print("NATIVE",len(v),"vertices",len(before),"self pairs",flush=True)
    return table


def poses(rig,names):
    joints={k:(rig.pose.bones[k],rig.data.bones[k].matrix_local.inverted()) for k in names}
    for action in bpy.data.actions:
        rig.animation_data.action=None
        for bone in rig.pose.bones:
            bone.matrix_basis.identity()
        rig.animation_data.action=action
        if action.slots:
            rig.animation_data.action_slot=action.slots[0]
        first,last=map(int,action.frame_range)
        for f in range(first,last+1):
            bpy.context.scene.frame_set(f)
            matrix={k:np.array(p.matrix @ bind) for k,(p,bind) in joints.items()}
            yield action.name,f,matrix


def patch(neck):
    painted=sorted({v for i,tri in enumerate(neck.faces) if "rose madder" in neck.labels[i] for v in tri})
    assert painted
    fields=[]
    for spec in TRIALS:
        delta=np.zeros_like(neck.rest)
        delta[painted]=free_arm(neck.rest[painted],spec)
        fields.append(delta)
    return np.array(fields)


def place(neck,fields,i,matrices):
    xyz=np.zeros_like(neck.rest)
    for name,(ids,weighted) in neck.groups.items():
        rows=weighted.copy()
        if i:
            rows[:,:3]+=fields[i,ids]*rows[:,3:4]
        xyz[ids]+=rows @ matrices[name][:3].T
    return BVHTree.FromPolygons(xyz.tolist(),neck.faces,all_triangles=True)


def inspect(models,fields,samples,trial_ids):
    # Report every frame touching cloth, leather and binding, including
    # frames with more than one material. The last two counts are triangle
    # pairs for the hard trim and the soft undersleeve respectively.
    data={}
    for tier,(neck,arm) in models.items():
        for action,f,matrix in samples:
            target=arm.tree(matrix)
            for i in trial_ids:
                result=data.setdefault((i,tier,action),np.zeros(7,dtype=int))
                pairs=place(neck,fields[tier],i,matrix).overlap(target)
                if not pairs:
                    continue
                labels=[arm.labels[j] for _,j in pairs]
                soft=labels.count("Cloth")
                leather=labels.count("Leather")
                trim=len(labels)-soft-leather
                result += [1, int(soft>0), int(leather>0), int(trim>0), int(soft<len(labels)),
                           len(labels)-soft, soft]
    summary={}
    for (i,tier,action),counts in data.items():
        if counts[0] and (len(trial_ids)<12 or i==0):
            print("POSE",i,tier,action,counts.tolist(),flush=True)
        summary.setdefault(i,{}).setdefault(tier,np.zeros(7,dtype=int))[:] += counts
    return summary


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("candidate",type=Path)
    parser.add_argument("--dictionary",type=Path,default=ASSETS / "shared-images.bin")
    parser.add_argument("--finalists",type=int,choices=range(1,8),default=4)
    args=parser.parse_args()
    native_file=args.candidate/"native/Oathbound-Armory.blend"
    assets=args.candidate/"assets/sculpture"
    manifest=json.loads((assets/"manifest.json").read_text())
    dictionary=args.dictionary.read_bytes()
    shape=native(native_file)
    rig=controls(native_file)
    models={}
    fields={}
    for name in ("hero","heroCombat"):
        model,_=PACK["load_catalog"](assets/(name+".glb.gz"),manifest[name],dictionary)
        neck=Surface(model,"neck")
        arm=Surface(model,"shoulders.L")
        print("MATERIALS",name,sorted(set(arm.labels)),flush=True)
        models[name]=(neck,arm)
        fields[name]=patch(neck)
    names=set().union(*(set(s.groups) for pair in models.values() for s in pair))
    frames=list(poses(rig,names))
    sample=[p for p in frames if any(s in p[0] for s in ("bow draw","glaive thrust","greatsword cleave",
            "staff cast","inscribe the kite","coppice split")) and p[1] in
            (0,5,10,12,13,15,17,20,24,31,36,41,46,55,64)]
    assert len(sample)>50
    print("FIT PROBE",len(sample),"of",len(frames),"frames",len(TRIALS),"trials",flush=True)
    print("ORDER all, cloth, leather, trim, hard, hard pairs, soft pairs",flush=True)
    data=inspect(models,fields,sample,list(range(len(TRIALS))))
    def rank(i):
        a=sum(data[i].values())
        new,rms,peak=shape[i]
        return (new>0,a[4],a[5],a[0],a[6],rms)
    eligible=[i for i in range(1,len(TRIALS)) if shape[i][2]<27 and shape[i][1]<7.5]
    candidates=sorted(eligible,key=rank)
    for i in [0]+candidates[:15]:
        print("FIT",i,TRIALS[i],shape[i],*[r.tolist() for r in data[i].values()],flush=True)
    # Include a gentle alternative and an alternate with very few soft
    # contacts, even when the hard-contact optimum has a different cut.
    mild=[i for i in eligible if shape[i][2]<16]
    soft=sorted(eligible,key=lambda i:(shape[i][0]>0, sum(data[i].values())[0], rank(i)))
    best=sorted(set([0,min(mild,key=rank),soft[0]]+candidates[:args.finalists]))
    all_data=inspect(models,fields,frames,best)
    for i in best:
        print("CHECKED",i,TRIALS[i],shape[i],*[r.tolist() for r in all_data[i].values()],flush=True)
    if len(frames)==1279:
        assert [r[0] for r in all_data[0].values()]==[89,88], "Review reference mismatch"


if __name__ == "__main__":
    main()
