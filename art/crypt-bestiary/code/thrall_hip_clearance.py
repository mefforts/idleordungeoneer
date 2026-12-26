"""Pose-aware corrective fitting for existing Bone Thrall split hip shroud and apron.
Resolve measured bone contacts with bounded native rest-space corrections; keep UV pairs,
rig, weighted seams and authored garment thickness. Review gate uses paired actual BVHs."""
import bpy,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);scene=bpy.context.scene
rig=next(r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')=='bone_thrall')
parts=[o for o in rig.children_recursive if o.type=='MESH']
panels=[o for o in parts if any(n in o.name.lower() for n in ('long front burial apron','split hip shroud')) and not o.get('fitted_finish')]
bones=[o for o in parts if any(n in o.name.lower() for n in ('curved femur shaft','paired distal femoral condyles','heavy triangular tibia','independent fibula'))]
assert len(panels)==2 and len(bones)>=8
groups={};original={}
for o in panels:
 original[o.name]=[v.co.copy() for v in o.data.vertices];m=o.data;uv=m.uv_layers.active.data;uvv={}
 for i,l in enumerate(m.loops):uvv.setdefault(l.vertex_index,[]).append(tuple(uv[i].uv))
 pairs={}
 for i,values in uvv.items():
  u,t=(sum(v[j] for v in values)/len(values) for j in range(2))
  if t>=.28:pairs.setdefault((round(u,4),round(t,4)),[]).append(i)
 groups[o.name]=pairs
for tr in rig.animation_data.nla_tracks:tr.mute=True
clips=sorted([a for a in bpy.data.actions if a.name.startswith('bone_thrall • ')],key=lambda a:a.name)
for iteration in range(4):
 correction={o.name:{k:Vector((0,0,0)) for k in groups[o.name]} for o in panels}
 counts={o.name:{k:0 for k in groups[o.name]} for o in panels}
 for a in clips:
  rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
  for ratio in (0,.17,.33,.5,.67,.83,1):
   scene.frame_set(round(a.frame_range[0]+ratio*(a.frame_range[1]-a.frame_range[0])))
   dep=bpy.context.evaluated_depsgraph_get();dep.update();R=rig.matrix_world.inverted()
   bb=[]
   for o in bones:
    e=o.evaluated_get(dep);T=R@e.matrix_world
    vv=[T@v.co for v in e.data.vertices];ff=[tuple(p.vertices) for p in e.data.polygons]
    lo=Vector(tuple(min(v[i] for v in vv) for i in range(3)));hi=Vector(tuple(max(v[i] for v in vv) for i in range(3)))
    bb.append((BVHTree.FromPolygons(vv,ff),lo,hi))
   for o in panels:
    e=o.evaluated_get(dep);A=R@e.matrix_world
    rest=R@o.matrix_world
    for key,ids in groups[o.name].items():
     best=None;bd=0.;idx=ids[0]
     for index in ids:
      p=A@e.data.vertices[index].co
      for b,lo,hi in bb:
       if not all(lo[j]-.003<=p[j]<=hi[j]+.003 for j in range(3)):continue
       q,n,_,dist=b.find_nearest(p)
       if q is not None and n is not None and (p-q).dot(n)<-.0007 and dist>.003 and dist>bd:
        # Prefer moving the right hip drape laterally, or apron frontward,
        # instead of pulling it across the leg to the opposite surface.
        outward=Vector((1,.18,0)) if 'split hip' in o.name.lower() else Vector((0,-1,0))
        normal=(n*.60+outward*.80).normalized()
        if normal.dot(outward)<.12:normal=outward.normalized()
        best=normal*(dist+.004);bd=dist;idx=index
     if best is None:continue
     v=o.data.vertices[idx];M=Matrix(((0,0,0),(0,0,0),(0,0,0)));weight=0.
     for g in v.groups:
      pb=rig.pose.bones.get(o.vertex_groups[g.group].name)
      if pb and g.weight>0:
       M+=(pb.matrix@pb.bone.matrix_local.inverted()).to_3x3()*g.weight;weight+=g.weight
     if weight>0:
      try:d=rest.to_3x3().inverted()@(M.inverted()@best)
      except ValueError:d=rest.to_3x3().inverted()@best
     else:d=rest.to_3x3().inverted()@best
     correction[o.name][key]+=d;counts[o.name][key]+=1
 for o in panels:
  pairs=groups[o.name];values={k:(correction[o.name][k]/max(1,counts[o.name][k])) for k in pairs}
  # Share a correction on each UV-matched front/back pair. Smooth a narrow
  # neighborhood in UV, taper at the strap and never alter original weights.
  for k,ids in pairs.items():
   u,t=k;near=[(v,math.exp(-((u-q[0])/.11)**2-((t-q[1])/.12)**2)) for q,v in values.items() if abs(u-q[0])<.17 and abs(t-q[1])<.19]
   d=sum((v*w for v,w in near),Vector((0,0,0)))/max(1e-9,sum(w for _,w in near))
   d=d*.67*min(1,max(0,(t-.28)/.25))
   if d.length>.012:d=d.normalized()*.012
   for i in ids:
    p=o.data.vertices[i].co+d;disp=p-original[o.name][i]
    if disp.length>.048:p=original[o.name][i]+disp.normalized()*.048
    o.data.vertices[i].co=p
  o.data.update()
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
rig['hip_cloth_contact_corrective_v1']=True
print('THRALL HIP FIT',[(o.name,max((v.co-original[o.name][i]).length for i,v in enumerate(o.data.vertices))) for o in panels],flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
