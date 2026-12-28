"""Study candidate relief fields on a Crosswind armory without saving it.

python art/armory/crosswind/relief_probe.py build/crosswind/native/Oathbound-Armory.blend
"""
from argparse import ArgumentParser
import ast
from collections import Counter
from math import exp
from pathlib import Path

import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

HERE = Path(__file__).resolve().parent
source = (HERE / "cowl.py").read_text()
assert "taper=seam*g(j,64.5-1.15*u,8.15)" in source and "def adjust(" not in source
selvedge = ast.literal_eval(source.split("selvedge=",1)[1].split("assert len(mantle",1)[0].strip())
assert len(selvedge) == 25
trials = [
    (0, 0, 0, 64, 8, 0, 0.54),
    (-6, -1, 0, 64, 8, 4, 0.55),
    (-10, 0, 0, 64, 8, 5, 0.6),
    (-14, 0, 0, 64, 8, 4, 0.59),
    (-18, 0, 0, 64, 8, 4, 0.61),
    (-23, 0, 0, 64, 8.5, 4, 0.63),
    (-8, 1, 0, 60, 8, 2, 0.62),
    (-12, 2, 1, 60.5, 8, 3, 0.61),
    (-16, 2, 1, 61, 8, 3, 0.6),
    (-22, 3, 0, 61.5, 8, 5, 0.64),
    (-8, -1, 0, 68, 7, 2, 0.61),
    (-12, -1, 0, 67.5, 7.8, 2, 0.61),
    (-16, -2, 1, 67, 8, 3, 0.64),
    (-22, -3, 1, 67.5, 8.5, 4, 0.64),
    (-12, 0, 0, 64, 10, 7, 0.67),
    (-14, 0, 0, 64, 11, 8, 0.7),
    (-18, 1, 0, 64, 11, 8, 0.68),
    (-22, 2, 0, 64, 11, 7, 0.67),
    (-26, 2, 1, 64, 11, 7, 0.69),
    (-12, 0, -1, 63, 9, 5, 0.35),
    (-16, 0, -1, 63, 9, 7, 0.37),
    (-18, 0, -2, 63, 10, 9, 0.44),
    (-22, -1, 0, 63, 11, 9, 0.44),
    (-12, -7, 3, 64, 9, 4, 0.58),
    (-18, -8, 4, 64, 9, 3, 0.58),
    (-12, 7, 3, 64, 9, 5, 0.58),
    (-18, 9, 4, 64, 9, 4, 0.58),
    (-14, 1, 5, 64, 10, 7, 0.54),
    (-18, 1, 9, 64, 10, 6, 0.59),
    (-22, 2, 10, 64, 10, 7, 0.58),
    (-24, 0, 3, 63, 12, 6, 0.73),
    (-28, 0, 2, 64, 12, 5, 0.78),
    (-32, 0, 1, 64, 12, 5, 0.74),
]


def smooth(x):
    t = min(1,max(0,x))
    return t*t*(3-2*t)


def g(x,c,w):
    return exp(-(((x-c)/w)**2))


def adjust(j, t, spec):
    # Shape the lower pleat on the offhand side. Preserve the collar
    # binding, the pin on the opposite breast and the knot at the nape.
    dx, dy, dz, center, width, lift, top = spec
    edge = 1-smooth((t-.21)/.36)
    fall = 1-smooth((t-top)/(.97-top))
    turn = smooth((j-50)/5)*smooth((77-j)/5)
    weight = turn*fall*g(j, center-1.75*t, width)
    return weight*V((dx*(1-.18*edge),dy,dz+lift*edge))


def shift(index, spec):
    j, k = divmod(index, 25)
    return adjust(j, selvedge[k][0], spec)*.001


def actor(path):
    bpy.ops.wm.open_mainfile(filepath=str(path.resolve()), load_ui=False, use_scripts=False)
    rig, = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    assert len(rig.data.bones) == 213 and len(bpy.data.actions) == 21 and rig.get("crosswind_cowl")
    for tr in rig.animation_data.nla_tracks:
        tr.mute = True
    names = ["watch/Ash-Branch", "cut/Ash-Fall", "parry/Lantern-Parry", "labor/Iron-Vigil",
             "timber/Timber-Stations", "warding/Warding-Stations", "salvage/Salvage-Stations"]
    for n in names:
        p = HERE.parent / (n + ".blend")
        if n.startswith("salvage/") and not p.is_file():
            continue
        with bpy.data.libraries.load(str(p), link=False) as (lib, batch):
            batch.actions = list(lib.actions)
    assert len(bpy.data.actions) in (30,33)
    def obj(s):
        return next(o for o in bpy.data.objects if s in o.name and o.get("asset_set") in ("wayfarer","base"))
    base = obj("stormfold mantle")
    crown = obj("L forged crown")
    head = obj("continuous craniofacial sculpture")
    pin = obj("oak clasp and split knot")
    assert len(base.data.vertices)==2200 and len(crown.data.vertices)==800
    keep = {base, crown, head, pin, rig}
    bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.type == "MESH" and o not in keep])
    for o in keep:
        o.hide_set(False)
        o.hide_viewport=False
    return rig, base, crown, head, pin


def self_contacts(obj):
    faces = [tuple(p.vertices) for p in obj.data.polygons]
    tree = BVHTree.FromPolygons([v.co for v in obj.data.vertices], faces)
    return {(a,b) for a,b in tree.overlap(tree) if a < b and not set(faces[a]) & set(faces[b])}


def alternatives(base):
    models, extra, weights = {0:base}, {0:0}, {0:0}
    previous = self_contacts(base)
    for i, spec in enumerate(trials[1:],1):
        obj = base.copy()
        obj.data = base.data.copy()
        bpy.context.scene.collection.objects.link(obj)
        obj.hide_set(False)
        cost = 0.
        for v in obj.data.vertices:
            move = shift(v.index,spec)
            v.co += move
            cost += move.length_squared
        obj.data.update()
        models[i] = obj
        extra[i] = len(self_contacts(obj)-previous)
        weights[i] = round(1000*(cost/2200)**.5,3)
    print("RELIEF",len(models),"variants; self contacts in reference",len(previous),flush=True)
    return models, extra, weights


def sample(rig, models, actions, crown, head, pin, full=False):
    lower = [tuple(p.vertices) for p in head.data.polygons
             if min(head.data.vertices[v].co.z for v in p.vertices)<1.664]
    chin = sorted({i for p in lower for i in p})
    remap = {v:i for i,v in enumerate(chin)}
    faces = [tuple(remap[i] for i in p) for p in lower]
    stats = {i:[0,0,0.,0.] for i in models}
    n = 0
    for action in actions:
        rig.animation_data.action=None
        for bone in rig.pose.bones:
            bone.matrix_basis.identity()
        rig.animation_data.action=action
        if action.slots:
            rig.animation_data.action_slot=action.slots[0]
        a,b = map(int,action.frame_range)
        locations = Counter()
        for frame in range(a,b+1):
            n+=1
            bpy.context.scene.frame_set(frame)
            deps=bpy.context.evaluated_depsgraph_get()
            left=BVHTree.FromObject(crown,deps)
            if full:
                vertices=head.evaluated_get(deps).data.vertices
                brow=BVHTree.FromPolygons([vertices[j].co for j in chin],faces)
                hardware=pin.evaluated_get(deps).data.vertices
            for i,model in models.items():
                cowl=BVHTree.FromObject(model,deps)
                pairs=cowl.overlap(left)
                if pairs:
                    stats[i][0]+=1
                    if i==0:
                        touched={v for p,q in pairs for v in model.data.polygons[p].vertices}
                        locations.update(divmod(v,25) for v in touched)
                        if len(pairs)>0 and frame in (a,b):
                            print("REFERENCE",action.name,frame,len(pairs),flush=True)
                if full:
                    if cowl.overlap(brow):
                        stats[i][1]+=1
                    for k,group in enumerate((range(8,472,11),range(472,488)),2):
                        dist=min(cowl.find_nearest(hardware[j].co)[3] for j in group)
                        stats[i][k]=max(stats[i][k],round(1000*dist,4))
        if locations:
            print("RELIEF POSITIONS",action.name,locations.most_common(8),flush=True)
    print("SAMPLED",len(actions),n,"frames",flush=True)
    return stats


def main():
    opts=ArgumentParser(description=__doc__)
    opts.add_argument("master",type=Path)
    opts.add_argument("--finalists",type=int,default=4,choices=range(1,11))
    args=opts.parse_args()
    rig, base, crown, head, pin=actor(args.master)
    models, extra, weights=alternatives(base)
    cases=[a for a in bpy.data.actions if any(k in a.name for k in ("glaive thrust","coppice split","inscribe the kite"))]
    assert len(cases)==3
    table=sample(rig, models, cases, crown, head, pin)
    assert table[0][0]==32, ("Expected the first relief reconstruction",table[0])
    ranked=sorted(range(1,len(trials)),key=lambda i:(table[i][0],extra[i],weights[i]))
    for i in ranked:
        print("STUDY",i,"contacts",table[i][0],"new crossing pairs",extra[i],"RMS mm",weights[i],trials[i],flush=True)
    final=[0]+ranked[:args.finalists]
    chosen={i:models[i] for i in final}
    bpy.data.batch_remove(ids=[o for i,o in models.items() if i not in chosen])
    table=sample(rig,chosen,list(bpy.data.actions),crown,head,pin,True)
    for i in final:
        print("FINALIST",i,"left chin clasp knot",table[i],"new crossings",extra[i],trials[i],flush=True)


if __name__=="__main__":
    main()
