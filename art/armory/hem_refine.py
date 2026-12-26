"""Refine the existing heavy cloak with a locally articulated hem lattice.

The source garment, textile UVs, silhouette, rig, seams, and animation
are preserved. A refined parameterization reproduces the old skinning,
then only the new lower-grid bones respond to actual boot intersections.
"""
import bpy,bmesh,sys,math,re,json
import numpy as np
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree

scene=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
rig.hide_set(False);rig.hide_viewport=False
mesh=[o for o in bpy.data.objects if o.type=='MESH']
oldhidden={o:(o.hide_viewport,o.hide_get()) for o in mesh}
oldtracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in oldtracks:t.mute=True
P=rig.pose.bones;oldact=rig.animation_data.action;oldframe=scene.frame_current
oldnames=[f'cloth.cape.{j:02d}.{i:02d}' for j in range(6) for i in range(4)]
assert all(n in P for n in oldnames)
oldrest={n:P[n].bone.matrix_local.copy() for n in oldnames}
oldinv={n:m.inverted() for n,m in oldrest.items()}
xs=np.linspace(0,1,7);ys=np.array([0,.2,.4,.6,.7,.8,.9,1.])
def weights(x,t,xgrid,ygrid,names):
 i=max(0,min(len(xgrid)-2,int(np.searchsorted(xgrid,x,side='right')-1)))
 j=max(0,min(len(ygrid)-2,int(np.searchsorted(ygrid,t,side='right')-1)))
 a=max(0,min(1,(x-xgrid[i])/(xgrid[i+1]-xgrid[i])))
 b=max(0,min(1,(t-ygrid[j])/(ygrid[j+1]-ygrid[j])))
 q=[(names[(j+v)*len(xgrid)+i+u],w) for u,v,w in ((0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)) if w>1e-7]
 return q
def qmul(a,b):
 w,x,y,z=a;u,i,j,k=b
 return np.array([w*u-x*i-y*j-z*k,w*i+x*u+y*k-z*j,w*j-x*k+y*u+z*i,w*k+x*j-y*i+z*u])
def blend_dq(mats,ws):
 q=np.zeros(4);d=np.zeros(4);ref=None
 for name,w in ws:
  M=mats[name];v=np.asarray(M.to_quaternion(),dtype=float);t=np.asarray(M.translation,dtype=float)
  if ref is None:ref=v.copy()
  if np.dot(v,ref)<0:v=-v
  q+=v*w;d+=.5*w*qmul(np.array([0.,*t]),v)
 norm=np.linalg.norm(q);assert norm>.5
 q/=norm;d/=norm;d-=q*np.dot(q,d)
 t=qmul(d,q*np.array([1.,-1.,-1.,-1.]))[1:]*2
 M=Quaternion(q).to_matrix().to_4x4();M.translation=Vector(t);return M
names=[];basis={};src_weights={};coords={}
for j,t in enumerate(ys):
 for i,x in enumerate(xs):
  ow=weights(x,t,np.linspace(0,1,4),np.linspace(0,1,6),oldnames)
  if t<=.400001 and len(ow)==1:n=ow[0][0]
  else:
   n=f'cloth.hem.{j:02d}.{i:02d}';basis[n]=blend_dq(oldrest,ow)
   src_weights[n]=ow;coords[n]=(j,i)
  names.append(n)
newnames=list(basis);adjust=[n for n in newnames if coords[n][0]>=3]
ind={n:i for i,n in enumerate(adjust)}
assert len(newnames)==44 and len(adjust)==35
# Only the two heavy cloak sets receive the additional bones. Upper
# attachments and the Wayfarer/waist/scarf modules remain untouched.
remap={}
for o in mesh:
 if o.get('asset_set') not in ('oathbound','riftwarden'):continue
 rows=[];has=False
 for v in o.data.vertices:
  ws=[(o.vertex_groups[g.group].name,g.weight) for g in v.groups if g.weight>1e-7]
  cape=[(n,w) for n,w in ws if n in oldnames]
  if not cape:rows.append(None);continue
  has=True;assert len(cape)==len(ws) and abs(sum(w for n,w in cape)-1)<.001,(o.name,v.index,ws)
  x=sum(int(n.split('.')[-1])/3*w for n,w in cape)
  t=sum(int(n.split('.')[-2])/5*w for n,w in cape)
  rows.append((x,t,weights(x,t,xs,ys,names)))
 if has:
  assert all(rows),(o.name,'mixed noncloth weights')
  remap[o]=rows
assert len(remap)>=8,len(remap)
panels=[o for o in remap if o.name.endswith('cloak • double-sided tailored textile')]
assert len(panels)==2,[o.name for o in panels]
panel=next(o for o in panels if o.get('asset_set')=='oathbound')
clone=panel.copy();clone.data=panel.data.copy();scene.collection.objects.link(clone)
clone.name='STUDIO temporary original cape';clone.hide_render=True
bpy.ops.object.select_all(action='DESELECT');rig.select_set(True)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
edit=rig.data.edit_bones
for n,M in basis.items():
 b=edit.new(n);b.head=M.translation;b.tail=M.translation+M.to_3x3().col[1]*.055
 b.align_roll(M.to_3x3().col[2]);b.parent=edit['chest'];b.use_connect=False;b.use_deform=True
bpy.ops.object.mode_set(mode='OBJECT');P=rig.pose.bones
for n in newnames:P[n].rotation_mode='QUATERNION'
rest={n:P[n].bone.matrix_local.copy() for n in newnames}
for o,rows in remap.items():
 for g in list(o.vertex_groups):
  if g.name in oldnames:o.vertex_groups.remove(g)
 groups={n:o.vertex_groups.get(n) or o.vertex_groups.new(name=n) for n in names}
 for i,(x,t,ws) in enumerate(rows):
  assert 1<=len(ws)<=4 and abs(sum(w for n,w in ws)-1)<.00001
  for n,w in ws:groups[n].add([i],w,'REPLACE')
 print('HEM REWEIGHT',o.name,len(rows),'vertices; original UV and topology untouched',flush=True)
def solid(o):
 bm=bmesh.new();bm.from_mesh(o.data)
 ok=len(bm.edges)>0 and sum(e.is_manifold for e in bm.edges)/len(bm.edges)>.97;bm.free();return ok
coll=[o for o in mesh if o.get('asset_set') in ('base','oathbound','riftwarden') and re.search('Continuous fitted leg|calf and flexed ankle leather|sculpted convex greave|Patella guard',o.name,re.I) and solid(o)]
assert len(coll)>=10,len(coll)
show=set(coll+panels+[clone])
for o in mesh+[clone]:o.hide_viewport=o not in show;o.hide_set(o not in show)
bpy.context.view_layer.update()
def build(o,dg):
 e=o.evaluated_get(dg);m=e.to_mesh()
 V=[e.matrix_world@v.co for v in m.vertices];F=[tuple(p.vertices) for p in m.polygons];e.to_mesh_clear()
 if not V or not F:return None
 return (o.get('asset_set'),o.name,BVHTree.FromPolygons(V,F),[min(v[k] for v in V) for k in range(3)],[max(v[k] for v in V) for k in range(3)])
def inside(tree,p):
 n=0
 for direction in [Vector((.981,.144,.129)).normalized(),Vector((-.233,.954,.188)).normalized()]:
  origin=p.copy();crossings=0
  for _ in range(12):
   hit,normal,idx,dist=tree.ray_cast(origin,direction,3)
   if hit is None:break
   crossings+=1;origin=hit+direction*.00012
  n+=crossings%2
 return n==2
samples={}
for o in panels:
 rows=remap[o];sample=[]
 for i,(x,t,ws) in enumerate(rows):
  w=[(ind[n],q) for n,q in ws if n in ind and q>.00001]
  if t>=.49 and .018<x<.982 and w and (i%7==0 or i%23==0):sample.append((i,w))
 samples[o]=sample
base_ids=[i for i in range(len(remap[panel])) if i%17==0]
pinned=[i for i,(x,t,w) in enumerate(remap[panel]) if t<.10 and i%11==0]
caps=np.array([.172 if coords[n][0]>=4 else .108 for n in adjust]);neighbors=[]
for n in adjust:
 j,i=coords[n];near=[]
 for dj,di in ((1,0),(-1,0),(0,1),(0,-1)):
  k=f'cloth.hem.{j+dj:02d}.{i+di:02d}'
  if k in ind:near.append(ind[k])
 neighbors.append(near)
protected=['weapon.L','weapon.R','foot.L','foot.R','hand.L','hand.R','pelvis','chest']
def baseline():
 old={n:P[n].matrix@oldinv[n] for n in oldnames}
 return {n:blend_dq(old,src_weights[n])@rest[n] for n in newnames}
def apply(base,x):
 inv=rig.matrix_world.inverted().to_3x3()
 for n in newnames:
  M=base[n].copy()
  if n in ind:M.translation+=inv@Vector(x[ind[n]])
  P[n].matrix=M
 bpy.context.view_layer.update()
def eval_diff():
 dg=bpy.context.evaluated_depsgraph_get();dg.update()
 a=panel.evaluated_get(dg);b=clone.evaluated_get(dg);ma=a.to_mesh();mb=b.to_mesh()
 assert len(ma.vertices)==len(mb.vertices)
 d=[(a.matrix_world@ma.vertices[i].co-b.matrix_world@mb.vertices[i].co).length for i in base_ids]
 pin=max((a.matrix_world@ma.vertices[i].co-b.matrix_world@mb.vertices[i].co).length for i in pinned)
 a.to_mesh_clear();b.to_mesh_clear();return d,pin
def constraints():
 dg=bpy.context.evaluated_depsgraph_get();dg.update()
 trees=[q for o in coll if (q:=build(o,dg))]
 chest=P['chest'].matrix@P['chest'].bone.matrix_local.inverted()
 pelvis=P['pelvis'].matrix@P['pelvis'].bone.matrix_local.inverted()
 R=rig.matrix_world.to_3x3()
 back=(R@chest.to_3x3()@Vector((0,1,0))*.36+R@pelvis.to_3x3()@Vector((0,1,0))*.64).normalized()
 axis=(R@pelvis.to_3x3()@Vector((1,0,0))).normalized()
 result=[]
 for o in panels:
  e=o.evaluated_get(dg);m=e.to_mesh();M=e.matrix_world;kit=o.get('asset_set')
  for vi,w in samples[o]:
   p=M@m.vertices[vi].co
   for k,name,tree,mi,ma in trees:
    if k not in ('base',kit) or any(p[i]<mi[i]-.0015 or p[i]>ma[i]+.0015 for i in range(3)):continue
    hit,n,_,d=tree.find_nearest(p)
    if d is None or d<.00065 or (p-hit).dot(n)>=0 or not inside(tree,p):continue
    cand=[back,(back+axis*.8).normalized(),(back-axis*.8).normalized(),(back+axis*1.6).normalized(),(back-axis*1.6).normalized(),(back*.75+Vector((0,0,1))*.25).normalized()]
    if n.dot(back)>-.18:cand.append((n*.80+back*.20).normalized())
    opt=[]
    for q in cand:
     exitp,_,_,dist=tree.ray_cast(p,q,.30)
     if exitp is not None:opt.append((dist*(1+.12*(1-q.dot(back))),dist,q))
    if opt:
     _,dist,q=min(opt,key=lambda p:p[0]);result.append((w,min(.20,dist+.005),np.asarray(q,dtype=float)))
  e.to_mesh_clear()
 return result
def clamp(x):
 n=np.linalg.norm(x,axis=1);s=np.minimum(1,caps/np.maximum(n,.000001));return x*s[:,None]
def solve(c):
 x=np.zeros((len(adjust),3))
 for _ in range(10):
  for w,r,q in sorted(c,key=lambda p:-p[1]):
   missing=r-sum(float(x[i].dot(q))*v for i,v in w)
   if missing<.0001:continue
   den=sum(v*v for i,v in w)
   for i,v in w:x[i]+=q*(missing*v/max(.0001,den))
  x=clamp(x)
 return x
def spatial(x):
 for _ in range(2):
  prev=x.copy()
  for i,ns in enumerate(neighbors):
   for j in ns:
    d=prev[j]-prev[i];n=np.linalg.norm(d)
    if n>.070:x[i]+=d*.20*(1-.070/n)
  x=clamp(x)
 return x
zero=np.zeros((len(adjust),3))
actions=sorted([a for a in bpy.data.actions if a.name.startswith(('Armory • ','Attack • ','Defeat • ','Evade • ','Guard • ','Idle • ','Run • '))],key=lambda a:a.name)
assert len(actions)==21,len(actions)
print('HEM INVENTORY',len(newnames),len(adjust),len(coll),[(o.name,len(v)) for o,v in samples.items()],flush=True)
drifts=[];max_pinned=0;active=0;worst_protected=0
for a in actions:
 rig.animation_data.action=a
 if getattr(a,'slots',None):rig.animation_data.action_slot=a.slots[0]
 first,last=map(round,a.frame_range);frames=list(range(first,last+1));raw=[];count=0;action_drift=0
 for frame in frames:
  scene.frame_set(frame);bpy.context.view_layer.update()
  base=baseline();apply(base,zero)
  d,p=eval_diff();drifts.extend(d);max_pinned=max(max_pinned,p);action_drift=max(action_drift,max(d))
  x=zero.copy()
  for it in range(5):
   c=constraints();count+=len(c)
   if not c:break
   x=clamp(x+solve(c))
   if it<3:x=spatial(x)
   apply(base,x)
  active+=bool(np.linalg.norm(x)>.0001);raw.append(x)
  apply(base,zero)
 raw=np.array(raw);smooth=raw.copy();loop=a.name.endswith(('stance','advance','drawn weapon','forward','brace'))
 if loop:raw[0]=raw[-1]=(raw[0]+raw[-1])*.5
 for i in range(len(frames)):
  for offset,blend in ((-2,.16),(-1,.37),(1,.37),(2,.16)):
   j=i+offset
   if loop:j%=len(frames)-1
   if 0<=j<len(frames):
    for k in range(len(adjust)):
     q=raw[j,k];n=np.linalg.norm(q)
     if n<1e-5:continue
     u=q/n;need=n*blend-float(smooth[i,k].dot(u))
     if need>0 and (np.linalg.norm(raw[i,k])<1e-5 or raw[i,k].dot(u)>=0):smooth[i,k]+=u*need
  smooth[i]=clamp(smooth[i])
 if loop:smooth[0]=smooth[-1]=(smooth[0]+smooth[-1])*.5
 oldq={};protected_drift=0
 # Explicit every-frame shape keys on the new bones only; original keys
 # stay untouched, including original shared cape rig and the weapons.
 for i,frame in enumerate(frames):
  scene.frame_set(frame);bpy.context.view_layer.update();before={n:P[n].matrix.copy() for n in protected}
  apply(baseline(),smooth[i])
  for n in newnames:
   p=P[n];q=p.rotation_quaternion.copy()
   if n in oldq and oldq[n].dot(q)<0:q.negate();p.rotation_quaternion=q
   oldq[n]=q.copy()
   for prop in ('location','rotation_quaternion','scale'):p.keyframe_insert(data_path=prop,frame=frame,group=n)
  bpy.context.view_layer.update()
  protected_drift=max(protected_drift,max(abs(P[n].matrix[r][c]-M[r][c]) for n,M in before.items() for r in range(4) for c in range(4)))
 assert protected_drift<.00001,(a.name,protected_drift)
 worst_protected=max(worst_protected,protected_drift)
 print('HEM REFINED ACTION',a.name,'frames',len(frames),'baseline drift',round(action_drift,7),'constraints',count,'max correction',round(float(np.max(np.linalg.norm(smooth,axis=2))),5),'protected drift',protected_drift,flush=True)
assert max(drifts)<.008 and max_pinned<.002,(max(drifts),max_pinned)
print('HEM REFINEMENT AUDIT',json.dumps({'baselineWorst':max(drifts),'baselineRMS':float(np.sqrt(np.mean(np.square(drifts)))),'baselineP95':float(np.percentile(drifts,95)),'pinnedWorst':max_pinned,'activeFrames':active,'extraControls':len(newnames),'affectedVertices':sum(len(v) for v in remap.values()),'protectedMatrixDrift':worst_protected}),flush=True)
bpy.data.objects.remove(clone,do_unlink=True)
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe)
for o,(hv,hs) in oldhidden.items():o.hide_viewport=hv;o.hide_set(hs)
for t,m in oldtracks:t.mute=m
scene['heavy_hem_refinement']='44 additional native controls on the heavy cape only; refined four-weight parameterization, actual collision-constrained lower hem poses, original materials and body motion retained.'
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
