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
caps=np.array([.205 if '.cape.' in n else .062 for n in usable])
samples={}
for o in panels:
 uv=o.data.uv_layers.active;uvmap={}
 for p in o.data.polygons:
  for li in p.loop_indices:
   i=o.data.loops[li].vertex_index;uvmap.setdefault(i,uv.data[li].uv.copy())
 vset=[]
 for v in o.data.vertices:
  if v.index%7:continue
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
 pelvis=P['pelvis'].matrix@P['pelvis'].bone.matrix_local.inverted()
 chest_back=(rig.matrix_world.to_3x3()@D.to_3x3()@Vector((0,1,0))).normalized()
 pelvis_back=(rig.matrix_world.to_3x3()@pelvis.to_3x3()@Vector((0,1,0))).normalized()
 # The trailing cape must pass behind both the turning chest and the
 # independently rotating hips. Its outward bias follows the pelvis.
 back=(chest_back*.36+pelvis_back*.64).normalized()
 out=[]
 for o in panels:
  e=o.evaluated_get(dg);m=e.to_mesh();M=e.matrix_world;prefer=direction(o,back)
  assert len(m.vertices)==len(o.data.vertices),(o.name,len(m.vertices))
  scarf='scarf' in o.name.lower()
  for index,w in samples[o]:
   p=M@m.vertices[index].co
   for name,tree,mi,ma in trees:
    if scarf and not re.search(r'Tailored gambeson|Curved back plate',name,re.I):continue
    if not scarf and re.search(r'Tailored gambeson|Curved back plate',name,re.I):continue
    if any(p[k]<mi[k]-.003 or p[k]>ma[k]+.003 for k in range(3)):continue
    hit,n,idx,d=tree.find_nearest(p)
    if d is None:continue
    sign=(p-hit).dot(n)
    if sign<0 and d>.0008 and inside(tree,p):
     # Choose an actual BVH exit direction. Let the cloth slide diagonally
     # around a calf or hip only when that is also directed to its outside.
     cand=[prefer]
     if not scarf:
      axis=(rig.matrix_world.to_3x3()@pelvis.to_3x3()@Vector((1,0,0))).normalized()
      cand.extend([(prefer+axis*.85).normalized(),(prefer-axis*.85).normalized()])
      if n.dot(prefer)>.13:cand.append((n*.70+prefer*.30).normalized())
      cand.append((prefer*.76+Vector((0,0,1))*.24).normalized())
     elif n.dot(prefer)>.18:cand.append((n*.62+prefer*.38).normalized())
     options=[]
     for q in cand:
      exitp,_,_,dist=tree.ray_cast(p,q,.33)
      if exitp is not None:
       # A modest preference for a physically rearward displacement,
       # balancing visual continuity against excessive stretch.
       options.append((dist*(1+.20*(1-q.dot(prefer))),dist,q))
     if options:
      _,dist,q=min(options,key=lambda it:it[0]);out.append((w,min(.085 if scarf else .215,dist+.006),np.asarray(q)))
    elif sign>=0 and d<.003 and n.dot(prefer)>.40:
     out.append((w,(.003-d)/max(.4,n.dot(prefer)),np.asarray(prefer)))
  e.to_mesh_clear()
 return out
def solve(c,x):
 # Physical vertex displacement is the weighted sum of the native cloth
 # control translations. Iterative vector inequalities use the actual exit
 # direction for each point, including sideward sliding around anatomy.
 for _ in range(10):
  for w,r,q in sorted(c,key=lambda x:-x[1]):
   residual=r-sum(float(x[i].dot(q))*v for i,v in w)
   if residual<=.0001:continue
   denom=sum(v*v for i,v in w)
   for i,v in w:
    x[i]+=q*(residual*v/max(.0001,denom))
    norm=np.linalg.norm(x[i])
    if norm>caps[i]:x[i]*=caps[i]/norm
 return x
def smooth_space(x):
 # Bound changes across adjacent controls. Apply a gentle outward envelope
 # instead of averaging away the clearances already resolved.
 for _ in range(3):
  prev=x.copy()
  for i,near in enumerate(neighbors):
   for j in near:
    d=prev[j]-prev[i];norm=np.linalg.norm(d)
    if norm>.045:
     x[i]+=d*.32*(1-.045/norm)
   norm=np.linalg.norm(x[i])
   if norm>caps[i]:x[i]*=caps[i]/norm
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
  baseline={n:P[n].matrix.copy() for n in usable}
  inv=rig.matrix_world.inverted().to_3x3()
  def apply(x):
   for i,n in enumerate(usable):
    M=baseline[n].copy();M.translation+=inv@Vector(x[i]);P[n].matrix=M
   bpy.context.view_layer.update()
  x=np.zeros((len(usable),3));total=0
  for it in range(3):
   c=constraints();total+=len(c)
   if not c:break
   dx=solve(c,np.zeros_like(x));x+=dx
   for k in range(len(x)):
    norm=np.linalg.norm(x[k])
    if norm>caps[k]:x[k]*=caps[k]/norm
   if it<2:x=smooth_space(x)
   apply(x)
  raw.append(x.copy());counts.append(total)
  apply(np.zeros_like(x))
 raw=np.array(raw);loop=a.name.endswith(('stance','advance','drawn weapon','forward','brace'))
 if loop:
  shared=(raw[0]+raw[-1])*.5;raw[0]=shared;raw[-1]=shared
 smooth=raw.copy()
 # Preserve each sample's solution while easing neighboring frames in the
 # same direction. Never average opposed corrections into the garment.
 for i in range(len(frames)):
  for offset,blend in ((-2,.17),(-1,.42),(1,.42),(2,.17)):
   j=i+offset
   if loop:j=j%(len(frames)-1)
   if 0<=j<len(frames):
    for k in range(len(usable)):
     q=raw[j,k];n=np.linalg.norm(q)
     if n<.00001:continue
     u=q/n;need=n*blend-float(smooth[i,k].dot(u))
     if need>0 and (np.linalg.norm(raw[i,k])<.00001 or raw[i,k].dot(u)>=0):smooth[i,k]+=u*need
     nn=np.linalg.norm(smooth[i,k])
     if nn>caps[k]:smooth[i,k]*=caps[k]/nn
 if loop:
  end=(smooth[0]+smooth[-1])*.5;smooth[0]=end;smooth[-1]=end
 worst=0;affected=0
 for idx,frame in enumerate(frames):
  scene.frame_set(frame);bpy.context.view_layer.update()
  prev={n:P[n].matrix.copy() for n in protected}
  inv=rig.matrix_world.inverted().to_3x3()
  for i,n in enumerate(usable):
   b=P[n];M=b.matrix.copy();M.translation+=inv@Vector(smooth[idx,i]);b.matrix=M
   # Explicitly key even zero corrections, rather than allowing a long
   # interpolation to pull an unmodified frame towards a distant correction.
   b.keyframe_insert('location',frame=frame,group=b.name);affected+=1
  bpy.context.view_layer.update()
  worst=max(worst,max(abs(P[n].matrix[i][j]-M[i][j]) for n,M in prev.items() for i in range(4) for j in range(4)))
 assert worst<.00001,(a.name,worst)
 print('NATIVE CLOTH CONTACT FIT',a.name,len(frames),'constraints',sum(counts),'keyed control poses',affected,'max translation',round(float(np.max(np.linalg.norm(smooth,axis=2))),5),'protected matrix drift',worst,flush=True)
rig.animation_data.action=old
if old and getattr(old,'slots',None):rig.animation_data.action_slot=old.slots[0]
scene.frame_set(oldframe)
for o,(hv,hs) in saved_hidden.items():o.hide_viewport=hv;o.hide_set(hs)
for t,m in saved_tracks:t.mute=m
bpy.context.view_layer.update()
scene['cloth_contact_refinement']='Iterated three-dimensional native garment contact constrained by actual evaluated anatomy and armor BVHs, with sideways sliding, explicit zero keys, pinned rows, original UVs, embroidery weights and protected pose matrices retained.'
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
