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
    (0, 0, 0, 0, 0, 0, 0, 0),
    (5, 5, 6, 0, -2, 0, 0, 0),
    (5, 5, 6, 0, -2, 0, 0, 4),
    (5, 5, 6, 0, -2, 0, 0, 9),
    (5, 5, 6, 0, -2, 0, 0, 15),
    (6, 6, 7, 1, -3, 0, 0, 0),
    (6, 6, 7, 1, -3, 0, 0, 4),
    (6, 6, 7, 1, -3, 0, 0, 9),
    (6, 6, 7, 1, -3, 0, 0, 15),
    (7, 7, 10, 1, -3, 0, 0, 0),
    (7, 7, 10, 1, -3, 0, 0, 4),
    (7, 7, 10, 1, -3, 0, 0, 9),
    (7, 7, 10, 1, -3, 0, 0, 15),
    (6, 7, 10, 0, -4, 0, 0, 0),
    (6, 7, 10, 0, -4, 0, 0, 4),
    (6, 7, 10, 0, -4, 0, 0, 9),
    (6, 7, 10, 0, -4, 0, 0, 15),
    (8, 8, 12, 1, -4, 0, 0, 0),
    (8, 8, 12, 1, -4, 0, 0, 4),
    (8, 8, 12, 1, -4, 0, 0, 9),
    (8, 8, 12, 1, -4, 0, 0, 15),
    (8, 8, 13, -1, -6, 0, 0, 0),
    (8, 8, 13, -1, -6, 0, 0, 4),
    (8, 8, 13, -1, -6, 0, 0, 9),
    (8, 8, 13, -1, -6, 0, 0, 15),
    (5, 5, 7, 1, -6, 2, 0, 0),
    (5, 5, 7, 1, -6, 2, 0, 4),
    (5, 5, 7, 1, -6, 2, 0, 9),
    (5, 5, 7, 1, -6, 2, 0, 15),
    (4, 4, 6, 1, -7, -2, 0, 0),
    (4, 4, 6, 1, -7, -2, 0, 4),
    (4, 4, 6, 1, -7, -2, 0, 9),
    (4, 4, 6, 1, -7, -2, 0, 15),
    (3, 3, 5, 0, -8, 0, 0, 0),
    (3, 3, 5, 0, -8, 0, 0, 4),
    (3, 3, 5, 0, -8, 0, 0, 9),
    (3, 3, 5, 0, -8, 0, 0, 15),
    (0, 0, 0, 0, -11, 1, 0, 0),
    (0, 0, 0, 0, -11, 1, 0, 4),
    (0, 0, 0, 0, -11, 1, 0, 9),
    (0, 0, 0, 0, -11, 1, 0, 15),
    (0, 0, 0, 0, -12, 5, 2, 0),
    (0, 0, 0, 0, -12, 5, 2, 4),
    (0, 0, 0, 0, -12, 5, 2, 9),
    (0, 0, 0, 0, -12, 5, 2, 15),
    (0, 0, 0, 0, -17, -3, 2, 0),
    (0, 0, 0, 0, -17, -3, 2, 4),
    (0, 0, 0, 0, -17, -3, 2, 9),
    (0, 0, 0, 0, -17, -3, 2, 15),
    (6, 6, 8, 0, -5, 0, 5, 2),
    (6, 6, 8, 0, -5, 0, 5, 11),
    (6, 6, 8, 0, -5, 0, -5, 2),
    (6, 6, 8, 0, -5, 0, -5, 11),
    (6, 6, 8, 0, -4, 5, 0, 2),
    (6, 6, 8, 0, -4, 5, 0, 11),
    (6, 6, 8, 0, -4, -5, 0, 2),
    (6, 6, 8, 0, -4, -5, 0, 11),
    (6, 6, 8, 0, -8, 7, 5, 2),
    (6, 6, 8, 0, -8, 7, 5, 11),
    (6, 6, 8, 0, -8, -5, 5, 2),
    (6, 6, 8, 0, -8, -5, 5, 11),
    (6, 6, 8, 0, -8, 7, -6, 2),
    (6, 6, 8, 0, -8, 7, -6, 11),
    (6, 6, 8, 0, -8, -5, -6, 2),
    (6, 6, 8, 0, -8, -5, -6, 11),
    (6, 6, 8, 0, -12, 0, 10, 2),
    (6, 6, 8, 0, -12, 0, 10, 11),
    (6, 6, 8, 0, -12, 0, -10, 2),
    (6, 6, 8, 0, -12, 0, -10, 11),
    (6, 6, 8, 0, -17, 8, 9, 2),
    (6, 6, 8, 0, -17, 8, 9, 11),
    (6, 6, 8, 0, -17, -8, 10, 2),
    (6, 6, 8, 0, -17, -8, 10, 11),
]


def smooth(x):
    t = min(1,max(0,x))
    return t*t*(3-2*t)


def g(x,c,w):
    return exp(-(((x-c)/w)**2))


def adjust(j, t, spec):
    # Keep the selvedge above the glaive grip, the turning ridge clear of
    # the raised axe and the front pleat tucked on the inscription stroke.
    toe, ridge, front, screw, dx, dy, dz, rim = spec
    hem = g(j,59.15,4.8)*g(t,.035,.33)
    crest = g(j,64.35,3.85)*g(t,.52,.37)
    lap = g(j,57.4,4.1)*g(t,.58,.39)
    edge = g(j,62.0,9.4)*g(t,.95,.24)
    turn = smooth((j-46)/6)*smooth((80-j)/6)
    a = V((-toe,-.085*toe,.41*toe))*hem
    b = V((-ridge,screw,.075*ridge))*crest
    c = V((-front,-.22*screw,.13*front))*lap
    d = V((dx,dy,dz))*g(j,61.5,9)*g(t,.49,.72)
    return turn*(a+b+c+d+V((-rim,0,0))*edge)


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
        locations = {key:Counter() for key in models}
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
                    if full or i in (0,1,8,19,36,49):
                        touched={v for p,q in pairs for v in model.data.polygons[p].vertices}
                        locations[i].update(divmod(v,25) for v in touched)
                        if len(pairs)>0 and frame in (a,b):
                            print("REFERENCE",action.name,frame,len(pairs),flush=True)
                if full:
                    if cowl.overlap(brow):
                        stats[i][1]+=1
                    for k,group in enumerate((range(8,472,11),range(472,488)),2):
                        dist=min(cowl.find_nearest(hardware[j].co)[3] for j in group)
                        stats[i][k]=max(stats[i][k],round(1000*dist,4))
        for key,hits in locations.items():
            if hits:
                print("RELIEF POSITIONS",action.name,key,hits.most_common(6),flush=True)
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
