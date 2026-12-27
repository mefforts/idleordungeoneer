"""Original Bone Thrall gaze: seat the existing orbital volumes, reduce toy-like
globes and shape the two original luminous soul embers. No new surfaces."""
import bpy,sys,json,math,hashlib,struct
from mathutils import Vector
from pathlib import Path
from math import exp
out=Path(sys.argv[sys.argv.index('--')+1]);rigs=[r for r in bpy.data.objects if r.type=='ARMATURE' and r.get('creature')]
rig=next(r for r in rigs if r['creature']=='bone_thrall');bpy.context.view_layer.update()
def signature(o,geometry=True):
 h=hashlib.sha256()
 for v in o.data.vertices:
  if geometry:h.update(struct.pack('<3f',*v.co))
  for g in v.groups:h.update(struct.pack('<If',g.group,g.weight))
 for p in o.data.polygons:
  h.update(struct.pack('<I',p.material_index));h.update(struct.pack('<'+'I'*len(p.vertices),*p.vertices))
 for u in o.data.uv_layers:
  for v in u.data:h.update(struct.pack('<2f',*v.uv))
 if geometry:
  for a in o.data.color_attributes:
   for v in a.data:h.update(struct.pack('<4f',*v.color))
 for m in o.data.materials:h.update(m.name.encode())
 return h.hexdigest()
parts=[o for r in rigs for o in r.children_recursive if o.type=='MESH']
all0={o.name:signature(o) for o in parts};changed={};types={'recess':0,'ember':0,'reflection':0};maxshift=0
def lin(s):
 q=s/255
 return q/12.92 if q<.04045 else ((q+.055)/1.055)**2.4
outer=[lin(x) for x in (64,116,101)];inner=[lin(x) for x in (192,234,205)]
for o in rig.children_recursive:
 if o.type!='MESH':continue
 n=o.name.lower();kind='recess' if 'deep warm-black actual orbital recess' in n else 'ember' if 'sculpted luminous pupil' in n else 'reflection' if 'tiny eye reflection' in n else None
 if not kind:continue
 changed[o.name]=signature(o,False);types[kind]+=1
 A=rig.matrix_world.inverted()@o.matrix_world;inv=A.to_3x3().inverted()
 pp=[A@v.co for v in o.data.vertices]
 c=Vector(tuple((max(p[i] for p in pp)+min(p[i] for p in pp))/2 for i in range(3)))
 sc=(.92,.62,.94) if kind=='recess' else (.62,.52,.76) if kind=='ember' else (.48,.48,.48)
 shift=Vector((0,.010 if kind=='recess' else .021 if kind=='ember' else .029,0))
 pigment=o.data.color_attributes.get('Pigment');assert pigment and pigment.domain=='POINT'
 rx=max(abs(p.x-c.x) for p in pp);rz=max(abs(p.z-c.z) for p in pp)
 for i,(p,v) in enumerate(zip(pp,o.data.vertices)):
  off=p-c
  new=c+Vector(tuple(off[j]*sc[j] for j in range(3)))+shift
  if kind=='ember':
   # Sculpt an irregular vertically tapered ember within the real eye
   # aperture. The small incandescent center avoids a flat white disc.
   z=off.z/max(rz,1e-6);new.x+=.0013*z*z*(1 if c.x>0 else -1)
   glow=exp(-2.4*((off.x/max(rx,1e-6))**2+(z-.13)**2))
   pigment.data[i].color=tuple(outer[j]*(1-glow)+inner[j]*glow for j in range(3))+(1,)
  elif kind=='reflection':
   pigment.data[i].color=tuple(lin(x) for x in (190,237,211))+(1,)
  else:
   pigment.data[i].color=tuple(lin(x) for x in (9,14,17))+(1,)
  v.co+=inv@(new-p);maxshift=max(maxshift,(new-p).length)
 o.data.update()
 assert signature(o,False)==changed[o.name],o.name
assert types=={'recess':2,'ember':2,'reflection':2},types
for o in parts:
 if o.name not in changed:assert signature(o)==all0[o.name],o.name
clips=[a.name for a in bpy.data.actions if a.name.startswith('bone_thrall • ')];assert len(clips)==3 and len(rig.data.bones)==44
rig['seated_soulgaze_v1']=True
print('THRALL SOULGAZE AUDIT '+json.dumps(dict(parts=types,originalTopologyWeightsUVExact=True,otherNativeMeshesExact=len(parts)-6,maxMove=maxshift,originalBones=44,clips=sorted(clips))),flush=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
