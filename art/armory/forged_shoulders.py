"""Blackglass original modular armor sculpt: a continuous bind-space shaping
of each existing shoulder shell and the exact accompanying rolled edges,
fasteners, seams and inlays. Preserve every topology and weighted attachment."""
import bpy,sys,math,json,hashlib,struct
from mathutils import Vector
from math import sin,cos,pi,exp,atan2
scene=bpy.context.scene
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE')
assert not rig.get('forged_shoulders_v1')
oldact=rig.animation_data.action;oldframe=scene.frame_current
tracks=[(t,t.mute) for t in rig.animation_data.nla_tracks]
for t,_ in tracks:t.mute=True
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
def smooth(t):
 t=max(0.,min(1.,t));return t*t*(3-2*t)
def g(x,c,w):return exp(-((x-c)/w)**2)
def vertex_hash(o,coordinates=True):
 h=hashlib.sha256()
 for v in o.data.vertices:
  if coordinates:h.update(struct.pack('<3f',*v.co))
  for w in v.groups:h.update(struct.pack('<If',w.group,w.weight))
  h.update(b'\xff')
 for p in o.data.polygons:
  h.update(struct.pack('<II',len(p.vertices),p.material_index))
  h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 return h.hexdigest()
def label(o):
 for index,key in enumerate(('forged crown','articulated upper lame','articulated lower lame')):
  if key in o.name:return index
 return None
def selected(o):
 return o.type=='MESH' and o.get('asset_set') in ('wayfarer','oathbound','riftwarden') and str(o.get('equip_slot','')).startswith('shoulders.') and label(o)!=None
targets=[o for o in bpy.data.objects if selected(o)]
untouched=[o for o in bpy.data.objects if o.type=='MESH' and not selected(o)]
assert len(targets)>65
before={o.name:vertex_hash(o,False) for o in targets}
other={o.name:vertex_hash(o) for o in untouched}
rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
specs={'wayfarer':[(-.18,.39,.082,1.86),(.18,.62,.069,1.68)],'oathbound':[(-.22,.42,.108,1.96),(.17,.59,.093,1.86),(.39,.79,.080,1.66)],'riftwarden':[(-.21,.36,.103,1.92),(.12,.55,.087,1.84),(.32,.72,.076,1.70)]}
stats={}
for o in targets:
 kit=o['asset_set'];side=o['equip_slot'][-1];layer=label(o)
 bone=rig.data.bones['upper_arm.'+side];origin=bone.head_local;axis=(bone.tail_local-origin).normalized();L=bone.length
 outer=Vector((1 if side=='L' else -1,0,.45));outer=(outer-axis*outer.dot(axis)).normalized()
 front=Vector((0,-1,0));front=(front-axis*front.dot(axis)-outer*front.dot(outer)).normalized()
 start,end,radius,spread=specs[kit][layer]
 # Existing geometry is already in armature bind coordinates. Respect
 # transforms explicitly so subsequent native equipment meshes remain editable.
 toRig=rig.matrix_world.inverted()@o.matrix_world;fromRig=toRig.inverted()
 mx=0.;total=0
 for v in o.data.vertices:
  p=toRig@v.co;off=p-origin;distance=off.dot(axis);rr=off-axis*distance;r=rr.length
  if r<.00001:continue
  a=atan2(rr.dot(front),rr.dot(outer));u=max(-1.2,min(1.2,a/spread));t=(distance/L-start)/(end-start)
  t=max(0.,min(1.,t));sleeve=smooth((r-.036)/.037)
  # The keel has a deliberately sharp but finite cross-sectional chamfer.
  # It is the same continuous mapping for solid shell, interior skin,
  # beveled lip, peened fittings, sewn rim and actual metallic inlay.
  if kit=='oathbound':
   keel=max(0.,1-abs(u)*2.8)**1.50
   crown=(.047*keel*(.32+.68*g(t,.35,.23))-.016*g(abs(u),.62,.22)+.008*g(abs(u),.90,.19))*sin(pi*t)**.47
   lip=(.042*g(u,-.08,.32)-.017*g(abs(u),.73,.18))*t**2-.036*g(u,.04,.30)*g(t,.31,.21)
   if layer: crown*=.55;lip*=.58
   # The shield side retains a fuller outward crest; the weapon side
   # cuts back further around the leading edge for active strikes.
   crown*=1.12 if side=='L' else .91
   shear=-.095*max(0.,u)*sin(pi*t)**1.2 if side=='R' else -.04*max(0.,u)*sin(pi*t)
  elif kit=='riftwarden':
   keel=max(0.,1-abs(u+.18)*3.2)**1.35
   crown=(.049*keel*(.38+.62*g(t,.37,.23))+.025*g(u,-.61,.17)-.019*g(u,.54,.26))*sin(pi*t)**.48
   lip=(.054*g(u,-.36,.28)-.020*g(u,.66,.23))*t**2-.056*g(u,-.31,.24)*g(t,.33,.20)
   if layer:crown*=.53;lip*=.62
   shear=-.24*g(u,-.54,.40)*sin(pi*t)**.7
  else:
   # The leather kit is pressed over the anatomical sleeve, not plate.
   # A broad compression fold and edge-roll give a softer characteristic.
   crown=(.008*g(u,-.16,.45)-.007*g(abs(u),.71,.24))*sin(pi*t)**.9
   lip=(.010*g(u,.04,.48)-.006*g(abs(u),.80,.18))*t**2
   if layer:crown*=.65;lip*=.75
   shear=.035*sin(u*pi)*sin(pi*t)
  if layer==0 and kit!='wayfarer':
   # Tuck the upper rolled cuff into the padded joint, instead of
   # leaving a hollow tubular lip pointing toward the neck.
   tuck=(1-smooth(t/.22))*(.25+.75*g(abs(u),.85,.30))
   crown-=.009*tuck;lip+=.016*tuck
  dr=crown*sleeve;dl=lip*sleeve;da=shear*sleeve
  # Angular remap is gradual; no face inversion or disconnected details.
  newr=max(.005,r+dr);q=origin+axis*(distance+dl)+(cos(a+da)*outer+sin(a+da)*front)*newr
  delta=(q-p).length
  if delta>.065:q=p+(q-p)*(.065/delta);delta=.065
  v.co=fromRig@q;mx=max(mx,delta);total+=delta
 o.data.update();o['forged_shoulder_finish']='continuous hand-defined keel, swept terminal blade and actual coherent wrapped edges'
 key=kit+'.'+side+'.'+str(layer);d=stats.setdefault(key,{'parts':0,'vertices':0,'maxDisplacement':0.,'meanSum':0.})
 d['parts']+=1;d['vertices']+=len(o.data.vertices);d['maxDisplacement']=max(d['maxDisplacement'],mx);d['meanSum']+=total
for o in targets:assert vertex_hash(o,False)==before[o.name],o.name
for o in untouched:assert vertex_hash(o)==other[o.name],o.name
assert len(rig.data.bones)==193 and all(b.matrix_local==rest[b.name] for b in rig.data.bones)
assert len(stats)==16 and all(v['maxDisplacement']>.002 for v in stats.values())
for v in stats.values():v['meanDisplacement']=v.pop('meanSum')/max(1,v['vertices'])
rig['forged_shoulders_v1']=True
for t,m in tracks:t.mute=m
rig.animation_data.action=oldact
if oldact and getattr(oldact,'slots',None):rig.animation_data.action_slot=oldact.slots[0]
scene.frame_set(oldframe);bpy.context.view_layer.update()
print('FORGED NATIVE AUDIT '+json.dumps({'parts':len(targets),'preservedParts':len(untouched),'boneCount':len(rest),'topologyWeightsExact':True,'untouchedVertexExact':True,'sets':stats}),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=sys.argv[sys.argv.index('--')+1],compress=True)
