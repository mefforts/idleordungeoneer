"""Refine actual evaluated garment contact while retaining the original baked cloth rig."""
import bpy,bmesh,math,statistics,json,sys,re
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');scene=bpy.context.scene
rig.hide_set(False);rig.hide_viewport=False
saved_tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in saved_tracks:t.mute=True
mesh=[o for o in bpy.data.objects if o.type=='MESH']
saved_hidden={o:(o.hide_viewport,o.hide_get()) for o in mesh}
def solid(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 edges=len(bm.edges);closed=edges and sum(e.is_manifold for e in bm.edges)/edges>.97
 bm.free();return bool(closed)
def show(objects):
 for o in mesh:o.hide_viewport=o not in objects;o.hide_set(o not in objects)
 bpy.context.view_layer.update()
def build(o,deps):
 e=o.evaluated_get(deps);m=e.to_mesh();M=e.matrix_world
 V=[M@v.co for v in m.vertices];F=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear()
 if not V or not F:return None
 mi=Vector([min(v[k] for v in V) for k in range(3)]);ma=Vector([max(v[k] for v in V) for k in range(3)])
 return (o.name,BVHTree.FromPolygons(V,F),mi,ma)
def points(o,deps):
 e=o.evaluated_get(deps);m=e.to_mesh();M=e.matrix_world;uv=m.uv_layers.active
 # Boundary trim and the pinned upper rows intentionally intersect their
 # own stitched anchor and rigid belt. Audit the freely draped inner cloth.
 uvmap={}
 if uv:
  for p in m.polygons:
   for li in p.loop_indices:
    v=m.loops[li].vertex_index;uvmap.setdefault(v,uv.data[li].uv.copy())
 result=[]
 for v in m.vertices:
  if v.index%23:continue
  q=uvmap.get(v.index)
  if q is not None and (q.y>.81 or q.x<.025 or q.x>.975):continue
  result.append((v.index,M@v.co))
 e.to_mesh_clear();return result
def inside(tree,p):
 # Rays along a non-axis-aligned direction. Require two independent
 # parity tests for a genuine interior rather than a tangential boundary.
 n=0
 for dir in [Vector((.981,.144,.129)).normalized(),Vector((-.233,.954,.188)).normalized()]:
  origin=p.copy();crossings=0
  for i in range(12):
   hit,normal,idx,dist=tree.ray_cast(origin,dir,3)
   if hit is None:break
   crossings+=1;origin=hit+dir*.00012
  n+=crossings%2
 return n==2
# Restrict corrections to the real surfaces identified by the full audit.
# Union the armor variants because the shared cloth controls drive all kits.
coll=[o for o in mesh if re.search(r'Continuous fitted leg|calf and flexed ankle leather|sculpted convex greave|Patella guard|Tailored gambeson .*anatomical torso|Curved back plate',o.name,re.I) and solid(o)]
panels=[o for o in mesh if ('cloak • double-sided tailored textile' in o.name.lower() or 'oath scarf' in o.name.lower() and 'double-sided tailored textile' in o.name.lower()) and o.get('asset_set') in ('wayfarer','oathbound','riftwarden')]
assert len(panels)==5,[(o.name,o.get('asset_set')) for o in panels]
show(set(coll+panels))
P=rig.pose.bones;old=rig.animation_data.action;oldframe=scene.frame_current
names=[b.name for b in P if re.match(r'cloth\.(cape|streamL|streamR)\.\d+\.\d+$',b.name)]
usable=[n for n in names if int(n.split('.')[-2])>0]
ind={n:i for i,n in enumerate(usable)}
assert len(usable)==32,(len(usable),names)
# A correction is only a translation of an existing cloth control. It does
# not reskin embroidery, alter the character's body, or move pinned seams.
neighbors=[]
for n in usable:
 parts=n.split('.');panel=parts[1];j,i=map(int,parts[-2:])
 near=[]
 for dj,di in ((1,0),(-1,0),(0,1),(0,-1)):
  key=f'cloth.{panel}.{j+dj:02d}.{i+di:02d}'
  if key in ind:near.append(ind[key])
 neighbors.append(near)
caps=np.array([.115 if '.cape.' in n else .048 for n in usable])
samples={}
for o in panels:
 uv=o.data.uv_layers.active;uvmap={}
 for p in o.data.polygons:
  for li in p.loop_indices:
   i=o.data.loops[li].vertex_index;uvmap.setdefault(i,uv.data[li].uv.copy())
 vset=[]
 for v in o.data.vertices:
  if v.index%13:continue
  q=uvmap.get(v.index)
  if q is not None and (q.y>.81 or q.x<.020 or q.x>.980):continue
  w=[(ind[o.vertex_groups[g.group].name],g.weight) for g in v.groups if o.vertex_groups[g.group].name in ind and g.weight>.0001]
  if w:vset.append((v.index,w))
 samples[o]=vset
print('ACTUAL CLOTH FIT INVENTORY',len(usable),len(coll),[(o.name,len(v)) for o,v in samples.items()],flush=True)
def direction(o,back):
 if 'scarf' not in o.name.lower():return back
 side=-1 if 'scarf R' in o.name else 1
 D=P['chest'].matrix@P['chest'].bone.matrix_local.inverted()
 q=rig.matrix_world.to_3x3()@D.to_3x3()@Vector((side*.73,.85,.04))
 return q.normalized()
def constraints():
 dg=bpy.context.evaluated_depsgraph_get();dg.update()
 trees=[q for o in coll if (q:=build(o,dg))]
 D=P['chest'].matrix@P['chest'].bone.matrix_local.inverted()
 back=(rig.matrix_world.to_3x3()@D.to_3x3()@Vector((0,1,0))).normalized()
 out=[]
 for o in panels:
  e=o.evaluated_get(dg);m=e.to_mesh();M=e.matrix_world;dir=direction(o,back)
  assert len(m.vertices)==len(o.data.vertices),(o.name,len(m.vertices))
  scarf='scarf' in o.name.lower()
  for index,w in samples[o]:
   p=M@m.vertices[index].co;required=0.
   for name,tree,mi,ma in trees:
    if scarf and not re.search(r'Tailored gambeson|Curved back plate',name,re.I):continue
    if not scarf and re.search(r'Tailored gambeson|Curved back plate',name,re.I):continue
    if any(p[k]<mi[k]-.003 or p[k]>ma[k]+.003 for k in range(3)):continue
    hit,n,idx,d=tree.find_nearest(p)
    if d is None:continue
    sign=(p-hit).dot(n)
    if sign<0 and d>.001 and inside(tree,p):
     exitp,_,_,exitdist=tree.ray_cast(p,dir,.28)
     if exitp is not None:required=max(required,exitdist+.005)
    elif sign>=0 and d<.004 and n.dot(dir)>.25:
     required=max(required,(.004-d)/max(.3,n.dot(dir)))
   if required>.0001:out.append((w,min(.12 if not scarf else .055,required)))
  e.to_mesh_clear()
 return out,back
def solve(c):
 x=np.zeros(len(usable))
 # Satisfy the largest actual mesh-contact inequalities first; each one
 # distributes only the necessary translation over its real skin weights.
 for _ in range(8):
  for w,r in sorted(c,key=lambda x:-x[1]):
   residual=r-sum(x[i]*v for i,v in w)
   if residual<=.0001:continue
   denom=sum(v*v for i,v in w)
   for i,v in w:x[i]=min(caps[i],x[i]+residual*v/max(.0001,denom))
 # Bound the local gradient. Adjacent cloth controls share the deformation
 # and the existing artist-cut folds/embroidery remain continuous.
 for _ in range(3):
  prev=x.copy()
  for i,near in enumerate(neighbors):
   for j in near:x[i]=max(x[i],min(caps[i],max(prev[j]*.20,prev[j]-.040)))
 return x
allactions=[a for a in bpy.data.actions if a.name.startswith(('Armory • ','Attack • ','Defeat • ','Evade • ','Guard • ','Idle • ','Run • '))]
assert len(allactions)==21,len(allactions)
protected=['weapon.L','weapon.R','foot.L','foot.R','hand.L','hand.R','pelvis','chest']
for a in allactions:
 rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 first,last=map(round,a.frame_range);frames=list(range(first,last+1));raw=[];counts=[]
 for frame in frames:
  scene.frame_set(frame);bpy.context.view_layer.update()
  c,back=constraints();raw.append(solve(c));counts.append(len(c))
 raw=np.array(raw);loop=a.name.endswith(('stance','advance','drawn weapon','forward','brace'))
 if loop:
  shared=np.maximum(raw[0],raw[-1]);raw[0]=shared;raw[-1]=shared
 smooth=raw.copy()
 # Temporal max-envelope preserves every individual contact constraint
 # while easing into and out of it across adjacent 24 fps native frames.
 for i in range(len(frames)):
  for offset,blend in ((-3,.15),(-2,.35),(-1,.72),(1,.72),(2,.35),(3,.15)):
   j=i+offset
   if loop:j=j%(len(frames)-1)
   if 0<=j<len(frames):smooth[i]=np.maximum(smooth[i],raw[j]*blend)
 if loop:
  end=np.maximum(smooth[0],smooth[-1]);smooth[0]=end;smooth[-1]=end
 worst=0;affected=0
 for idx,frame in enumerate(frames):
  scene.frame_set(frame);bpy.context.view_layer.update()
  prev={n:P[n].matrix.copy() for n in protected}
  D=P['chest'].matrix@P['chest'].bone.matrix_local.inverted()
  for i,n in enumerate(usable):
   amount=float(smooth[idx,i])
   if amount<.00001:continue
   b=P[n];M=b.matrix.copy()
   local=Vector((0,1,0)) if '.cape.' in n else Vector(((1 if '.streamL.' in n else -1)*.73,.85,.04)).normalized()
   direction0=(D.to_3x3()@local).normalized();M.translation+=direction0*amount;b.matrix=M
   b.keyframe_insert('location',frame=frame,group=b.name);affected+=1
  bpy.context.view_layer.update()
  worst=max(worst,max(abs(P[n].matrix[i][j]-M[i][j]) for n,M in prev.items() for i in range(4) for j in range(4)))
 assert worst<.00001,(a.name,worst)
 print('NATIVE CLOTH CONTACT FIT',a.name,len(frames),'constraints',sum(counts),'keyed control poses',affected,'max translation',round(float(np.max(smooth)),5),'protected matrix drift',worst,flush=True)
rig.animation_data.action=old
if old and getattr(old,'slots',None):rig.animation_data.action_slot=old.slots[0]
scene.frame_set(oldframe)
for o,(hv,hs) in saved_hidden.items():o.hide_viewport=hv;o.hide_set(hs)
for t,m in saved_tracks:t.mute=m
bpy.context.view_layer.update()
scene['cloth_contact_refinement']='Directional native garment control corrections constrained by actual closed posed anatomy and armor BVHs; pinned rows, original UVs, all garment and embroidery weights and non-cloth animation paths retained.'
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
