"""Refine the original four modular waist panels into a physically motivated
three-column cloth lattice. Original edge controls/motion and pinned belt
attachments remain intact. New center controls preserve interpolation
and respond to measured width compression with an outward cloth bow."""
import bpy,sys,math,re,json,hashlib,struct
import numpy as np
from mathutils import Vector,Quaternion
from math import exp,sin,pi,sqrt
scene=bpy.context.scene;rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert len(rig.data.bones)==193 and not rig.get('waist_lattice_v1')
oldact=rig.animation_data.action;oldframe=scene.frame_current
tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
mesh=[o for o in bpy.data.objects if o.type=='MESH']
def signature(o,geometry=True):
 h=hashlib.sha256()
 for v in o.data.vertices:
  if geometry:
   h.update(struct.pack('<3f',*v.co))
   for g in v.groups:h.update(struct.pack('<If',g.group,g.weight))
   h.update(b'\xff')
 for p in o.data.polygons:
  h.update(struct.pack('<II',len(p.vertices),p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 for uv in o.data.uv_layers:
  for q in uv.data:h.update(struct.pack('<2f',*q.uv))
 return h.hexdigest()
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
def G(x,c,w):return exp(-((x-c)/w)**2)
def qmul(a,b):
 w,x,y,z=a;u,i,j,k=b
 return np.array([w*u-x*i-y*j-z*k,w*i+x*u+y*k-z*j,w*j-x*k+y*u+z*i,w*k+x*j-y*i+z*u])
def blend(mats,ws):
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
panels=('frontL','frontR','sideL','sideR')
oldnames=[f'cloth.{p}.{j:02d}.{i:02d}' for p in panels for j in range(5) for i in range(2)]
assert all(n in rig.data.bones for n in oldnames)
oldrest={n:rig.data.bones[n].matrix_local.copy() for n in oldnames}
oldinv={n:m.inverted() for n,m in oldrest.items()}
restall={b.name:b.matrix_local.copy() for b in rig.data.bones}
basis={};src={};field={}
for p in panels:
 for j in range(5):
  n=f'cloth.waist.{p}.{j:02d}.01'
  w=[(f'cloth.{p}.{j:02d}.00',.5),(f'cloth.{p}.{j:02d}.01',.5)]
  basis[n]=blend(oldrest,w);src[n]=w;field[n]=(p,j)
assert len(basis)==20
remap={}
for o in mesh:
 if o.get('asset_set') not in ('oathbound','riftwarden'):continue
 rows=[];has=False
 for v in o.data.vertices:
  ws=[(o.vertex_groups[g.group].name,g.weight) for g in v.groups if g.weight>1e-7]
  panelws=[(n,w) for n,w in ws if n in oldnames]
  if not panelws:rows.append(None);continue
  has=True;assert len(panelws)==len(ws) and abs(sum(w for n,w in panelws)-1)<.001,(o.name,v.index)
  p=panelws[0][0].split('.')[1];assert all(n.split('.')[1]==p for n,w in panelws)
  u=sum(int(n.split('.')[-1])*w for n,w in panelws);t=sum(int(n.split('.')[-2])/4*w for n,w in panelws)
  x=max(0.,min(2.,u*2));y=max(0.,min(4.,t*4));i=min(1,int(x));j=min(3,int(y));a=x-i;b=y-j
  def name(j,i):return f'cloth.waist.{p}.{j:02d}.01' if i==1 else f'cloth.{p}.{j:02d}.{i//2:02d}'
  w=[(name(j+v,i+c),weight) for c,v,weight in ((0,0,(1-a)*(1-b)),(1,0,a*(1-b)),(0,1,(1-a)*b),(1,1,a*b)) if weight>1e-7]
  rows.append((p,u,t,w))
 if has:
  assert all(rows),(o.name,'mixed cloth and other groups')
  remap[o]=rows
assert len(remap)>=24,len(remap)
cloth=[o for o in remap if 'double-sided tailored textile' in o.name.lower()]
assert len(cloth)==8,[o.name for o in cloth]
other={o.name:signature(o) for o in mesh if o not in remap}
before={o.name:signature(o,False) for o in remap}
# New center bone rest transforms inherit the real midline of the original
# two-column lattice. Old named bones and every non-waist mesh stay unchanged.
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT');rig.hide_set(False);rig.hide_viewport=False;rig.select_set(True)
bpy.context.view_layer.objects.active=rig;bpy.ops.object.mode_set(mode='EDIT')
eb=rig.data.edit_bones
for n,M in basis.items():
 b=eb.new(n);b.head=M.translation;b.tail=M.translation+M.to_3x3().col[1]*.055
 b.align_roll(M.to_3x3().col[2]);b.parent=eb['pelvis'];b.use_connect=False;b.use_deform=True
bpy.ops.object.mode_set(mode='OBJECT');P=rig.pose.bones
for n in basis:P[n].rotation_mode='QUATERNION'
newrest={n:P[n].bone.matrix_local.copy() for n in basis}
assert len(rig.data.bones)==213
for n,M in restall.items():assert rig.data.bones[n].matrix_local==M,n
# Actual continuous folded cloth and matching inset borders are deformed
# using the original mathematical skin parameters, not object name guesses.
vert=0;pinned=0;maxSculpt=0.;folded=0
for o,rows in remap.items():
 for g in list(o.vertex_groups):
  if g.name in oldnames:o.vertex_groups.remove(g)
 used={n for _,_,_,w in rows for n,k in w}
 groups={n:o.vertex_groups.get(n) or o.vertex_groups.new(name=n) for n in used}
 for vi,(p,u,t,w) in enumerate(rows):
  assert 1<=len(w)<=4 and abs(sum(k for n,k in w)-1)<.00001
  for n,k in w:groups[n].add([vi],k,'REPLACE')
  v=o.data.vertices[vi];x=2*u-1;s=1 if p.endswith('L') else -1;front=p.startswith('front')
  no=Vector((s*.13,-1,0) if front else (s*.79,.61,0)).normalized()
  free=smooth((t-.12)/.19)
  # Soft fabric strain travels diagonally from the waist seam, separating
  # broad weighted folds from narrow pressure creases and curled hems.
  pleat=(.008*G(x,-.48+.22*t,.18)+.010*G(x,.32-.20*t,.17)+.004*G(x,.80-.10*t,.10))*free
  lock=.006*G(t,.26+.10*x,.065)*G(x,-.06,.58)*free
  curl=.014*t**5*(.38+.62*G(x,.71*s,.27))
  dz=.011*t**5*sin(x*3.1+s*.65)+.009*t**7*abs(x)
  if t<.12:pinned+=1;dz=0;curl=0
  dis=no*(pleat+lock+curl)+Vector((0,0,dz))
  v.co+=dis;maxSculpt=max(maxSculpt,dis.length);folded+=dis.length>.001
  vert+=1
 o.data.update();assert signature(o,False)==before[o.name],o.name
 o['waist_lattice_finish']='actual folded drape, center bend controls, original UV and original belt attachments'
for o in mesh:
 if o not in remap:assert signature(o)==other[o.name],o.name
actions=sorted([a for a in bpy.data.actions if a.name.startswith(('Armory • ','Attack • ','Defeat • ','Evade • ','Guard • ','Idle • ','Run • '))],key=lambda a:a.name)
assert len(actions)==21
stats=[];oldbone=[n for n in restall]
for act in actions:
 rig.animation_data.action=act
 if getattr(act,'slots',None):rig.animation_data.action_slot=act.slots[0]
 first,last=map(round,act.frame_range);lastQ={};maxBow=0;maxDrift=0;keys=0
 for frame in range(first,last+1):
  scene.frame_set(frame);bpy.context.view_layer.update()
  protected={n:P[n].matrix.copy() for n in oldbone}
  transforms={n:P[n].matrix@oldinv[n] for n in oldnames}
  for n,w in src.items():
   p,j=field[n];a,b=(q[0] for q in w)
   D=blend(transforms,w);M=D@newrest[n]
   # Actual edge compression creates a bending sag, bounded to keep the
   # free panel clear of the articulated leg. Width is measured in pose,
   # not guessed from action name or a periodic motion wave.
   actual=(P[a].matrix.translation-P[b].matrix.translation).length
   original=(oldrest[a].translation-oldrest[b].translation).length
   compression=sqrt(max(0.,original*original-actual*actual))*.34
   angle=transforms[a].to_quaternion().rotation_difference(transforms[b].to_quaternion()).angle
   bend=min(.013,compression+min(.005,angle*.003))*smooth(j/3)
   s=1 if p.endswith('L') else -1
   outward=(D.to_3x3()@Vector((s*.13,-1,0) if p.startswith('front') else (s*.79,.61,0))).normalized()
   M.translation+=outward*bend
   P[n].matrix=M
   q=P[n].rotation_quaternion.copy()
   if n in lastQ and q.dot(lastQ[n])<0:q.negate();P[n].rotation_quaternion=q
   lastQ[n]=q
   for prop in ('location','rotation_quaternion'):P[n].keyframe_insert(data_path=prop,frame=frame,group=n)
   maxBow=max(maxBow,bend);keys+=1
  bpy.context.view_layer.update()
  maxDrift=max(maxDrift,max(abs(P[n].matrix[i][j]-M[i][j]) for n,M in protected.items() for i in range(4) for j in range(4)))
 assert maxDrift<.00001,(act.name,maxDrift)
 stats.append({'clip':act.name,'frames':last-first+1,'keyedPoses':keys,'maxBend':maxBow,'oldPoseDrift':maxDrift})
 print('WAIST CLOTH LATTICE CLIP',act.name,last-first+1,'max actual compression bend',maxBow,'protected matrix drift',maxDrift,flush=True)
rig['waist_lattice_v1']=True
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
for tr,m in tracks:tr.mute=m
scene.frame_set(oldframe);bpy.context.view_layer.update()
print('NATIVE WAIST LATTICE '+json.dumps({'panels':len(cloth),'allParts':len(remap),'vertices':vert,'pinnedVertices':pinned,'sculptedVertices':folded,'maxSculptDisplacement':maxSculpt,'newCenterControls':20,'oldBoneCount':193,'boneCount':213,'unchangedNonWaistMeshes':len(other),'originalUVTopologyExact':True,'clips':stats}),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
