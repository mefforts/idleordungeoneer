"""Native Bone Thrall refinement: cranial planes, long-bone anatomy and genuinely weighted burial cloth.
No replacement mesh, no external model, no new surface or altered combat/rig data."""
import bpy,sys,math,hashlib,struct,json
from pathlib import Path
from mathutils import Vector
import numpy as np
from math import exp,sin,cos,pi
env=Path(sys.argv[sys.argv.index('--')+1]);scene=bpy.context.scene
rigs=[r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')]
rig=next(r for r in rigs if r['creature']=='bone_thrall')
def smooth(x):
 x=max(0,min(1,x));return x*x*(3-2*x)
def g(x,c,w):return exp(-((x-c)/w)**2)
def colorhex(s):return [(v/255/12.92 if v/255<=.04045 else ((v/255+.055)/1.055)**2.4) for v in bytes.fromhex(s)]
def sig(o,sculpt=False):
 h=hashlib.sha256();m=o.data
 for v in m.vertices:
  if not sculpt:h.update(struct.pack('<3f',*v.co))
  for gr in v.groups:h.update(struct.pack('<If',gr.group,gr.weight))
 for f in m.polygons:
  h.update(struct.pack('<I',f.material_index));h.update(struct.pack('<'+'I'*len(f.vertices),*f.vertices))
 for l in m.uv_layers:
  for d in l.data:h.update(struct.pack('<2f',*d.uv))
 for a in m.color_attributes:
  if not sculpt:
   for d in a.data:h.update(struct.pack('<4f',*d.color))
 for v in o.vertex_groups:h.update(v.name.encode())
 for mat in m.materials:h.update(mat.name.encode())
 h.update(str(tuple(o.matrix_local)).encode())
 return h.hexdigest()
parts=[o for o in rig.children_recursive if o.type=='MESH']
other={r.name:{o.name:sig(o) for o in r.children_recursive if o.type=='MESH'} for r in rigs if r!=rig}
exact={o.name:sig(o) for o in parts};layout={o.name:sig(o,True) for o in parts}
bpy.context.view_layer.update()
to_rig={o.name:rig.matrix_world.inverted()@o.matrix_world for o in parts}
def points(o):return [to_rig[o.name]@v.co for v in o.data.vertices]
allp=[q for o in parts for q in points(o)]
lo=Vector(tuple(min(p[i] for p in allp) for i in range(3)));hi=Vector(tuple(max(p[i] for p in allp) for i in range(3)))
def paint(o,i,mult,target=None,amount=0):
 pig=o.data.color_attributes.get('Pigment')
 if not pig or pig.domain!='POINT':return
 c=list(pig.data[i].color)
 for j in range(3):
  cc=c[j]*mult
  if target:cc=cc*(1-amount)+target[j]*amount
  c[j]=max(.002,min(1,cc))
 pig.data[i].color=c
def guarded(p,delta):
 factor=1.0
 for j in range(3):
  if delta[j]>0:factor=min(factor,max(0,(hi[j]-p[j]-1e-6)/max(delta[j],1e-10)))
  elif delta[j]<0:factor=min(factor,max(0,(p[j]-lo[j]-1e-6)/max(-delta[j],1e-10)))
 # Keep the already authored extreme silhouette anchor points exact.
 if min(min(p[j]-lo[j],hi[j]-p[j]) for j in range(3))<2e-6:return Vector((0,0,0))
 return delta*max(0,min(1,factor))
counts={'cranialVertices':0,'jawVertices':0,'longBoneVertices':0,'clothVertices':0,'paintedVertices':0};changed=[];cloth=[];bone_parts=[];maxmove=0
for o in parts:
 n=o.name.lower();kind=None
 if 'cranium' in n:kind='skull'
 elif 'mandible • chin' in n:kind='jaw'
 elif any(a in n for a in ('humerus with','heavy triangular tibia','curved femur shaft','triangular shoulder blade','clavicle s curve')):kind='long'
 elif any(a in n for a in ('long front burial apron','split hip shroud','over-the-shoulder funeral mantle')) and not o.get('fitted_finish'):kind='cloth'
 if not kind:continue
 changed.append(o.name);mesh=o.data;A=to_rig[o.name];inv=A.to_3x3().inverted();N=inv.transposed()
 pp=points(o);uv=None;axis=None
 if kind=='cloth':
  cloth.append(o);assert mesh.uv_layers,(o.name,'missing UV')
  uv=[[] for v in mesh.vertices]
  for loop in mesh.loops:uv[loop.vertex_index].append(tuple(mesh.uv_layers.active.data[loop.index].uv))
 elif kind=='long':
  bone_parts.append(o)
  arr=np.array([list(p) for p in pp]);center=arr.mean(axis=0);_,_,axes=np.linalg.svd(arr-center,full_matrices=False);axis=axes[0]
  v0=(arr-center)@axis;mn=float(v0.min());mx=float(v0.max())
 for i,(v,p) in enumerate(zip(mesh.vertices,pp)):
  x,y,z=p;norm=(N@v.normal).normalized();d=Vector((0,0,0));shade=1.;blend=0.;tint=None
  if kind=='skull':
   a=abs(x);side=1 if x>=0 else -1
   # Hollow orbital structure is retained. The raised superciliary ridge,
   # tapered zygomatic plane and shallow temple groove shape light, not holes.
   front=1-smooth((y+.095)/.070)
   brow=g(a,.055,.035)*g(z,1.650,.021)*front
   cheek=g(a,.082,.028)*g(z,1.574,.023)*front
   temple=g(a,.105,.023)*g(z,1.622,.032)*smooth((y+.132)/.103)
   forehead=g(a,.045,.047)*g(z,1.685,.023)*front
   d=Vector((side*(.0025*cheek-.0025*temple),-.0045*brow-.0036*cheek-.0017*forehead+.0010*temple, .0028*brow-.0016*cheek))
   dry=g(a,.078,.04)*g(z,1.61,.071);shade=.91+.12*brow+.17*cheek-.20*temple+.05*sin(x*82+z*61)*sin(y*93)
   tint=colorhex('c4b49c');blend=.14+.09*dry;key='cranialVertices'
  elif kind=='jaw':
   # Preserve the tooth seat at upper mandible. Emphasize chin and broad
   # angle of the existing articulated lower jaw, rather than lengthen it.
   chin=g(x,0,.033)*g(z,1.448,.029);ramus=g(abs(x),.075,.035)*g(z,1.502,.041)
   d=Vector((math.copysign(.0028*ramus,x),-.0025*chin,-.0018*chin))
   shade=.90+.14*chin-.09*ramus+.045*sin(x*110+z*57);tint=colorhex('b4a18c');blend=.18;key='jawVertices'
  elif kind=='long':
   t=(float((np.array(list(p))-center)@axis)-mn)/max(1e-9,mx-mn)
   envelope=sin(pi*max(0,min(1,t)))**1.5
   # Anatomical raised muscular attachment ridge, rotating gently down shaft;
   # continuous near epiphyses, whose original joint contact is exact.
   a=math.atan2(float(norm.y),float(norm.x))
   ridge=exp(-((math.atan2(sin(a-.7-t*.65),cos(a-.7-t*.65)))/.43)**2)
   f=sin(pi*t)*.0010+.0027*ridge*envelope-.0006*envelope
   d=norm*f
   shade=.90+.21*ridge*envelope+.085*sin(t*11)*envelope;tint=colorhex('c4ad92');blend=.15;key='longBoneVertices'
  else:
   if not uv[i]:continue
   u=sum(p0[0] for p0 in uv[i])/len(uv[i]);t=sum(p0[1] for p0 in uv[i])/len(uv[i])
   u=max(0,min(1,u));t=max(0,min(1,t))
   mantle='over-the-shoulder' in n;hip='split hip shroud' in n
   start=.56 if mantle else .22
   amt=smooth((t-start)/(.92-start))*(1-.12*abs(2*u-1))
   # Paired inside/outside UV vertices get the same displacement: the
   # authored cloth thickness, hems, torn holes and weights are retained.
   p1=.22+.09*(t-.5);p2=.53-.06*(t-.55);p3=.79-.10*(t-.5)
   ridge=.95*g(u,p1,.047)+.70*g(u,p2,.055)+.78*g(u,p3,.053)
   valley=g(u,p1+.07,.048)+.64*g(u,p2+.08,.043)+.63*g(u,p3+.07,.041)
   sign=1 if mantle or hip else -1
   d=Vector((.0027*(u-.48)*amt,sign*(.0032+.0060*ridge-.0032*valley)*amt,.0014*sin(u*8.1+t*2.)*amt))
   edge=g(u,0,.065)+g(u,1,.065)+g(t,1,.075)
   worn=(.12+.30*edge)*smooth((t-.1)/.78)
   tint=colorhex('bba08a' if edge>.65 else ('60435b' if mantle else '55405c'))
   blend=min(.5,.18+worn);shade=.83+.28*ridge-.30*valley+.12*edge
   key='clothVertices'
  d=guarded(p,d)
  if d.length>1e-7:
   v.co+=inv@d;counts[key]+=1;maxmove=max(maxmove,d.length)
  paint(o,i,shade,tint,blend);counts['paintedVertices']+=1
 mesh.update()
print('THRALL SCULPT TARGETS',changed,flush=True)
assert len(cloth)==3 and len(bone_parts)>=8,(len(cloth),len(bone_parts))
assert counts['cranialVertices']>1000 and counts['jawVertices']>300 and counts['clothVertices']>1800 and counts['longBoneVertices']>1800,counts
for o in parts:
 assert sig(o,True)==layout[o.name],o.name
 if o.name not in changed:assert sig(o)==exact[o.name],o.name
for r in rigs:
 if r!=rig:assert {o.name:sig(o) for o in r.children_recursive if o.type=='MESH'}==other[r.name],r.name
allp2=[q for o in parts for q in points(o)]
lo2=Vector(tuple(min(p[i] for p in allp2) for i in range(3)));hi2=Vector(tuple(max(p[i] for p in allp2) for i in range(3)))
drift=max((lo-lo2).length,(hi-hi2).length);assert drift<1e-6,drift
# Exercise the actual native animated cloth using all three retained actions.
clips=sorted(a.name for a in bpy.data.actions if a.name.startswith('bone_thrall • '));assert len(clips)==3
for tr in rig.animation_data.nla_tracks:tr.mute=True
evaluated_samples=0;poses=set()
for name in clips:
 act=bpy.data.actions[name];rig.animation_data.action=act
 if getattr(act,'slots',None):rig.animation_data.action_slot=act.slots[0]
 for ratio in [.18,.38,.57,.82]:
  scene.frame_set(round(act.frame_range[0]+ratio*(act.frame_range[1]-act.frame_range[0])))
  dep=bpy.context.evaluated_depsgraph_get();dep.update();pose=[]
  for o in cloth:
   e=o.evaluated_get(dep);assert len(e.data.vertices)==len(o.data.vertices)
   for v in e.data.vertices:
    assert all(math.isfinite(c) for c in v.co)
   evaluated_samples+=len(e.data.vertices);pose.append(tuple(round(q,5) for q in e.data.vertices[len(e.data.vertices)//2].co))
  poses.add(tuple(pose))
assert len(poses)>2
rig.animation_data.action=None
for p in rig.pose.bones:p.matrix_basis.identity()
scene.frame_set(0);bpy.context.view_layer.update()
rig['mortuary_anatomy_v2']=True
audit=dict(**counts,originalParts=len(parts),sculptedParts=len(changed),clothPanels=3,otherCreaturesExact=len(other),otherPartsExact=len(parts)-len(changed),originalTopologyWeightsUVExact=True,originalNativeBoundsExact=True,maxBoundsDrift=drift,maxSculptMove=maxmove,originalBones=len(rig.data.bones),clips=clips,animatedClothVertexSamples=evaluated_samples,distinctClothPoses=len(poses))
print('BONE THRALL MORTUARY AUDIT '+json.dumps(audit),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(env),compress=True)
