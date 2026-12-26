"""Fit real foot placement to the authored rest skeleton, retaining the original
body/face/attack motion. Original continuous meshes supply measured sole heights.
The travel cycle has a linear stance phase and a smooth lifted return."""
import bpy,math
from mathutils import Vector,Matrix
from math import sin,cos,pi,sqrt
from ember_kit import action_curves
SPECS={
 'emberling':(.13,.085,[('','','footL',0),('','','footR',.5)]),
 'ash_imp':(.24,.11,[('legL','shinL','footL',0),('legR','shinR','footR',.5)]),
 'furnace_hound':(.225,.087,[('legFL','shinFL','pawFL',0),('legFR','shinFR','pawFR',.5),('legBL','shinBL','pawBL',.5),('legBR','shinBR','pawBR',0)]),
 'slag_beetle':(.19,.073,[('leg'+k+str(j),'shin'+k+str(j),'tip'+k+str(j),.5*((j+(k=='R'))%2)) for k in ('L','R') for j in range(3)]),
 'obsidian_crawler':(.19,.085,[('leg'+k+str(j),'shin'+k+str(j),'tip'+k+str(j),.5*((j+(k=='R'))%2)) for k in ('L','R') for j in range(4)]),
}
def fit_grounded_gait(rig,parts):
 kind=rig['creature']
 if kind not in SPECS:
  rig['gait_stride']=.45;return
 span,lift,chains=SPECS[kind];P=rig.pose.bones;scene=bpy.context.scene
 B=lambda name:P[kind+'_'+name]
 old=rig.animation_data.action;oldframe=scene.frame_current
 # Measure actual dominant foot-group vertices, including the original
 # claws and the transferred skin weights, rather than guessing sole height.
 feet={}
 for upper,lower,foot,offset in chains:
  key=kind+'_'+foot;vertices=[]
  for ob in parts:
   group=ob.vertex_groups.get(key)
   if not group:continue
   for v in ob.data.vertices:
    w=next((g.weight for g in v.groups if g.group==group.index),0)
    if w>.52:vertices.append((ob,v.index,v.co.z))
  assert vertices,(kind,foot)
  bottom=min(v[2] for v in vertices)
  feet[foot]=(bottom,vertices)
 floor=min(v[0] for v in feet.values())
 rig['gait_stride']=float(span*2)
 rig['gait_floor']=float(floor)
 rig['gait_span']=float(span)
 def aim(p,head,tail):
  current=(p.tail-p.head).normalized();desired=(tail-head).normalized()
  assert desired.length>.80
  R=current.rotation_difference(desired).to_matrix().to_4x4()
  M=R@p.matrix;M.translation=head;p.matrix=M
 def fit(upper,lower,foot,target,pitch=0):
  fp=B(foot)
  if upper:
   up,lo=B(upper),B(lower);H=up.head.copy()
   d=target-H;dist=d.length;direction=d.normalized()
   L1=up.bone.length;L2=lo.bone.length
   safe=max(abs(L1-L2)+.0008,min(L1+L2-.0010,dist))
   T=H+direction*safe
   along=(L1*L1-L2*L2+safe*safe)/(2*safe)
   height=sqrt(max(0,L1*L1-along*along))
   guide=lo.head-H;guide-=direction*guide.dot(direction)
   if guide.length<.0005:
    guide=lo.bone.head_local-up.bone.head_local;guide-=direction*guide.dot(direction)
   if guide.length<.0002:guide=Vector((0,-1,0))-direction*direction.y
   K=H+direction*along+guide.normalized()*height
   aim(up,H,K);bpy.context.view_layer.update()
   aim(lo,K,T);bpy.context.view_layer.update()
  else:T=target
  # Preserve the original foot's world orientation while planted. A light
  # pitch while lifting produces a visible deliberate toe-off.
  M=fp.bone.matrix_local.copy()
  if pitch:
   rot=Matrix.Rotation(pitch,4,'X');M=rot@M
  M.translation=T;fp.matrix=M
  bpy.context.view_layer.update()
  return (fp.head-target).length
 affected=[B(n) for upper,lower,foot,_ in chains for n in (upper,lower,foot) if n]
 for act_name in ('idle','travel'):
  action=bpy.data.actions[kind+' • '+act_name];rig.animation_data.action=action
  if getattr(action,'slots',None):rig.animation_data.action_slot=action.slots[0]
  first,last=map(round,action.frame_range);max_error=0.;planted_errors=[];penetration=[]
  for frame in range(first,last+1):
   t=(frame-first)/max(1,last-first);scene.frame_set(frame);bpy.context.view_layer.update()
   if kind=='furnace_hound':
    body=B('body');M=body.matrix.copy();M.translation.z-=.010 if act_name=='travel' else .004;body.matrix=M
    body.keyframe_insert(data_path='location',frame=frame,group=body.name);bpy.context.view_layer.update()
   phase_data=[]
   for upper,lower,foot,offset in chains:
    fp=B(foot);base=fp.bone.head_local.copy()
    base.z+=floor-feet[foot][0]+.003
    phase=(t+offset)%1.0
    if act_name=='travel':
     if phase<.5:
      q=phase*2;dy=span*(q-.5);dz=0;pitch=0.;stance=True
     else:
      q=(phase-.5)*2;f=q*q*(3-2*q);dy=span*(.5-f);dz=lift*sin(pi*q)**1.12;pitch=-.18*sin(q*2*pi);stance=False
     target=base+Vector((0,dy,dz))
    else:target=base;stance=True;pitch=0
    error=fit(upper,lower,foot,target,pitch);max_error=max(max_error,error);phase_data.append((foot,stance))
   for b in affected:
    for prop in ('rotation_euler','location','scale'):b.keyframe_insert(data_path=prop,frame=frame,group=b.name)
   # Observe actual native mesh point positions on each planted foot.
   if frame%3==0:
    dg=bpy.context.evaluated_depsgraph_get();dg.update();cache={}
    for foot,stance in phase_data:
     if not stance:continue
     bottom=1.
     for ob,index,_ in feet[foot][1]:
      if ob not in cache:
       eo=ob.evaluated_get(dg);m=eo.to_mesh();cache[ob]=(eo,m)
      eo,m=cache[ob];bottom=min(bottom,(eo.matrix_world@m.vertices[index].co).z)
     # Accept small native skin transfer errors, but record them explicitly.
     planted_errors.append(abs(bottom-floor));penetration.append(max(0,floor-bottom))
    for eo,m in cache.values():eo.to_mesh_clear()
  print('GROUNDED NATIVE GAIT',kind,act_name,'frames',last-first+1,'stance span',span,'actual ground',round(floor,5),'max target error',round(max_error,5),'max planted mesh error',round(max(planted_errors or [0]),5),'penetration',round(max(penetration or [0]),5),flush=True)
  assert max_error<.020 and max(planted_errors or [0])<.024 and max(penetration or [0])<.008,(kind,act_name,max_error,max(planted_errors or [0]),max(penetration or [0]))
  # Dense native keys make both contact halves and loop boundaries explicit.
  for fc in action_curves(action):
   if any(b.name in fc.data_path for b in affected):
    for key in fc.keyframe_points:key.interpolation='LINEAR'
 rig.animation_data.action=old
 if old and getattr(old,'slots',None):rig.animation_data.action_slot=old.slots[0]
 scene.frame_set(oldframe)
 for b in P:b.rotation_euler=(0,0,0);b.location=(0,0,0);b.scale=(1,1,1)
 bpy.context.view_layer.update()
