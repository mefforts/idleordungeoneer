"""Measure hardware seating and cloth contacts on each original and additive motion."""
import bpy,sys,os
from pathlib import Path
out=Path(sys.argv[sys.argv.index("--")+1])
out.mkdir(exist_ok=True,parents=True)
hero=Path(__file__).resolve().parents[1]
scene=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=="ARMATURE")
for tr in rig.animation_data.nla_tracks:tr.mute=True
clips=["watch/Ash-Branch.blend","cut/Ash-Fall.blend","parry/Lantern-Parry.blend",
 "labor/Iron-Vigil.blend","timber/Timber-Stations.blend","warding/Warding-Stations.blend","salvage/Salvage-Stations.blend"]
expected=21
assert len(bpy.data.actions)==expected
for n,add in zip(clips,[1,1,1,2,2,2,3],strict=True):
 p=hero/n
 if n.startswith("salvage/") and not p.is_file():continue
 assert p.is_file(),n
 with bpy.data.libraries.load(str(p)) as (a,b):b.actions=list(a.actions)
 expected+=add
 assert len(bpy.data.actions)==expected,n

from mathutils.bvhtree import BVHTree
from collections import Counter
import json
def obj(n):
 return next(o for o in bpy.data.objects if n in o.name and o.get("asset_set") in ("wayfarer","base"))
parts={
 "cloak":obj("wayfarer cloak • double-sided tailored textile"),
 "left":obj("L forged crown"),
 "sleeve":obj("Continuous sleeve L"),
 "cowl":obj("stormfold mantle"),
 "knot":obj("oak clasp and split knot"),
 "trail":obj("Wayfarer scarf L"),
 "short":obj("Wayfarer scarf R"),
 "head":obj("continuous craniofacial sculpture"),
 "cap":obj("R forged crown"),
 "lame":obj("R articulated upper lame"),
 "right":obj("Continuous sleeve R"),
}
# The accessory library also contains narrow edge strips. Require
# the physical shell, not its decorative hem.
assert all(len(parts[k].data.vertices)==800 for k in ('cap','lame','left'))
assert len(bpy.data.actions) in (30,33)
for o in bpy.data.objects:
 if o.type=="MESH":
  o.hide_viewport=o not in parts.values()
  if not o.hide_viewport:o.hide_set(False)
rig.hide_viewport=False
rig.hide_set(False)
# Leave all decorative meshes on the source file. Only the control
# surfaces above participate in this disposable collision review.
keep=set(parts.values())
bpy.data.batch_remove(ids=[o for o in bpy.data.objects if o.type=="MESH" and o not in keep])
# The scarf's swept boundary is well below the eyes in every motion.
# Keep the full carved face up to the ear slot to test chin clearance.
indices=[tuple(f.vertices) for f in parts['head'].data.polygons if min(parts['head'].data.vertices[i].co.z for i in f.vertices)<1.664]
chin_ids=sorted(set(i for f in indices for i in f))
remap={i:k for k,i in enumerate(chin_ids)}
chin_faces=[tuple(remap[i] for i in f) for f in indices]
targets=[
 ("trail","cloak"),("trail","left"),("trail","sleeve"),
 ("short","cloak"),("short","left"),("short","sleeve"),
 ("short","trail"),("cowl","head"),("cap","head"),
 ("cap","right"),("lame","right"),("cowl","cap"),("cowl","left")]
def mm(x):return round(x*1e3,4)
results=[]
step=int(os.environ.get("FIT_STEP","1"))
assert 1<=step<=12
for act in bpy.data.actions:
 rig.animation_data.action=None
 for p in rig.pose.bones:p.matrix_basis.identity()
 rig.animation_data.action=act
 if act.slots:rig.animation_data.action_slot=act.slots[0]
 f0,f1=map(int,act.frame_range)
 frames=sorted(set(range(f0,f1+1,step))|{f1})
 row=dict(name=act.name,frames=len(frames),hits={})
 clasp=[]
 knot=[]
 for f in frames:
  scene.frame_set(f)
  deps=bpy.context.evaluated_depsgraph_get()
  bvh={}
  for k,o in parts.items():
   if k=='knot':continue
   if k=='head':
    data=o.evaluated_get(deps).data.vertices
    bvh[k]=BVHTree.FromPolygons([data[i].co for i in chin_ids],chin_faces)
   else:bvh[k]=BVHTree.FromObject(o,deps)
  hardware=parts['knot'].evaluated_get(deps).data.vertices
  # Near-face samples on the acorn and the first row beneath the knot.
  clasp.append(min(bvh['cowl'].find_nearest(hardware[i].co)[3] for i in range(8,472,11)))
  knot.append(min(bvh['cowl'].find_nearest(hardware[i].co)[3] for i in range(472,488)))
  for a,b in targets:
   hits=bvh[a].overlap(bvh[b])
   if not hits:continue
   key=a+'-'+b
   hit=row['hits'].setdefault(key,dict(frames=0,peakPairs=0,peakFrame=0))
   hit['frames']+=1
   if len(hits)>hit['peakPairs']:hit.update(peakPairs=len(hits),peakFrame=f)
   if a in ('trail','short'):
    far=max((i%782)//17 for p,q in hits for i in parts[a].data.polygons[p].vertices)
    if far>hit.get('far',-1):hit.update(far=far,farFrame=f)
 row.update(claspMm=mm(max(clasp)),knotMm=mm(max(knot)))
 results.append(row)
 print("Drape",act.name,row['frames'],row['claspMm'],row['knotMm'],[(k,v['frames'],v.get('far',0)) for k,v in row['hits'].items()],flush=True)
total=Counter()
for row in results:
 for k,v in row['hits'].items():total[k]+=v['frames']
report=dict(step=step,actions=len(results),frames=sum(r['frames'] for r in results),summary=total,poses=results)
(out/"contacts.json").write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n")
print("CONTACTS",report['actions'],report['frames'],dict(total),flush=True)
