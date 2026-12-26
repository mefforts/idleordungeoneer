"""Native evaluation of original Bone Thrall burial garments against articulated long-bone surfaces.
Measures, rather than assumes, contact in the exact retained idle/travel/attack clips.
Intentional belt/shoulder attachments are excluded; results are not collision guarantees."""
import bpy,sys,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
out=Path(sys.argv[sys.argv.index('--')+1]);scene=bpy.context.scene
rig=next(r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')=='bone_thrall')
parts=[o for o in rig.children_recursive if o.type=='MESH']
panel_names=('long front burial apron','split hip shroud','over-the-shoulder funeral mantle')
panels=[o for o in parts if any(n in o.name.lower() for n in panel_names) and not o.get('fitted_finish')]
colliders=[o for o in parts if any(n in o.name.lower() for n in ('curved femur shaft','paired distal femoral condyles','heavy triangular tibia','independent fibula','humerus with deltoid ridge','separate radius','separate ulna','triangular shoulder blade','individually curved rib'))]
assert len(panels)==3 and len(colliders)>=10,(len(panels),len(colliders))
panel_samples={}
for o in panels:
 uv=o.data.uv_layers.active.data;tv={}
 for li,loop in enumerate(o.data.loops):tv.setdefault(loop.vertex_index,[]).append(float(uv[li].uv.y))
 # Freeze the original sampling list across masters, excluding stitched or
 # strapped top edges and the shoulder jewelry's intentional attachment.
 t0=.58 if 'over-the-shoulder' in o.name.lower() else .28
 panel_samples[o.name]=[i for i,v in sorted(tv.items()) if sum(v)/len(v)>=t0 and i%3==0]
 assert len(panel_samples[o.name])>100,(o.name,len(panel_samples[o.name]))
for tr in rig.animation_data.nla_tracks:tr.mute=True
clips=sorted([a for a in bpy.data.actions if a.name.startswith('bone_thrall • ')],key=lambda a:a.name)
rows=[];total=0;deep=0;max_depth=0
for a in clips:
 rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 for t in (.0,.17,.33,.5,.67,.83,1.):
  frame=round(a.frame_range[0]+t*(a.frame_range[1]-a.frame_range[0]));scene.frame_set(frame)
  dep=bpy.context.evaluated_depsgraph_get();dep.update();R=rig.matrix_world.inverted()
  meshes=[]
  for o in colliders:
   e=o.evaluated_get(dep);T=R@e.matrix_world
   vv=[T@v.co for v in e.data.vertices];ff=[tuple(p.vertices) for p in e.data.polygons]
   lo=Vector(tuple(min(v[i] for v in vv) for i in range(3)));hi=Vector(tuple(max(v[i] for v in vv) for i in range(3)))
   meshes.append((BVHTree.FromPolygons(vv,ff,all_triangles=False),lo,hi,o.name))
  for p in panels:
   e=p.evaluated_get(dep);T=R@e.matrix_world;values=[]
   for idx in panel_samples[p.name]:
    v=T@e.data.vertices[idx].co;d=0.
    for b,lo,hi,n in meshes:
     if not all(lo[i]-.003<=v[i]<=hi[i]+.003 for i in range(3)):continue
     q,norm,face,dist=b.find_nearest(v)
     if q is not None and norm is not None and (v-q).dot(norm)<-.0007:d=max(d,dist)
    values.append(d)
   n=len(values);hit=sum(v>.004 for v in values);md=max(values,default=0)
   total+=n;deep+=hit;max_depth=max(max_depth,md)
   rows.append(dict(clip=a.name,frame=frame,panel=p.name,samples=n,deep=hit,maxDepth=md))
result=dict(samples=total,deepSamples=deep,maxDepth=max_depth,frames=len(rows),threshold=.004,rows=rows)
out.write_text(json.dumps(result,indent=2)+'\n')
print('THRALL NATIVE CLOTH CONTACT '+json.dumps({k:v for k,v in result.items() if k!='rows'}),flush=True)
