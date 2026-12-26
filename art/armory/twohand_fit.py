"""Fit the actual connected glove to its existing weapon handles.
The solver changes bounded wrist/finger rotations, never the blade path,
weapon socket world transform, rig rest pose, original arm motion or bone names.
It uses evaluated deforming mesh points and the real posed handle BVH."""
import bpy,math,sys,re,time,json,collections,statistics
from mathutils import Vector,Quaternion
from mathutils.bvhtree import BVHTree
from math import radians,cos,sin,pi
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core import pathmesh
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');scene=bpy.context.scene
rig.hide_set(False);rig.hide_viewport=False
P=rig.pose.bones
digits=('index','middle','ring','little','thumb')
hands={s:next(o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith('Sculpted carpus, thenar and metacarpal fan '+s)) for s in ('L','R')}
allmesh=[o for o in bpy.data.objects if o.type=='MESH'];visibility={o:(o.hide_viewport,o.hide_get()) for o in allmesh}
weapon=[o for o in allmesh if o.get('asset_set')=='weapons']
old_action=rig.animation_data.action;old_frame=scene.frame_current
nla=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in nla:t.mute=True
def update():bpy.context.view_layer.update()
def action(a):
 rig.animation_data.action=a
 if hasattr(a,'slots') and len(a.slots):rig.animation_data.action_slot=a.slots[0]
def show(objects):
 objects=set(objects)
 for o in allmesh:
  o.hide_viewport=o not in objects;o.hide_set(o not in objects)
 update()
# Give both actual hands enough physical hilt: extend only the sword's
# lower leather core and move the original cast pommel, never its blade/guard.
great=[o for o in weapon if o.get('equip_slot')=='greatsword']
def unique(objs,pattern):
 found=[o for o in objs if re.search(pattern,o.name)]
 assert len(found)==1,[(o.name) for o in found]
 return found[0]
handle=unique(great,r'Wrapped grip\.001
 objs=[o for o in weapon if o.get('equip_slot')==slot and re.search(pattern,o.name,re.I)]
 assert objs,slot;show([hands[side],*objs]);dg=bpy.context.evaluated_depsgraph_get();dg.update()
 I=(rig.matrix_world@P['weapon.R'].matrix).inverted();vs=[];fs=[]
 for ob in objs:
  ev=ob.evaluated_get(dg);m=ev.to_mesh();base=len(vs);M=I@ev.matrix_world
  vs.extend(M@v.co for v in m.vertices);fs.extend(tuple(base+i for i in p.vertices) for p in m.polygons);ev.to_mesh_clear()
 print('CONTACT HANDLE',slot,[o.name for o in objs],flush=True)
 return BVHTree.FromPolygons(vs,fs)
def sample_points(side):
 o=hands[side];samples=collections.defaultdict(list)
 for v in o.data.vertices:
  if v.index%5:continue
  g=max(((q.weight,o.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
  if g[0]<.60 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.'+side,g[1]):continue
  samples[g[1].split('.')[0]].append(v.index)
 assert set(samples)==set(digits) and min(len(v) for v in samples.values())>25
 return [samples[d] for d in digits]
def keys(side):
 # Keep joint rotation changes anatomically bounded; proximal joints can
 # flex and spread, distal joints flex only. Thumb has independent opposition.
 q=[('hand.'+side,axis,.35) for axis in (0,1,2)]
 for d in digits:
  q.extend([(d+'.01.'+side,0,.60),(d+'.01.'+side,2,.33),(d+'.02.'+side,0,.68),(d+'.03.'+side,0,.55)])
 return q
def rotation(q,axis,angle):
 v=[0.,0.,0.];v[axis]=1.;return q@Quaternion(v,angle)
def measure(side,tree,ids):
 deps=bpy.context.evaluated_depsgraph_get();deps.update()
 o=hands[side].evaluated_get(deps);m=o.to_mesh();I=(rig.matrix_world@P['weapon.R'].matrix).inverted();M=I@o.matrix_world
 allscores=[];out={}
 for label,group in zip(digits,ids):
  dist=[]
  for i in group:
   p=M@m.vertices[i].co;co,n,_,d=tree.find_nearest(p)
   if d is None:continue
   dist.append(d if (p-co).dot(n)>=0 else -d)
  assert len(dist)>20
  # Several pad samples must approach contact, rather than one incidental
  # vertex. Deep interpenetration and thumb-only or index-only grips lose.
  order=sorted(abs(v-.0012) for v in dist)
  n=len(dist);q=max(4,round(n*.16));near=sum(order[:q])/q
  penetration=math.sqrt(sum(max(0,-v-.002)**2 for v in dist)/n)
  contact=sum(-.0015<=v<=.004 for v in dist)/n
  allscores.append(near+3.4*penetration+.001*max(0,.10-contact))
  out[label]={'nearest':round(min(abs(v) for v in dist),5),'contact':round(contact,3),'penetration':round(min(dist),5),'score':round(allscores[-1],5)}
 o.to_mesh_clear()
 return sum(allscores)/len(allscores),out
def fit(slot,side,label,pattern):
 a=bpy.data.actions[label];action(a);scene.frame_set(round(a.frame_range[0]));update()
 spec=keys(side);used=sorted(set(x[0] for x in spec));original={n:P[n].rotation_quaternion.copy() for n in used}
 w=P['weapon.'+side];M=w.matrix.copy();tree=tree_for(slot,side,pattern);ids=sample_points(side);show([hands[side]])
 before,report=measure(side,tree,ids);print('GRIP BEFORE',slot,before,json.dumps(report),flush=True)
 def apply(params):
  q={k:v.copy() for k,v in original.items()}
  for (name,axis,limit),v in zip(spec,params):q[name]=rotation(q[name],axis,v)
  for n,v in q.items():P[n].rotation_quaternion=v
  update();w.matrix=M;update()
 def score(params):
  if math.sqrt(sum(x*x for x in params[:3]))>.46:return 1
  apply(params);err,_=measure(side,tree,ids)
  # A small regularizer preserves the original anatomical action when
  # several nearby solutions would produce similar contact.
  return err+.00023*sum(abs(x) for x in params)
 p=[0.0]*len(spec);best=score(p);start=time.time()
 for step in (.22,.15,.085,.045):
  for i,(n,axis,lim) in enumerate(spec):
   old=p[i];selected=old;local=best
   for d in (-step,step):
    val=max(-lim,min(lim,old+d))
    if val==old:continue
    p[i]=val;cost=score(p)
    if cost<local:local=cost;selected=val
   p[i]=selected;best=local
  print('GRIP SOLVER',slot,step,'score',round(best,6),'elapsed',round(time.time()-start,2),flush=True)
 apply(p);after,report=measure(side,tree,ids);print('GRIP AFTER',slot,after,json.dumps(report),'params',json.dumps(p),flush=True)
 # If the exact native fit cannot improve enough, leave original unchanged.
 if after>=before*.86:
  print('GRIP FIT RETAINS ORIGINAL',slot,before,after,flush=True)
  p=[0.0]*len(p);after=before
 for n,v in original.items():P[n].rotation_quaternion=v
 update();w.matrix=M;update()
 return spec,p,before,after
)
pommel=unique(great,r'Pommel\.001
 objs=[o for o in weapon if o.get('equip_slot')==slot and re.search(pattern,o.name,re.I)]
 assert objs,slot;show([hands[side],*objs]);dg=bpy.context.evaluated_depsgraph_get();dg.update()
 I=(rig.matrix_world@P['weapon.R'].matrix).inverted();vs=[];fs=[]
 for ob in objs:
  ev=ob.evaluated_get(dg);m=ev.to_mesh();base=len(vs);M=I@ev.matrix_world
  vs.extend(M@v.co for v in m.vertices);fs.extend(tuple(base+i for i in p.vertices) for p in m.polygons);ev.to_mesh_clear()
 print('CONTACT HANDLE',slot,[o.name for o in objs],flush=True)
 return BVHTree.FromPolygons(vs,fs)
def sample_points(side):
 o=hands[side];samples=collections.defaultdict(list)
 for v in o.data.vertices:
  if v.index%5:continue
  g=max(((q.weight,o.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
  if g[0]<.60 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.'+side,g[1]):continue
  samples[g[1].split('.')[0]].append(v.index)
 assert set(samples)==set(digits) and min(len(v) for v in samples.values())>25
 return [samples[d] for d in digits]
def keys(side):
 # Keep joint rotation changes anatomically bounded; proximal joints can
 # flex and spread, distal joints flex only. Thumb has independent opposition.
 q=[('hand.'+side,axis,.35) for axis in (0,1,2)]
 for d in digits:
  q.extend([(d+'.01.'+side,0,.60),(d+'.01.'+side,2,.33),(d+'.02.'+side,0,.68),(d+'.03.'+side,0,.55)])
 return q
def rotation(q,axis,angle):
 v=[0.,0.,0.];v[axis]=1.;return q@Quaternion(v,angle)
def measure(side,tree,ids):
 deps=bpy.context.evaluated_depsgraph_get();deps.update()
 o=hands[side].evaluated_get(deps);m=o.to_mesh();I=(rig.matrix_world@P['weapon.R'].matrix).inverted();M=I@o.matrix_world
 allscores=[];out={}
 for label,group in zip(digits,ids):
  dist=[]
  for i in group:
   p=M@m.vertices[i].co;co,n,_,d=tree.find_nearest(p)
   if d is None:continue
   dist.append(d if (p-co).dot(n)>=0 else -d)
  assert len(dist)>20
  # Several pad samples must approach contact, rather than one incidental
  # vertex. Deep interpenetration and thumb-only or index-only grips lose.
  order=sorted(abs(v-.0012) for v in dist)
  n=len(dist);q=max(4,round(n*.16));near=sum(order[:q])/q
  penetration=math.sqrt(sum(max(0,-v-.002)**2 for v in dist)/n)
  contact=sum(-.0015<=v<=.004 for v in dist)/n
  allscores.append(near+3.4*penetration+.001*max(0,.10-contact))
  out[label]={'nearest':round(min(abs(v) for v in dist),5),'contact':round(contact,3),'penetration':round(min(dist),5),'score':round(allscores[-1],5)}
 o.to_mesh_clear()
 return sum(allscores)/len(allscores),out
def fit(slot,side,label,pattern):
 a=bpy.data.actions[label];action(a);scene.frame_set(round(a.frame_range[0]));update()
 spec=keys(side);used=sorted(set(x[0] for x in spec));original={n:P[n].rotation_quaternion.copy() for n in used}
 w=P['weapon.'+side];M=w.matrix.copy();tree=tree_for(slot,side,pattern);ids=sample_points(side);show([hands[side]])
 before,report=measure(side,tree,ids);print('GRIP BEFORE',slot,before,json.dumps(report),flush=True)
 def apply(params):
  q={k:v.copy() for k,v in original.items()}
  for (name,axis,limit),v in zip(spec,params):q[name]=rotation(q[name],axis,v)
  for n,v in q.items():P[n].rotation_quaternion=v
  update();w.matrix=M;update()
 def score(params):
  if math.sqrt(sum(x*x for x in params[:3]))>.46:return 1
  apply(params);err,_=measure(side,tree,ids)
  # A small regularizer preserves the original anatomical action when
  # several nearby solutions would produce similar contact.
  return err+.00023*sum(abs(x) for x in params)
 p=[0.0]*len(spec);best=score(p);start=time.time()
 for step in (.22,.15,.085,.045):
  for i,(n,axis,lim) in enumerate(spec):
   old=p[i];selected=old;local=best
   for d in (-step,step):
    val=max(-lim,min(lim,old+d))
    if val==old:continue
    p[i]=val;cost=score(p)
    if cost<local:local=cost;selected=val
   p[i]=selected;best=local
  print('GRIP SOLVER',slot,step,'score',round(best,6),'elapsed',round(time.time()-start,2),flush=True)
 apply(p);after,report=measure(side,tree,ids);print('GRIP AFTER',slot,after,json.dumps(report),'params',json.dumps(p),flush=True)
 # If the exact native fit cannot improve enough, leave original unchanged.
 if after>=before*.86:
  print('GRIP FIT RETAINS ORIGINAL',slot,before,after,flush=True)
  p=[0.0]*len(p);after=before
 for n,v in original.items():P[n].rotation_quaternion=v
 update();w.matrix=M;update()
 return spec,p,before,after
)
ring=unique(great,r'Hilt binding\.008
 objs=[o for o in weapon if o.get('equip_slot')==slot and re.search(pattern,o.name,re.I)]
 assert objs,slot;show([hands[side],*objs]);dg=bpy.context.evaluated_depsgraph_get();dg.update()
 I=(rig.matrix_world@P['weapon.R'].matrix).inverted();vs=[];fs=[]
 for ob in objs:
  ev=ob.evaluated_get(dg);m=ev.to_mesh();base=len(vs);M=I@ev.matrix_world
  vs.extend(M@v.co for v in m.vertices);fs.extend(tuple(base+i for i in p.vertices) for p in m.polygons);ev.to_mesh_clear()
 print('CONTACT HANDLE',slot,[o.name for o in objs],flush=True)
 return BVHTree.FromPolygons(vs,fs)
def sample_points(side):
 o=hands[side];samples=collections.defaultdict(list)
 for v in o.data.vertices:
  if v.index%5:continue
  g=max(((q.weight,o.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
  if g[0]<.60 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.'+side,g[1]):continue
  samples[g[1].split('.')[0]].append(v.index)
 assert set(samples)==set(digits) and min(len(v) for v in samples.values())>25
 return [samples[d] for d in digits]
def keys(side):
 # Keep joint rotation changes anatomically bounded; proximal joints can
 # flex and spread, distal joints flex only. Thumb has independent opposition.
 q=[('hand.'+side,axis,.35) for axis in (0,1,2)]
 for d in digits:
  q.extend([(d+'.01.'+side,0,.60),(d+'.01.'+side,2,.33),(d+'.02.'+side,0,.68),(d+'.03.'+side,0,.55)])
 return q
def rotation(q,axis,angle):
 v=[0.,0.,0.];v[axis]=1.;return q@Quaternion(v,angle)
def measure(side,tree,ids):
 deps=bpy.context.evaluated_depsgraph_get();deps.update()
 o=hands[side].evaluated_get(deps);m=o.to_mesh();I=(rig.matrix_world@P['weapon.R'].matrix).inverted();M=I@o.matrix_world
 allscores=[];out={}
 for label,group in zip(digits,ids):
  dist=[]
  for i in group:
   p=M@m.vertices[i].co;co,n,_,d=tree.find_nearest(p)
   if d is None:continue
   dist.append(d if (p-co).dot(n)>=0 else -d)
  assert len(dist)>20
  # Several pad samples must approach contact, rather than one incidental
  # vertex. Deep interpenetration and thumb-only or index-only grips lose.
  order=sorted(abs(v-.0012) for v in dist)
  n=len(dist);q=max(4,round(n*.16));near=sum(order[:q])/q
  penetration=math.sqrt(sum(max(0,-v-.002)**2 for v in dist)/n)
  contact=sum(-.0015<=v<=.004 for v in dist)/n
  allscores.append(near+3.4*penetration+.001*max(0,.10-contact))
  out[label]={'nearest':round(min(abs(v) for v in dist),5),'contact':round(contact,3),'penetration':round(min(dist),5),'score':round(allscores[-1],5)}
 o.to_mesh_clear()
 return sum(allscores)/len(allscores),out
def fit(slot,side,label,pattern):
 a=bpy.data.actions[label];action(a);scene.frame_set(round(a.frame_range[0]));update()
 spec=keys(side);used=sorted(set(x[0] for x in spec));original={n:P[n].rotation_quaternion.copy() for n in used}
 w=P['weapon.'+side];M=w.matrix.copy();tree=tree_for(slot,side,pattern);ids=sample_points(side);show([hands[side]])
 before,report=measure(side,tree,ids);print('GRIP BEFORE',slot,before,json.dumps(report),flush=True)
 def apply(params):
  q={k:v.copy() for k,v in original.items()}
  for (name,axis,limit),v in zip(spec,params):q[name]=rotation(q[name],axis,v)
  for n,v in q.items():P[n].rotation_quaternion=v
  update();w.matrix=M;update()
 def score(params):
  if math.sqrt(sum(x*x for x in params[:3]))>.46:return 1
  apply(params);err,_=measure(side,tree,ids)
  # A small regularizer preserves the original anatomical action when
  # several nearby solutions would produce similar contact.
  return err+.00023*sum(abs(x) for x in params)
 p=[0.0]*len(spec);best=score(p);start=time.time()
 for step in (.22,.15,.085,.045):
  for i,(n,axis,lim) in enumerate(spec):
   old=p[i];selected=old;local=best
   for d in (-step,step):
    val=max(-lim,min(lim,old+d))
    if val==old:continue
    p[i]=val;cost=score(p)
    if cost<local:local=cost;selected=val
   p[i]=selected;best=local
  print('GRIP SOLVER',slot,step,'score',round(best,6),'elapsed',round(time.time()-start,2),flush=True)
 apply(p);after,report=measure(side,tree,ids);print('GRIP AFTER',slot,after,json.dumps(report),'params',json.dumps(p),flush=True)
 # If the exact native fit cannot improve enough, leave original unchanged.
 if after>=before*.86:
  print('GRIP FIT RETAINS ORIGINAL',slot,before,after,flush=True)
  p=[0.0]*len(p);after=before
 for n,v in original.items():P[n].rotation_quaternion=v
 update();w.matrix=M;update()
 return spec,p,before,after
)
def move_world_z(o,delta):
 M=o.matrix_world;I=M.inverted()
 for v in o.data.vertices:
  q=M@v.co;q.z+=delta(q.z) if callable(delta) else delta;v.co=I@q
 o.data.update()
move_world_z(handle,lambda z:-.06*max(0,min(1,(.913-z)/(.913-.8305))))
move_world_z(pommel,-.06)
for i in range(1,4):
 o=ring.copy();o.data=ring.data.copy();o.name='Greatsword • extended leather grip winding '+str(i);ring.users_collection[0].objects.link(o)
 move_world_z(o,-.0208*i);allmesh.append(o);weapon.append(o)
# Real secondary wound leather immediately above the existing main glaive grip.
glaive=[o for o in weapon if o.get('equip_slot')=='glaive']
leather=unique(glaive,r'tightly wound grip 0
 objs=[o for o in weapon if o.get('equip_slot')==slot and re.search(pattern,o.name,re.I)]
 assert objs,slot;show([hands[side],*objs]);dg=bpy.context.evaluated_depsgraph_get();dg.update()
 I=(rig.matrix_world@P['weapon.R'].matrix).inverted();vs=[];fs=[]
 for ob in objs:
  ev=ob.evaluated_get(dg);m=ev.to_mesh();base=len(vs);M=I@ev.matrix_world
  vs.extend(M@v.co for v in m.vertices);fs.extend(tuple(base+i for i in p.vertices) for p in m.polygons);ev.to_mesh_clear()
 print('CONTACT HANDLE',slot,[o.name for o in objs],flush=True)
 return BVHTree.FromPolygons(vs,fs)
def sample_points(side):
 o=hands[side];samples=collections.defaultdict(list)
 for v in o.data.vertices:
  if v.index%5:continue
  g=max(((q.weight,o.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
  if g[0]<.60 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.'+side,g[1]):continue
  samples[g[1].split('.')[0]].append(v.index)
 assert set(samples)==set(digits) and min(len(v) for v in samples.values())>25
 return [samples[d] for d in digits]
def keys(side):
 # Keep joint rotation changes anatomically bounded; proximal joints can
 # flex and spread, distal joints flex only. Thumb has independent opposition.
 q=[('hand.'+side,axis,.35) for axis in (0,1,2)]
 for d in digits:
  q.extend([(d+'.01.'+side,0,.60),(d+'.01.'+side,2,.33),(d+'.02.'+side,0,.68),(d+'.03.'+side,0,.55)])
 return q
def rotation(q,axis,angle):
 v=[0.,0.,0.];v[axis]=1.;return q@Quaternion(v,angle)
def measure(side,tree,ids):
 deps=bpy.context.evaluated_depsgraph_get();deps.update()
 o=hands[side].evaluated_get(deps);m=o.to_mesh();I=(rig.matrix_world@P['weapon.R'].matrix).inverted();M=I@o.matrix_world
 allscores=[];out={}
 for label,group in zip(digits,ids):
  dist=[]
  for i in group:
   p=M@m.vertices[i].co;co,n,_,d=tree.find_nearest(p)
   if d is None:continue
   dist.append(d if (p-co).dot(n)>=0 else -d)
  assert len(dist)>20
  # Several pad samples must approach contact, rather than one incidental
  # vertex. Deep interpenetration and thumb-only or index-only grips lose.
  order=sorted(abs(v-.0012) for v in dist)
  n=len(dist);q=max(4,round(n*.16));near=sum(order[:q])/q
  penetration=math.sqrt(sum(max(0,-v-.002)**2 for v in dist)/n)
  contact=sum(-.0015<=v<=.004 for v in dist)/n
  allscores.append(near+3.4*penetration+.001*max(0,.10-contact))
  out[label]={'nearest':round(min(abs(v) for v in dist),5),'contact':round(contact,3),'penetration':round(min(dist),5),'score':round(allscores[-1],5)}
 o.to_mesh_clear()
 return sum(allscores)/len(allscores),out
def fit(slot,side,label,pattern):
 a=bpy.data.actions[label];action(a);scene.frame_set(round(a.frame_range[0]));update()
 spec=keys(side);used=sorted(set(x[0] for x in spec));original={n:P[n].rotation_quaternion.copy() for n in used}
 w=P['weapon.'+side];M=w.matrix.copy();tree=tree_for(slot,side,pattern);ids=sample_points(side);show([hands[side]])
 before,report=measure(side,tree,ids);print('GRIP BEFORE',slot,before,json.dumps(report),flush=True)
 def apply(params):
  q={k:v.copy() for k,v in original.items()}
  for (name,axis,limit),v in zip(spec,params):q[name]=rotation(q[name],axis,v)
  for n,v in q.items():P[n].rotation_quaternion=v
  update();w.matrix=M;update()
 def score(params):
  if math.sqrt(sum(x*x for x in params[:3]))>.46:return 1
  apply(params);err,_=measure(side,tree,ids)
  # A small regularizer preserves the original anatomical action when
  # several nearby solutions would produce similar contact.
  return err+.00023*sum(abs(x) for x in params)
 p=[0.0]*len(spec);best=score(p);start=time.time()
 for step in (.22,.15,.085,.045):
  for i,(n,axis,lim) in enumerate(spec):
   old=p[i];selected=old;local=best
   for d in (-step,step):
    val=max(-lim,min(lim,old+d))
    if val==old:continue
    p[i]=val;cost=score(p)
    if cost<local:local=cost;selected=val
   p[i]=selected;best=local
  print('GRIP SOLVER',slot,step,'score',round(best,6),'elapsed',round(time.time()-start,2),flush=True)
 apply(p);after,report=measure(side,tree,ids);print('GRIP AFTER',slot,after,json.dumps(report),'params',json.dumps(p),flush=True)
 # If the exact native fit cannot improve enough, leave original unchanged.
 if after>=before*.86:
  print('GRIP FIT RETAINS ORIGINAL',slot,before,after,flush=True)
  p=[0.0]*len(p);after=before
 for n,v in original.items():P[n].rotation_quaternion=v
 update();w.matrix=M;update()
 return spec,p,before,after
).data.materials[0]
for i,z in enumerate((1.077,1.095,1.113,1.178,1.196)):
 pts=[Vector((-.436+.020*cos(k/28*2*pi),-.05+.020*sin(k/28*2*pi),z+.014*k/28)) for k in range(29)]
 o=pathmesh('Glaive • secondary wrapped grip '+str(i),pts,[.0032]*29,[.0026]*29,leather,'weapons','glaive','weapon.R',steps=38,n=10,normal=(0,0,1))
 allmesh.append(o);weapon.append(o)
visibility.update({o:(False,False) for o in allmesh if o not in visibility})

def tree_for(slot,side,pattern):
 objs=[o for o in weapon if o.get('equip_slot')==slot and re.search(pattern,o.name,re.I)]
 assert objs,slot;show([hands[side],*objs]);dg=bpy.context.evaluated_depsgraph_get();dg.update()
 I=(rig.matrix_world@P['weapon.R'].matrix).inverted();vs=[];fs=[]
 for ob in objs:
  ev=ob.evaluated_get(dg);m=ev.to_mesh();base=len(vs);M=I@ev.matrix_world
  vs.extend(M@v.co for v in m.vertices);fs.extend(tuple(base+i for i in p.vertices) for p in m.polygons);ev.to_mesh_clear()
 print('CONTACT HANDLE',slot,[o.name for o in objs],flush=True)
 return BVHTree.FromPolygons(vs,fs)
def sample_points(side):
 o=hands[side];samples=collections.defaultdict(list)
 for v in o.data.vertices:
  if v.index%5:continue
  g=max(((q.weight,o.vertex_groups[q.group].name) for q in v.groups),default=(0,''))
  if g[0]<.60 or not re.match(r'(index|middle|ring|little|thumb)\.0[23]\.'+side,g[1]):continue
  samples[g[1].split('.')[0]].append(v.index)
 assert set(samples)==set(digits) and min(len(v) for v in samples.values())>25
 return [samples[d] for d in digits]
def keys(side):
 # Keep joint rotation changes anatomically bounded; proximal joints can
 # flex and spread, distal joints flex only. Thumb has independent opposition.
 q=[('hand.'+side,axis,.35) for axis in (0,1,2)]
 for d in digits:
  q.extend([(d+'.01.'+side,0,.60),(d+'.01.'+side,2,.33),(d+'.02.'+side,0,.68),(d+'.03.'+side,0,.55)])
 return q
def rotation(q,axis,angle):
 v=[0.,0.,0.];v[axis]=1.;return q@Quaternion(v,angle)
def measure(side,tree,ids):
 deps=bpy.context.evaluated_depsgraph_get();deps.update()
 o=hands[side].evaluated_get(deps);m=o.to_mesh();I=(rig.matrix_world@P['weapon.R'].matrix).inverted();M=I@o.matrix_world
 allscores=[];out={}
 for label,group in zip(digits,ids):
  dist=[]
  for i in group:
   p=M@m.vertices[i].co;co,n,_,d=tree.find_nearest(p)
   if d is None:continue
   dist.append(d if (p-co).dot(n)>=0 else -d)
  assert len(dist)>20
  # Several pad samples must approach contact, rather than one incidental
  # vertex. Deep interpenetration and thumb-only or index-only grips lose.
  order=sorted(abs(v-.0012) for v in dist)
  n=len(dist);q=max(4,round(n*.16));near=sum(order[:q])/q
  penetration=math.sqrt(sum(max(0,-v-.002)**2 for v in dist)/n)
  contact=sum(-.0015<=v<=.004 for v in dist)/n
  allscores.append(near+3.4*penetration+.001*max(0,.10-contact))
  out[label]={'nearest':round(min(abs(v) for v in dist),5),'contact':round(contact,3),'penetration':round(min(dist),5),'score':round(allscores[-1],5)}
 o.to_mesh_clear()
 return sum(allscores)/len(allscores),out
def fit(slot,side,label,pattern):
 a=bpy.data.actions[label];action(a);scene.frame_set(round(a.frame_range[0]));update()
 spec=keys(side);used=sorted(set(x[0] for x in spec));original={n:P[n].rotation_quaternion.copy() for n in used}
 w=P['weapon.'+side];M=w.matrix.copy();tree=tree_for(slot,side,pattern);ids=sample_points(side);show([hands[side]])
 before,report=measure(side,tree,ids);print('GRIP BEFORE',slot,before,json.dumps(report),flush=True)
 def apply(params):
  q={k:v.copy() for k,v in original.items()}
  for (name,axis,limit),v in zip(spec,params):q[name]=rotation(q[name],axis,v)
  for n,v in q.items():P[n].rotation_quaternion=v
  update();w.matrix=M;update()
 def score(params):
  if math.sqrt(sum(x*x for x in params[:3]))>.46:return 1
  apply(params);err,_=measure(side,tree,ids)
  # A small regularizer preserves the original anatomical action when
  # several nearby solutions would produce similar contact.
  return err+.00023*sum(abs(x) for x in params)
 p=[0.0]*len(spec);best=score(p);start=time.time()
 for step in (.22,.15,.085,.045):
  for i,(n,axis,lim) in enumerate(spec):
   old=p[i];selected=old;local=best
   for d in (-step,step):
    val=max(-lim,min(lim,old+d))
    if val==old:continue
    p[i]=val;cost=score(p)
    if cost<local:local=cost;selected=val
   p[i]=selected;best=local
  print('GRIP SOLVER',slot,step,'score',round(best,6),'elapsed',round(time.time()-start,2),flush=True)
 apply(p);after,report=measure(side,tree,ids);print('GRIP AFTER',slot,after,json.dumps(report),'params',json.dumps(p),flush=True)
 # If the exact native fit cannot improve enough, leave original unchanged.
 if after>=before*.86:
  print('GRIP FIT RETAINS ORIGINAL',slot,before,after,flush=True)
  p=[0.0]*len(p);after=before
 for n,v in original.items():P[n].rotation_quaternion=v
 update();w.matrix=M;update()
 return spec,p,before,after
plans=[
 ('greatsword','L','Armory • greatsword stance',r'Wrapped grip|Hilt binding|extended leather grip winding',
 ['Armory • greatsword stance','Armory • greatsword advance','Armory • greatsword cleave']),
 ('glaive','L','Armory • glaive stance',r'tightly wound grip|Ironwood glaive shaft|secondary wrapped grip|Forged shaft collar',
 ['Armory • glaive stance','Armory • glaive advance','Armory • glaive thrust']),
]
fits=[]
for slot,side,label,pattern,names in plans:
 fitdata=fit(slot,side,label,pattern);fits.append((slot,side,names,*fitdata))
show([])
for slot,side,names,spec,params,base_score,good_score in fits:
 names_to_modify=sorted(set(x[0] for x in spec))
 w=P['weapon.L'];primary=P['weapon.R']
 for label in names:
  a=bpy.data.actions[label];action(a)
  first,last=map(round,a.frame_range);frames=list(range(first,last+1));samples=[]
  for frame in frames:
   scene.frame_set(frame);update()
   rel=primary.matrix.inverted()@w.matrix;offset=math.hypot(rel.translation.x,rel.translation.z)
   samples.append((frame,{n:P[n].rotation_quaternion.copy() for n in names_to_modify},w.matrix.copy(),primary.matrix.copy(),offset))
  worst=0;releases=[]
  for frame,q,world,right_world,offset in samples:
   scene.frame_set(frame);update()
   # Real arm reach ends before the polearm's full extension. A clear
   # releasing hand is anatomically preferable to stretching the arm.
   release=max(0,min(1,(offset-.018)/.041)) if slot=='glaive' and label.endswith('thrust') else 0
   release=release*release*(3-2*release);releases.append((frame,release))
   for (n,axis,lim),v in zip(spec,params):q[n]=rotation(q[n],axis,v*(1-release))
   if release:
    for n in names_to_modify:
     if not n.startswith(digits):continue
     if n.startswith('thumb'):ang=.24
     else:ang=.50 if '.01.' in n else .65 if '.02.' in n else .36
     q[n]=rotation(q[n],0,ang*release)
   for n in names_to_modify:P[n].rotation_quaternion=q[n]
   update();w.matrix=world;update()
   error=max(abs(w.matrix[i][j]-world[i][j]) for i in range(4) for j in range(4));rerr=max(abs(primary.matrix[i][j]-right_world[i][j]) for i in range(4) for j in range(4));worst=max(worst,error,rerr)
   for n in names_to_modify:P[n].keyframe_insert('rotation_quaternion',frame=frame,group=n)
   for k in ('location','rotation_quaternion','scale'):w.keyframe_insert(k,frame=frame,group=w.name)
  assert worst<.00012,(label,worst)
  if label.endswith('glaive thrust'):
   assert releases[0][1]==0 and releases[-1][1]==0 and max(r for _,r in releases)>.9,releases
   print('INTENTIONAL RELEASING HAND',json.dumps(releases),flush=True)
  print('PRESERVED BOTH WEAPON MATRICES',label,len(frames),'max matrix error',worst,flush=True)
for o,(hv,hs) in visibility.items():o.hide_viewport=hv;o.hide_set(hs)
for t,m in nla:t.mute=m
if old_action:action(old_action)
else:rig.animation_data.action=None
scene.frame_set(old_frame);update()
scene['two_handed_fit']='Actual second-hand contact with extended sword hilt and secondary glaive leather; deliberate release and regrip at full polearm extension.'
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
