"""Audit actual evaluated clothing against real solid anatomy and armor meshes.
This is an observational stage: no edits to the source blend are made."""
import bpy,bmesh,math,statistics,json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');scene=bpy.context.scene
rig.hide_set(False);rig.hide_viewport=False
for t in rig.animation_data.nla_tracks:t.mute=True
mesh=[o for o in bpy.data.objects if o.type=='MESH']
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
kits=('wayfarer','oathbound','riftwarden')
allcoll=[]
for o in mesh:
 set_=o.get('asset_set');slot=str(o.get('equip_slot',''));name=o.name.lower()
 if set_ not in ('base',*kits) or not any(g.name.startswith(('spine','chest','pelvis','thigh.','shin.','upper_arm.','forearm.')) for g in o.vertex_groups):continue
 if any(k in name for k in ('textile','woven border','cape •','gold thread','filigree','inlay','cuff trim','motif','groove','chain','scroll','rivet','bevel','lacing','seam','thread','piping','buckle','strap','eyelet','edging','stitch','inscription','ornament','hem')):continue
 if solid(o):allcoll.append(o)
print('ACTUAL SOLID COLLIDERS',len(allcoll),[o.name for o in allcoll],flush=True)
cloth=[o for o in mesh if o.get('asset_set') in kits and 'double-sided tailored textile' in o.name.lower()]
assert len(cloth)>=12,[(o.name) for o in cloth]
print('CLOTH INVENTORY',[(o.name,o.get('asset_set'),len(o.data.vertices)) for o in cloth],flush=True)
stats=defaultdict(lambda:{'samples':0,'inside':0,'deep':0,'worst':0.,'colliders':defaultdict(int),'worstPose':None})
for kit in kits:
 panels=[o for o in cloth if o.get('asset_set')==kit]
 coll=[o for o in allcoll if o.get('asset_set') in ('base',kit)]
 show(set(panels+coll))
 # Use actual six weapon animations and inspect shared locomotion,
 # extreme crouch/dash, attacks and three active stances.
 actions=[a for a in bpy.data.actions if a.name.startswith('Armory • ') and (a.name.endswith(('advance','draw','cast','thrust','cleave','riposte')))]
 actions.extend([a for a in bpy.data.actions if a.name in ('Idle • drawn weapon','Run • forward','Attack • crescent slash','Dodge • sidestep')])
 for a in actions:
  rig.animation_data.action=a
  if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
  first,last=map(round,a.frame_range)
  for phase in (.0,.25,.5,.75):
   frame=round(first+(last-first)*phase);scene.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();dg.update()
   trees=[q for o in coll if (q:=build(o,dg))]
   for o in panels:
    stat=stats[(kit,o.name)];pts=points(o,dg);stat['samples']+=len(pts)
    for index,p in pts:
     worst=0;owner=None
     for name,tree,mi,ma in trees:
      if any(p[k]<mi[k] or p[k]>ma[k] for k in range(3)):continue
      hit,n,idx,d=tree.find_nearest(p)
      if d is None or d<.002 or (p-hit).dot(n)>=0:continue
      if d>worst and inside(tree,p):worst=d;owner=name
     if owner:
      stat['inside']+=1;stat['colliders'][owner]+=1
      if worst>.008:stat['deep']+=1
      if worst>stat['worst']:
       stat['worst']=worst;stat['worstPose']=[a.name,frame,index,list(p),owner]
 for o in panels:
  item=stats[(kit,o.name)];print('CLOTH COLLISION AUDIT',json.dumps(dict(kit=kit,panel=o.name,**item)),flush=True)
print('CLOTH TOTALS',json.dumps({k:sum(s[k] for s in stats.values()) for k in ('samples','inside','deep')}),flush=True)
