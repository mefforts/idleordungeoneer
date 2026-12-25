"""Original weapon-specific key poses, anatomically constrained shoulder/elbow
solves and an actual skeletal bow draw. Uses the original rig and motion cycles."""
import sys,os
sys.path.insert(0,os.path.dirname(__file__))
from core import *
from mathutils import Matrix,Quaternion,Vector
P=rig.pose.bones
# Pose-only authoring need not evaluate hundreds of dense modular meshes.
hidden=[(o,o.hide_viewport) for o in bpy.data.objects if o.type=='MESH']
for o,_ in hidden:o.hide_viewport=True
bpy.context.view_layer.update()
def update():bpy.context.view_layer.update()
def V(x):return Vector(x)
def basis(axis,front):
 y=V(axis).normalized();z=V(front)-y*y.dot(V(front))
 if z.length<1e-4:z=V((1,0,0))-y*y.x
 z.normalize();x=y.cross(z).normalized();z=x.cross(y).normalized()
 return Matrix((x,y,z)).transposed().to_quaternion()
def point_bone(p,direction):
 direction=direction.normalized();head=p.head.copy();q=(p.tail-p.head).normalized().rotation_difference(direction)
 m=(q@p.matrix.to_quaternion()).to_matrix().to_4x4();m.translation=head;p.matrix=m;update()
def grip(side,target,axis,front,pole):
 a,b,h,w=(P[n+'.'+side] for n in ['upper_arm','forearm','hand','weapon'])
 # The wrist/grip relative transform is retained. The fingers are not
 # detached from the weapon; socket and palm rotate as a single unit.
 W=basis(axis,front)
 Q=W@w.bone.matrix_local.to_quaternion().inverted()
 wrist=V(target)-Q@(w.bone.head_local-h.bone.head_local)
 S=a.head.copy();l1=a.bone.length;l2=b.bone.length
 d=wrist-S;length=max(.045,min(d.length,l1+l2-.008));direction=d.normalized()
 end=S+direction*length;perp=V(pole)-S;perp-=direction*perp.dot(direction)
 if perp.length<1e-4:perp=direction.cross(V((0,1,0)))
 perp.normalize();along=(l1*l1-l2*l2+length*length)/(2*length)
 elbow=S+direction*along+perp*math.sqrt(max(.00001,l1*l1-along*along))
 point_bone(a,elbow-S);point_bone(b,end-b.head)
 M=(Q@h.bone.matrix_local.to_quaternion()).to_matrix().to_4x4();M.translation=b.tail.copy();h.matrix=M
 w.rotation_quaternion=Quaternion();w.location=(0,0,0);update()
 return w.head.copy()
def rotate_world(p,axis,ang):
 head=p.head.copy();M=(Quaternion(V(axis),ang)@p.matrix.to_quaternion()).to_matrix().to_4x4();M.translation=head;p.matrix=M;update()
def fingers(side,openness):
 for p in P:
  if p.name.endswith('.'+side) and any(p.name.startswith(a+'.') for a in ('thumb','index','middle','ring','little')):
   # Opening gently uncurls the distal joints from the authored grasp,
   # with different degrees for thumb and each phalanx.
   if p.name.startswith('thumb'):ang=.16*openness
   else:ang=(.34 if '.01.' in p.name else .43 if '.02.' in p.name else .24)*openness
   p.rotation_quaternion=p.rotation_quaternion@Quaternion((1,0,0),ang*(1 if side=='L' else -1))
def smooth01(t):return max(0,min(1,t))**2*(3-2*max(0,min(1,t)))
def curve(keys,t):
 if t<=keys[0][0]:return V(keys[0][1]) if isinstance(keys[0][1],tuple) else keys[0][1]
 for (a,v),(b,w) in zip(keys,keys[1:]):
  if t<=b:
   f=smooth01((t-a)/(b-a));return V(v).lerp(V(w),f) if isinstance(v,tuple) else mix(v,w,f)
 return V(keys[-1][1]) if isinstance(keys[-1][1],tuple) else keys[-1][1]
def solve(style,phase,attack,moving):
 t=phase;breath=.012*sin(t*2*pi);sway=.012*cos(t*2*pi) if moving else 0.
 if style=='bow':
  # Nocking, drawing to the cheek, release, then settle. Left shoulder
  # stays down; the extended bow arm and lifted rear elbow are purposeful.
  draw=curve([(0,.38),(.08,.65),(.16,1),(.23,1),(.31,0),(.78,0),(1,0)],t) if attack else .07
  raise_=curve([(0,.25),(.14,.90),(.21,1),(.40,.94),(1,0)],t) if attack else .09
  rotate_world(P['chest'],(0,0,1),-.73*raise_);rotate_world(P['head'],(0,0,1),.52*raise_)
  g=curve([(0,(.29,-.24,1.12)),(1,(-.012,-.54,1.37))],raise_);g.z+=breath;g.x+=sway
  shaft=V((.12*(1-raise_),.03,1));front=V((0,-1,0))
  G=grip('L',g,shaft,front,(.57,-.05,1.15))
  w=P['weapon.L'];T=w.matrix@w.bone.matrix_local.inverted()
  for label in ('upper','lower'):
   p=P['bow.limb.'+label];p.rotation_quaternion=Quaternion((1,0,0),(.105 if label=='upper' else -.105)*draw)
   P['bow.tip.'+label].rotation_quaternion=Quaternion((1,0,0),(.04 if label=='upper' else -.04)*draw)
  update();n=P['bow.nock'];undrawn=T@n.bone.head_local
  # The draw direction follows the shooting axis and ends at the string
  # hand, not at a disconnected decorative string.
  anchor=V((-.055,-.075,1.41))+V((sway,0,breath))
  relaxed=V((-.22,-.25,1.11))+V((0,0,breath))
  target=undrawn.lerp(anchor,draw);contact=raise_>0.05 and (not attack or t<.30)
  handtarget=relaxed.lerp(target, max(.25,raise_)) if contact else relaxed.lerp(anchor,.64*raise_)
  R=grip('R',handtarget,(.12,-.22,1),(0,-1,0),(-.38,.39,1.38))
  if contact and draw>.04:target=undrawn.lerp(R,min(1,draw*1.3))
  else:target=undrawn
  M=n.matrix.copy();M.translation=target;n.matrix=M;update()
  arrow=P['bow.arrow'];direction=G-target
  if direction.length<.025:direction=V((0,-1,0))
  A=basis(direction,(0,0,1)).to_matrix().to_4x4();A.translation=target;arrow.matrix=A
  # Do not leave a duplicate arrow floating after the release animation.
  # The existing combat system continues to own all actual projectiles.
  arrow.scale=(.0001,)*3 if attack and .26<t<.82 else (1,1,1)
  fingers('R',.18 if contact else .65);update()
 elif style=='staff':
  q=curve([(0,0),(.26,.4),(.48,1),(.65,.55),(1,0)],t) if attack else 0.
  rotate_world(P['chest'],(0,0,1),.14*q)
  G=V((-.30,-.20-.10*q,1.12+.13*q+breath));axis=V((-.10,-.23-.36*q,1))
  grip('R',G,axis,(0,-1,0),(-.56,.03,1.10))
  grip('L',(.22,-.33-.13*q,1.20+.15*q+breath),(.70,0,.42),(0,-1,0),(.52,-.05,1.12))
  fingers('L',.78);update()
 elif style=='glaive':
  q=curve([(0,0),(.24,-.45),(.49,1),(.62,.85),(1,0)],t) if attack else 0.
  rotate_world(P['chest'],(0,0,1),.15*q)
  G=V((-.075,-.19-.10*q,1.13+.03*q+breath));axis=V((.12+.32*(1-max(0,q)),-.45-.49*max(0,q),.77-.48*max(0,q))).normalized()
  R=grip('R',G,axis,(0,-1,0),(-.55,.02,1.12))
  grip('L',R+axis*.18,axis,(0,-1,0),(.50,-.04,1.03))
 elif style=='greatsword':
  wind=curve([(0,0),(.27,-1),(.47,.78),(.64,1),(1,0)],t) if attack else 0.
  rotate_world(P['chest'],(0,0,1),.24*wind)
  G=curve([(0,(-.10,-.30,1.17)),(.28,(-.22,-.11,1.43)),(.50,(.12,-.42,1.22)),(.65,(.22,-.28,1.07)),(1,(-.10,-.30,1.17))],t) if attack else V((-.10,-.30,1.17))
  axis=curve([(0,(.30,-.12,.94)),(.28,(-.34,.62,.71)),(.48,(.35,-.92,.08)),(.65,(.76,-.45,-.22)),(1,(.30,-.12,.94))],t).normalized() if attack else V((.30,-.12,.94)).normalized()
  G.z+=breath;R=grip('R',G,axis,(0,-1,0),(-.57,-.03,1.08))
  grip('L',R-axis*.074,axis,(0,-1,0),(.50,.02,1.05))
 elif style=='shield':
  q=curve([(0,0),(.25,-.4),(.5,1),(.67,.45),(1,0)],t) if attack else 0.
  rotate_world(P['chest'],(0,0,1),.10*q)
  grip('R',(-.22,-.23-.20*q,1.13+breath),(.18,-.22-.65*max(0,q),.9-.45*max(0,q)),(0,-1,0),(-.57,.05,1.08))
  grip('L',(.22,-.32-.05*q,1.19+breath),(.05,-.08,1),(0,-1,0),(.54,.03,1.04))
# Preserve authored leg/root motion and detailed finger baseline. Sample
# before making new actions, so changing animation data cannot contaminate it.
names=[p.name for p in P if not p.name.startswith('cloth.')]
base={'idle':bpy.data.actions['Idle • drawn weapon'],'move':bpy.data.actions['Run • forward'],'attack':bpy.data.actions['Attack • crescent slash']}
samples={}
for mode,a in base.items():
 rig.animation_data.action=a
 count=25 if mode=='idle' else 13 if mode=='move' else 27
 start,end=a.frame_range
 frames=[]
 for i in range(count):
  t=i/(count-1);scene.frame_set(int(round(mix(start,end,t))));update()
  frames.append({n:(P[n].location.copy(),P[n].rotation_quaternion.copy(),P[n].scale.copy()) for n in names})
 samples[mode]=frames
for style in ['bow','staff','glaive','greatsword','shield']:
 for mode,label in [('idle','stance'),('move','advance'),('attack',{'bow':'draw','staff':'cast','glaive':'thrust','greatsword':'cleave','shield':'riposte'}[style])]:
  act=bpy.data.actions.new('Armory • '+style+' '+label);act.use_fake_user=True;rig.animation_data.action=act
  frames=samples[mode];last={}
  for i,poses in enumerate(frames):
   t=i/(len(frames)-1);frame=1+2*i if mode!='attack' else 1+i
   scene.frame_set(frame)
   for n,(l,r,s) in poses.items():
    p=P[n];p.rotation_mode='QUATERNION';p.location=l;p.rotation_quaternion=r;p.scale=s
    if n.startswith('bow.'):p.location=(0,0,0);p.rotation_quaternion=Quaternion()
   update();solve(style,t,mode=='attack',mode=='move')
   for n in names:
    p=P[n];q=p.rotation_quaternion.copy()
    if n in last and q.dot(last[n])<0:q.negate();p.rotation_quaternion=q
    last[n]=q.copy()
    p.keyframe_insert(data_path='rotation_quaternion',frame=frame,group=n);p.keyframe_insert(data_path='location',frame=frame,group=n);p.keyframe_insert(data_path='scale',frame=frame,group=n)
  for f in act.fcurves:
   for k in f.keyframe_points:k.interpolation='LINEAR'
  print('ARMORY ACTION',act.name,len(act.fcurves),act.frame_range[:],flush=True)
rig.animation_data.action=base['idle'];scene.frame_set(1)
scene['armory_motion']='Five weapon schools: hand-preserving two-bone arm solves; weapon-specific stances, locomotion and attack motion; real string/limb articulation.'
for o,v in hidden:o.hide_viewport=v
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
